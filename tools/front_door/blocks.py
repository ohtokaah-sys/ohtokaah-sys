"""blocks.py — 扫 README 的 ```bash 块、判「跑不跑」、以及单块执行原语。

原 front_door_check.py 的第 1 步：把前门文件里的 bash 块切出来，配上紧随其后的
期望段；再判这块该 run（从零可跑）、该 skip（危险/片段/示例输出），
以及「同一命令本轮只跑一次」的复用键。执行原语（起进程、超时、网络类重试）
也放在这里——它只认块，不认数字。
本闸仅 POSIX：解释器位置按 sys.executable / shutil.which 现推导，不假定 /bin 下有 true 或 bash/python3
钉在 /usr/bin；缺件按「环境缺件」SKIP 并写明缺哪个，不判 FAIL run（缺件 ≠ 前门数字错）。
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

FENCE_OPEN = re.compile(r"^\s*```+\s*(bash|sh)\s*$", re.IGNORECASE)
FENCE_ANY = re.compile(r"^\s*```+")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s")

# 安全：这些块不跑（不下载、不动本机文件、不装东西）
DANGER_PATTERNS = [
    (r"(^|[\s;&|(`])rm\s", "rm"),
    (r"(^|[\s;&|(`])sudo\s", "sudo"),
    (r"(^|[\s;&|(`])curl\s", "curl"),
    (r"(^|[\s;&|(`])wget\s", "wget"),
    (r"(^|[\s;&|(`])cp\s", "cp"),
    (r"(^|[\s;&|(`])mv\s", "mv"),
    (r"(^|[\s;&|(`])chmod\s", "chmod"),
    (r"(^|[\s;&|(`])chown\s", "chown"),
    (r"(^|[\s;&|(`])(pip|pip3|apt|apt-get|npm|brew)\s", "pkg-install"),
    (r"~(/|\b)", "home-path"),
    (r"\$HOME\b", "$HOME"),
    (r"(^|\s)/(etc|usr|home|opt|var)/", "abs-path"),
    (r"(?<![0-9&])>{1,2}(?!&)", "redirect"),
]


def _allowed_prefix():
    """允许前缀：README 里写的命令名 + 本机解释器绝对路径（不钉死 /usr/bin）。"""
    paths = [sys.executable] + [shutil.which(n) or "" for n in ("python3", "bash", "sh")]
    return ("git clone", "python3 ", "bash ", "sh ") + tuple(dict.fromkeys(p + " " for p in paths if p))


ALLOWED_PREFIX = _allowed_prefix()
BASH = shutil.which("bash") or "bash"  # 起进程用：绝对路径优先，找不到时留名字、由缺件判定拦成 SKIP

# 环境里不注入的东西：危险开关、凭据、GitHub token
ENV_DENY = re.compile(r"(?i)(push|approve|token|secret|password|passwd|credential|api[_-]?key|^gh_|github_token)")


class Block:
    def __init__(self, path, line_no, end_line, code_lines, expect_text):
        self.path = path
        self.line_no = line_no
        self.end_line = end_line
        self.code_lines = code_lines
        self.expect_text = expect_text
        # 展示用的位置（main 会用相对路径覆盖 basename，避免两份 README.md 撞名）
        self.loc = "%s:%d" % (os.path.basename(path), line_no)

    @property
    def reuse_key(self):
        """复用键：命令文本规范化后的 sha256 前 16 位。

        规范化 = 去注释行/空行（script 已做）+ 剥行内注释（引号配对时才剥，防
        `git commit -m "fix #12"` 这类把引号内 # 当注释）+ 空白折叠。
        中英两份 README 里同一条命令（只差注释语言）落到同一个键上；
        键不同就是真不同的命令，不合并。
        """
        lines = []
        for raw in self.script.splitlines():
            line = raw.strip()
            if not line:
                continue
            if line.count('"') % 2 == 0 and line.count("'") % 2 == 0:
                line = re.sub(r"\s+#.*$", "", line).strip()
            if line:
                lines.append(line)
        norm = " ".join(" ".join(lines).split())
        return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]

    @property
    def script(self):
        stmts = []
        for raw in self.code_lines:
            line = raw.rstrip()
            if not line.strip() or line.strip().startswith("#"):
                continue
            stmts.append(line)
        return "\n".join(stmts)

    @property
    def first_stmt(self):
        for raw in self.code_lines:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("$ "):
                return "$ " + line[2:]
            return line
        return ""

    def label(self):
        s = " ".join(self.script.split())
        return (s[:90] + "…") if len(s) > 90 else s

def read_lines(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read().splitlines()


def parse_blocks(path):
    """取出所有 bash 块，并给每块配上紧随其后的期望段。"""
    lines = read_lines(path)
    blocks = []
    i = 0
    while i < len(lines):
        if FENCE_OPEN.match(lines[i]):
            start = i
            j = i + 1
            code = []
            while j < len(lines) and not FENCE_ANY.match(lines[j]):
                code.append(lines[j])
                j += 1
            end = j  # 收尾围栏（或 EOF）
            # 期望段 = 块内注释行 + 块后散文，直到下一道围栏或标题
            inline_comments = [l.strip() for l in code if l.strip().startswith("#")]
            prose = []
            k = end + 1
            while k < len(lines) and not FENCE_ANY.match(lines[k]) and not HEADING.match(lines[k]):
                if lines[k].strip():
                    prose.append(lines[k].strip())
                k += 1
            expect = "\n".join(inline_comments + prose)
            blocks.append(Block(path, start + 1, end + 1, code, expect))
            i = end + 1
            continue
        i += 1
    return blocks


def danger_reason(script):
    for pat, name in DANGER_PATTERNS:
        if re.search(pat, script, re.MULTILINE):
            return name
    return None


# 空操作 askpass：拿解释器自己顶替 /bin/true（git 经 shell 跑它、带参数可用，不假定 /bin/true 存在）
_ASKPASS = ((("'%s'" % sys.executable) if " " in (sys.executable or "") else sys.executable) + " -c pass") if sys.executable else "true"


def _path_fallback():
    """PATH 兜底：只拼本机真实存在的工具目录（不写死 /usr/local/bin:/usr/bin:/bin）。"""
    dirs = (os.path.dirname(p) for p in [sys.executable] + [shutil.which(n) or "" for n in ("git", "bash", "python3")] if p)
    return os.pathsep.join(d for d in dict.fromkeys(dirs) if os.path.isdir(d)) or os.defpath


def sanitized_env():
    env = {k: v for k, v in os.environ.items() if not ENV_DENY.search(k)}
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = _ASKPASS
    env.setdefault("PATH", _path_fallback())
    # git 的报错文案随 locale 变：钉 C 才能让下面的网络/拉取 regex 稳定命中
    env["LC_ALL"] = "C"
    env["LANG"] = "C"
    return env


# 失败分两类：网络抖动 / 拉取被拒（404、限流…）：两类都重试到上限（3 次，退避 3s、6s）再红；
# 重试只给「意外」一次机会，口径不变——用尽仍失败 = FAIL run，绝不降级成 skip/pass。
NET_ERROR_RE = re.compile(
    r"GnuTLS|TLS connection|Could not resolve host|Failed to connect|timed out"
    r"|Failure when receiving data|Recv failure|Connection reset|early EOF|transfer closed|RPC failed"
)
FETCH_ERROR_RE = re.compile(
    r"Repository not found|not found|authentication failed|403 Forbidden|\b429\b|\b50[0-9]\b"
)
RETRY_SLEEPS = (3.0, 6.0)  # 第 1 次重试前 3s，第 2 次前 6s


def retry_reason(rc, out, err):
    """(kind, text)：kind ∈ network / fetch；两类都不是（命令本身写错）返回 None。"""
    blob = (out or "") + "\n" + (err or "")
    if rc is None or rc != 0:
        m = NET_ERROR_RE.search(blob)
        if m:
            return ("network", m.group(0))
    if rc is None or rc == 0:
        return None
    m = FETCH_ERROR_RE.search(blob)
    return ("fetch", m.group(0)) if m else None


def run_block(block, timeout, keep, env=None):
    tmp = tempfile.mkdtemp(prefix="front-door-")
    try:
        proc = subprocess.run(
            [BASH, "-c", block.script],
            cwd=tmp,
            env=env if env is not None else sanitized_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=timeout,
        )
        out = proc.stdout.decode("utf-8", "replace")
        return proc.returncode, out, None
    except subprocess.TimeoutExpired as exc:
        out = (exc.stdout or b"").decode("utf-8", "replace")
        return None, out, "timed out after %ss" % timeout
    except Exception as exc:  # 起不来也算 run 失败
        return None, "", "spawn error: %s" % exc
    finally:
        if keep:
            print("KEPT %s" % tmp, file=sys.stderr)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def last_line(text):
    lines = [l for l in text.splitlines() if l.strip()]
    return lines[-1].strip() if lines else ""


def run_with_retry(block, timeout, keep, attempts, env=None):
    """跑一块；失败且属网络/拉取类则重试到 attempts 上限。

    返回 (rc, out, err, 用了第几次, 最后命中的原因)。
    """
    used = 0
    rc, out, err, reason = None, "", None, None
    while used < attempts:
        used += 1
        rc, out, err = run_block(block, timeout, keep, env)
        reason = retry_reason(rc, out, err)
        if rc == 0 or not reason or used >= attempts:
            break
        delay = RETRY_SLEEPS[min(used - 1, len(RETRY_SLEEPS) - 1)]
        print(
            "        attempt %d/%d failed (%s:%s) — %.0fs 后重跑"
            % (used, attempts, reason[0], reason[1], delay)
        )
        time.sleep(delay)
    return rc, out, err, used, reason
