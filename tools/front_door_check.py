#!/usr/bin/env python3
"""front_door_check.py — README 前门命令的数字闸（纯标准库）。

它做的事只有一件：README 里写的「跑这条命令会打印 N」，必须真的是 N。

流程：
  1. 扫 README 里所有 ```bash / ```sh 代码块；
  2. 对「从零可跑」的块**真跑**（cwd=一次性临时目录，危险变量不注入）——
     在空目录里跑，等于替读者走一遍前门；单条默认 120s 超时，
     `--timeout 60` 可收紧（注意：README 第 2 条本机实测 65s，60s 会周期性假红）；
     同一轮里同一条命令只跑一次——中英两份 README 的同一批命令复用实测值（见下）；
  3. 从命令输出的**summary 行**取 pass/fail/total/of 这类数字；
  4. 与紧随其后的「期望段」（块后的散文 + 块内的注释行）里的同名数字比对。

三档判定（比数字错更严重的是命令根本跑不起来）：
  FAIL run       命令 RC≠0 或超时
  FAIL drift     有期望数字，但实测不符（或输出里根本没有 summary 行）
  PASS no-number 命令 RC=0，期望段没写数字（只写 rc: 0 / partial: false 之类）
  PASS ok        有期望数字，且全部相符

重试与 CI 兜底：脚本内每次失败按 `--attempts`（默认 3 次尝试，退避 3s、6s）重跑；
CI 里再把整条闸跑两遍（`… || …`），两遍都红才算红——脚本内的重试管单块抖动，
CI 的两遍管「整轮都在抖」。两者都不动判定口径：真错两遍都会红。

重试：命令失败且属网络类（GnuTLS / TLS connection / Could not resolve host /
Failed to connect / timed out，含超时）或拉取类（Repository not found / not found /
authentication failed / 403 / 429 / 5xx）时才重跑；输出里标 `attempts=N`，让人一眼
分清「一次就成」和「重试才成」。尝试用尽仍失败才 FAIL run——网络错**不会**降级成
skip/pass，红就是红。（不重试的
话 CI 会天天因抖动红，最后一定有人加 continue-on-error 把闸关掉。）

不执行的东西（记为 skip，不算 fail）：
  * 含 rm/sudo/curl/wget/cp/mv/chmod/chown/pip/apt、写绝对路径或 ~/$HOME 的块
    —— 不执行外部下载，也不动本机文件（README 里给读者抄的安装片段属于此类）；
  * 不以 git clone / python3 / bash 开头的块（gh、make、$ 开头的示例输出等）；
  * 块里没有 git clone 的「片段块」——它假定读者已经在仓里，
    在空目录跑必然假红，跳过并写明理由。

同一条命令只跑一次（reuse，不是 skip）：中英两份 README 里是同一批 `git clone …`，
逐份真跑等于同一条命令跑两遍——双倍时间、双倍抖动面，还多一份网络假红的机会。
所以本轮内用「命令文本规范化后的 sha256」做复用键（去整行/行内注释、空白折叠），第一次真跑，
第二次直接复用实测值，只拿它比**自己那份文件**的期望数字：判定口径一点没松
（英文那份数字写错照样 FAIL drift），输出里标 `reuse=1 reuse_from=<file>:<line>`，
一眼看得出是复用而不是没扫。

前门文件（默认目标）：README.md / README.en.md / KNOWN_LIMITS.en.md 在本仓根，
qing-plugins/README.md / qing-plugins/README.en.md 是跨仓那两份。跨仓 README 由
**各自仓的 CI** 负责；默认目标里带上它们，是为了 (a) 本仓把 qing-plugins 克隆进来时
本地能一键复核，(b) 在 qing 仓根用同一脚本跑时能扫到它的 README/README.en/
KNOWN_LIMITS.en。当前目录没有那个文件时只打一行 NOTE，不算 fail——不是漏扫，是分工。
KNOWN_LIMITS.en.md 没有 bash 块时自然 0 条记录，同样不红。

第二件事（i18n_parity）：中英两份能力快照必须说的是同一份东西。只做三项——

  1. 版本号：两份快照 `Version` 行的主版本号一致（中文「第 N 版」对英文 `vN`）；
  2. 章节数：`^## ` 计数相等；
  3. 关键数字：附录 C 覆盖表里的数字集合相等（263/271/243/152/395/119 这些），
     外加「N 个能力类别 / N capability areas」与附录 A 的限制条数。

不做 banned-word/译法检测——译文用词自由度太大，假红率不可控。影子期口径：
不加 `--strict` 时 i18n_parity 只报不判红（RC 不受影响），`--strict` 才计入退出码。
两份快照不在当前目录时记 fail（missing-file），同样只在 --strict 下判红。

用法（在仓根执行；也可以用 python3 tools/ 下的脚本路径直接跑）：

  python3 -m tools.front_door_check                        # 默认扫 DEFAULT_TARGETS 五份前门（中英双语）
  python3 -m tools.front_door_check README.md 其它/README.md  # 指定文件
  python3 -m tools.front_door_check --json                 # 机器读
  python3 -m tools.front_door_check --attempts 1            # 严格口径：一次就红，不给重试
  python3 -m tools.front_door_check --timeout 300 --keep     # 慢网/排障（保留临时目录与克隆缓存）
  python3 -m tools.front_door_check --strict                # i18n_parity 判红（影子期结束后的口径）

退出码：0 = 没有 fail；1 = 有 FAIL run / FAIL drift，或 `--strict` 下有 i18n_parity fail。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

# 默认目标：中英双语的四份前门 + 跨仓那份 KNOWN_LIMITS（在 qing 仓根跑时生效）。
# qing-plugins/* 在本仓根通常不存在 → 一行 NOTE（见文件头「前门文件」段）。
DEFAULT_TARGETS = [
    "README.md",
    "README.en.md",
    os.path.join("qing-plugins", "README.md"),
    os.path.join("qing-plugins", "README.en.md"),
    "KNOWN_LIMITS.en.md",
]

FENCE_OPEN = re.compile(r"^\s*```+\s*(bash|sh)\s*$", re.IGNORECASE)
FENCE_ANY = re.compile(r"^\s*```+")
HEADING = re.compile(r"^\s{0,3}#{1,6}\s")

# 实测侧：summary 行里的数字。total: N / pass=N / of N checks 都要接住。
KV_KEYS = ("pass", "fail", "skip", "total", "drifted", "noref", "cases", "ran")
KV_RE = re.compile(r"\b(" + "|".join(KV_KEYS) + r")\s*[:=]\s*(\d+)\b")
OF_RE = re.compile(r"\bof\s+(\d+)\b(?:\s*checks?)?", re.IGNORECASE)
RC_RE = re.compile(r"\brc\s*[:=]\s*(\d+)\b", re.IGNORECASE)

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

ALLOWED_PREFIX = ("git clone", "python3 ", "bash ", "sh ")

# 环境里不注入的东西：危险开关、凭据、GitHub token
ENV_DENY = re.compile(
    r"(?i)(push|approve|token|secret|password|passwd|credential|api[_-]?key|^gh_|github_token)"
)

# ── i18n_parity：中英双份能力快照的三项对等闸 ──────────────────────────────
# 只做三项（版本号 / 章节数 / 关键数字）。不做 banned-word 检测：译法自由度太大，
# 假红率不可控，红多了就没人看。影子期：不带 --strict 时只报不判红。
SNAPSHOT_ZH = "小青能力快照_20261028.md"
SNAPSHOT_EN = "CAPABILITY-SNAPSHOT-EN-FULL.md"
VERSION_WINDOW = 10  # 版本行只在前 10 行找
VERSION_ZH_RE = re.compile(r"第\s*(\d+)\s*版")
VERSION_EN_RE = re.compile(r"\bv(\d+)\b", re.IGNORECASE)
SEC_HEAD_RE = re.compile(r"^## ", re.MULTILINE)
APPC_HEAD_ZH = re.compile(r"^##\s*附录\s*C")
APPC_HEAD_EN = re.compile(r"^##\s*Appendix\s*C")
APPA_HEAD_ZH = re.compile(r"^##\s*附录\s*A")
APPA_HEAD_EN = re.compile(r"^##\s*Appendix\s*A")
AREA_ZH_RE = re.compile(r"([一二三四五六七八九十]+|\d+)\s*个能力类别")
AREA_EN_NUM = (
    "zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    "thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty"
)
AREA_EN_RE = re.compile(r"\b(\d+|" + AREA_EN_NUM + r")\s+capability\s+areas", re.IGNORECASE)
LIM_ROW_RE = re.compile(r"^\|\s*A\d+\s*\|")
DIGITS_RE = re.compile(r"\d+")
CN_DIGIT = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
EN_NUM_WORD = {w: i for i, w in enumerate(AREA_EN_NUM.split("|"))}
PARITY_LABEL = {"ok": "PASS parity   ", "fail": "FAIL parity   "}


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


def sanitized_env():
    env = {}
    for k, v in os.environ.items():
        if ENV_DENY.search(k):
            continue
        env[k] = v
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "/bin/true"
    env.setdefault("PATH", "/usr/local/bin:/usr/bin:/bin")
    return env


# 失败分两类：网络抖动 / 拉取被拒（仓名写错、404、限流…）。
# 两类都重试到上限（默认 3 次尝试，退避 3s、6s）再红——重试只给「意外」一次机会，
# 判定口径不变：尝试用尽仍失败 = FAIL run，绝不降级成 skip/pass。
NET_ERROR_RE = re.compile(
    r"GnuTLS|TLS connection|Could not resolve host|Failed to connect|timed out"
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


def expect_numbers(text):
    """期望段里的数字：同名键取**首次**出现（先写的主口径覆盖后写的举例）。"""
    out = {}
    for m in KV_RE.finditer(text):
        out.setdefault(m.group(1), int(m.group(2)))
    m = OF_RE.search(text)
    if m:
        out.setdefault("of", int(m.group(1)))
    m = RC_RE.search(text)
    if m:
        out.setdefault("rc", int(m.group(1)))
    return out


def measured_numbers(output, rc):
    """从输出里挑 summary 行：从末尾往前找，取最后一行含 ≥2 个 kv 数字的。

    行内取数口径：单行 JSON 直接按 JSON 解析（读顶层 summary / rc）；
    非 JSON 行取**每键最后一次**出现的值——末行是汇总，后写覆盖前写。
    """
    line = None
    for cand in reversed(output.splitlines()):
        hits = KV_RE.findall(cand)
        if len(hits) >= 2 or (len(hits) >= 1 and OF_RE.search(cand)):
            line = cand
            break

    nums = {}
    if line is not None:
        nums = _numbers_from_json_line(line)
    if not nums and line is not None:
        for key, val in KV_RE.findall(line):
            nums[key] = int(val)  # 后写覆盖前写
        m = OF_RE.search(line)
        if m:
            nums["of"] = int(m.group(1))
    nums["rc"] = rc  # 退出码是权威的 rc
    return nums, line


def _numbers_from_json_line(line):
    """`{"checks": [...], "summary": {...}, "rc": 0}` 这种单行 JSON：直接读字段。"""
    text = line.strip()
    if not text.startswith("{"):
        return {}
    obj = None
    try:
        obj = json.loads(text)
    except ValueError:
        obj = None  # 不是 JSON ⇒ 交给正则口径，不算失败
    if not isinstance(obj, dict):
        return {}
    nums = {}
    summary = obj.get("summary")
    if isinstance(summary, dict):
        for key in KV_KEYS:
            if isinstance(summary.get(key), int):
                nums[key] = summary[key]
    elif isinstance(summary, str):
        for key, val in KV_RE.findall(summary):
            nums[key] = int(val)
        m = OF_RE.search(summary)
        if m:
            nums["of"] = int(m.group(1))
    if isinstance(obj.get("rc"), int):
        nums["rc"] = obj["rc"]
    return nums


def run_block(block, timeout, keep, env=None):
    tmp = tempfile.mkdtemp(prefix="front-door-")
    try:
        proc = subprocess.run(
            ["bash", "-c", block.script],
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


def _mark_reuse(detail, reuse_from):
    """复用实测值时留痕：reuse=1 明示「跑过、但本轮没再跑第二遍」（不是 skip）。"""
    if reuse_from:
        detail["reuse"] = 1
        detail["reuse_from"] = reuse_from


def check_block(block, timeout, keep, attempts, reuse_cache=None):
    """返回 (status, detail_dict)。status ∈ ok / no-number / run / drift / skip。

    reuse_cache：本轮的命令级缓存 {reuse_key: 实测记录}。命中即复用实测值，
    期望数字仍按**本块自己的** expect_text 比对——判定口径不因复用放宽。
    """
    script = block.script
    if not script:
        return "skip", {"reason": "empty"}

    if block.first_stmt.startswith("$ "):
        return "skip", {"reason": "prompt-sample"}

    reason = danger_reason(script)
    if reason:
        return "skip", {"reason": "danger:" + reason}

    if not block.first_stmt.startswith(ALLOWED_PREFIX):
        return "skip", {"reason": "prefix"}

    if "git clone" not in script:
        return "skip", {"reason": "not-self-contained"}

    key = block.reuse_key
    cached = reuse_cache.get(key) if reuse_cache is not None else None
    if cached is not None:
        rc, out, err = cached["rc"], cached["out"], cached["err"]
        attempts_used, hit = cached["attempts"], cached["hit"]
        reuse_from = cached["loc"]
    else:
        rc, out, err, attempts_used, hit = run_with_retry(block, timeout, keep, attempts)
        reuse_from = None
        if reuse_cache is not None:
            reuse_cache[key] = {
                "rc": rc,
                "out": out,
                "err": err,
                "attempts": attempts_used,
                "hit": hit,
                "loc": block.loc,
            }

    if err or rc is None or rc != 0:
        detail = {
            "rc": rc,
            "error": err,
            "tail": last_line(out),
            "attempts": attempts_used,
        }
        if hit:
            detail[hit[0] + "_error"] = hit[1]
        _mark_reuse(detail, reuse_from)
        return "run", detail

    want = expect_numbers(block.expect_text)
    got, summary_line = measured_numbers(out, rc)
    detail = {
        "rc": rc,
        "attempts": attempts_used,
        "expect": want,
        "measured": {k: v for k, v in got.items() if k in ("pass", "fail", "skip", "total", "of", "rc")},
        "summary_line": (summary_line or "")[:200],
        "tail": last_line(out)[:200],
    }
    _mark_reuse(detail, reuse_from)

    if not want:
        return "no-number", detail

    diffs = []
    for key, want_val in want.items():
        got_val = got.get(key)
        if got_val is None:
            diffs.append("%s: expected %s, no such number in output" % (key, want_val))
        elif got_val != want_val:
            diffs.append("%s: expected %s, got %s" % (key, want_val, got_val))
    if diffs:
        detail["diffs"] = diffs
        return "drift", detail
    return "ok", detail


def cn_number(tok):
    """把「十七」这类中文数词或阿拉伯数字换成 int；认不出回 None。"""
    tok = tok.strip()
    if tok.isdigit():
        return int(tok)
    if "十" in tok:
        head, _, tail = tok.partition("十")
        tens = CN_DIGIT.get(head, 1) if head else 1
        ones = CN_DIGIT.get(tail, 0) if tail else 0
        return tens * 10 + ones
    return CN_DIGIT.get(tok)


def section_region(lines, head_re):
    """取某个「## 标题」之后到下一个「## 」之前的行；找不到标题回 None。"""
    start = None
    for i, line in enumerate(lines):
        if head_re.match(line):
            start = i
            break
    if start is None:
        return None
    out = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        out.append(line)
    return out


def table_digits(block):
    """表格行里出现的所有整数（附录 C 的覆盖算术）。"""
    nums = set()
    for line in block or []:
        if line.strip().startswith("|"):
            nums.update(int(m.group(0)) for m in DIGITS_RE.finditer(line))
    return nums


def header_number(lines, marker, pat):
    """在文件头 VERSION_WINDOW 行里找含 marker 的那行，按 pat 抽主版本号。"""
    for line in lines[:VERSION_WINDOW]:
        if marker in line.lower():
            m = pat.search(line)
            if m:
                return int(m.group(1)) if m.group(1).isdigit() else cn_number(m.group(1))
    return None


def area_claim(lines, pat):
    """「N 个能力类别 / N capability areas」里的 N（全文取第一次出现）。"""
    for line in lines:
        m = pat.search(line)
        if m:
            tok = m.group(1)
            if tok.isdigit():
                return int(tok)
            low = tok.lower()
            if low in EN_NUM_WORD:
                return EN_NUM_WORD[low]
            return cn_number(tok)
    return None


def count_rows(block, pat):
    return len([line for line in (block or []) if pat.match(line)])


def check_i18n_parity(root):
    """三项：版本号 / 章节数 / 关键数字。返回 (records, ok, fail)。

    影子期口径：调用方只在 --strict 时把 fail 计入 RC。
    """
    zh_path = os.path.join(root, SNAPSHOT_ZH)
    en_path = os.path.join(root, SNAPSHOT_EN)
    absent = [p for p in (zh_path, en_path) if not os.path.isfile(p)]
    if absent:
        detail = "missing " + ", ".join(os.path.basename(p) for p in absent)
        return [{"check": "files", "status": "fail", "detail": detail}], 0, 1

    zh = read_lines(zh_path)
    en = read_lines(en_path)

    records = []

    # 1 版本号：中文「第 N 版」= 英文 vN
    zh_v = header_number(zh, "版本", VERSION_ZH_RE)
    en_v = header_number(en, "version", VERSION_EN_RE)
    records.append({
        "check": "version",
        "status": "ok" if zh_v is not None and zh_v == en_v else "fail",
        "detail": "zh=%s en=%s" % (zh_v, en_v),
    })

    # 2 章节数：^## 计数相等
    zh_sec = len(SEC_HEAD_RE.findall("\n".join(zh)))
    en_sec = len(SEC_HEAD_RE.findall("\n".join(en)))
    records.append({
        "check": "sections",
        "status": "ok" if zh_sec == en_sec else "fail",
        "detail": "zh=%d en=%d" % (zh_sec, en_sec),
    })

    # 3 关键数字：附录 C 覆盖表数字集合 + 能力类别数 + 附录 A 限制条数
    zh_nums = table_digits(section_region(zh, APPC_HEAD_ZH))
    en_nums = table_digits(section_region(en, APPC_HEAD_EN))
    zh_area = area_claim(zh, AREA_ZH_RE)
    en_area = area_claim(en, AREA_EN_RE)
    zh_lim = count_rows(section_region(zh, APPA_HEAD_ZH), LIM_ROW_RE)
    en_lim = count_rows(section_region(en, APPA_HEAD_EN), LIM_ROW_RE)

    num_diffs = []
    if zh_nums != en_nums:
        num_diffs.append(
            "appendixC zh-only=%s en-only=%s"
            % (sorted(zh_nums - en_nums), sorted(en_nums - zh_nums))
        )
    if not zh_area or zh_area != en_area:
        num_diffs.append("areas zh=%s en=%s" % (zh_area, en_area))
    if zh_lim != en_lim:
        num_diffs.append("limits zh=%s en=%s" % (zh_lim, en_lim))

    records.append({
        "check": "numbers",
        "status": "fail" if num_diffs else "ok",
        "detail": "; ".join(num_diffs) or "appendixC=%d nums, areas=%s, limits=%s"
        % (len(zh_nums), zh_area, zh_lim),
    })

    n_fail = sum(1 for r in records if r["status"] == "fail")
    return records, len(records) - n_fail, n_fail


STATUS_LABEL = {
    "ok": "PASS ok       ",
    "no-number": "PASS no-number",
    "run": "FAIL run      ",
    "drift": "FAIL drift    ",
}


def fmt_detail(detail):
    bits = []
    if detail.get("error"):
        bits.append("error=%s" % detail["error"])
    if detail.get("attempts") is not None:
        bits.append("attempts=%s" % detail["attempts"])
    if detail.get("reuse"):
        bits.append("reuse=1")
    if detail.get("reuse_from"):
        bits.append("reuse_from=%s" % detail["reuse_from"])
    if detail.get("net_error"):
        bits.append("net_error=%s" % detail["net_error"])
    if detail.get("fetch_error"):
        bits.append("fetch_error=%s" % detail["fetch_error"])
    if detail.get("rc") is not None:
        bits.append("rc=%s" % detail["rc"])
    if detail.get("measured"):
        bits.append("measured " + " ".join("%s=%s" % (k, v) for k, v in detail["measured"].items()))
    if detail.get("diffs"):
        bits.append("| " + "; ".join(detail["diffs"]))
    if detail.get("tail"):
        bits.append("tail: " + detail["tail"])
    return "  ".join(bits)


def main(argv=None):
    ap = argparse.ArgumentParser(description="README 前门命令的数字闸（真跑 + 比数字）")
    ap.add_argument("files", nargs="*", help="要扫的前门文件；默认见 DEFAULT_TARGETS（中英双语五份）")
    ap.add_argument("--timeout", type=int, default=120, help="单条命令超时秒数（默认 120；60 = 严格口径）")
    ap.add_argument(
        "--attempts", type=int, default=3,
        help="网络/拉取类失败的尝试总次数（默认 3，退避 3s、6s；1 = 一次就红）",
    )
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--keep", action="store_true", help="保留临时目录（排障用）")
    ap.add_argument(
        "--strict",
        action="store_true",
        help="i18n_parity 判红（影子期默认只报不判红）",
    )
    args = ap.parse_args(argv)

    root = os.getcwd()
    targets = args.files or DEFAULT_TARGETS
    attempts = max(1, args.attempts)

    records = []
    skipped = []
    missing = []
    reuse_cache = {}  # 本轮命令级缓存：同一条命令只真跑一次（见文件头 reuse 段）
    for target in targets:
        path = target if os.path.isabs(target) else os.path.join(root, target)
        if not os.path.isfile(path):
            missing.append(target)
            continue
        display = os.path.relpath(path, root)
        for block in parse_blocks(path):
            if not block.script.strip():
                continue
            block.loc = "%s:%d" % (display, block.line_no)
            status, detail = check_block(block, args.timeout, args.keep, attempts, reuse_cache)
            rec = {
                "file": display,
                "line": block.line_no,
                "command": block.label(),
                "status": status,
                "detail": detail,
            }
            records.append(rec)
            if status == "skip":
                skipped.append(rec)

    runs = [r for r in records if r["status"] != "skip"]
    n_pass = sum(1 for r in runs if r["status"] in ("ok", "no-number"))
    n_fail = sum(1 for r in runs if r["status"] in ("run", "drift"))
    n_drift = sum(1 for r in runs if r["status"] == "drift")
    n_noref = sum(1 for r in runs if r["status"] == "no-number")
    n_reuse = sum(1 for r in runs if r["detail"].get("reuse"))
    summary_line = "SUMMARY front_door pass=%d fail=%d drifted=%d noref=%d of %d reused=%d" % (
        n_pass, n_fail, n_drift, n_noref, len(runs), n_reuse,
    )

    parity_records, parity_ok, parity_fail = check_i18n_parity(root)
    parity_line = "SUMMARY i18n_parity ok=%d fail=%d" % (parity_ok, parity_fail)
    rc = 1 if n_fail else 0
    if args.strict and parity_fail:
        rc = 1

    if args.json:
        payload = {
            "blocks": records,
            "skipped": skipped,
            "missing_files": missing,
            "summary": {
                "pass": n_pass,
                "fail": n_fail,
                "drifted": n_drift,
                "noref": n_noref,
                "of": len(runs),
                "reused": n_reuse,
                "skipped": len(skipped),
            },
            "summary_line": summary_line,
            "i18n_parity": {
                "checks": parity_records,
                "ok": parity_ok,
                "fail": parity_fail,
                "strict": bool(args.strict),
            },
            "i18n_parity_line": parity_line,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return rc

    for rec in runs:
        loc = "%s:%d" % (rec["file"], rec["line"])
        print("%s %-22s %s" % (STATUS_LABEL[rec["status"]], loc, rec["command"]))
        detail = fmt_detail(rec["detail"])
        if detail:
            print("        " + detail)
    for rec in parity_records:
        print("%s %-10s %s" % (PARITY_LABEL[rec["status"]], rec["check"], rec["detail"]))
    if parity_fail and not args.strict:
        print("NOTE i18n_parity shadow  fail=%d 不计入退出码（影子期；--strict 才判红）" % parity_fail)
    for target in missing:
        print("NOTE missing-file     %s（跨仓 README 由各自仓的 CI 负责；可用参数指定路径）" % target)
    if skipped:
        reasons = {}
        for rec in skipped:
            r = rec["detail"].get("reason", "?")
            reasons[r] = reasons.get(r, 0) + 1
        print("SKIP %d blocks (%s)" % (len(skipped), ", ".join("%s=%d" % kv for kv in sorted(reasons.items()))))
        for rec in skipped:
            print("        skip %-18s %s:%d" % (rec["detail"].get("reason", "?"), rec["file"], rec["line"]))
    print(summary_line)
    print(parity_line)
    return rc


if __name__ == "__main__":
    sys.exit(main())
