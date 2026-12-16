#!/usr/bin/env python3
"""front_door_check.py — README 前门命令的数字闸（纯标准库）。

它做的事只有一件：README 里写的「跑这条命令会打印 N」，必须真的是 N。

流程：
  1. 扫 README 里所有 ```bash / ```sh 代码块；
  2. 对「从零可跑」的块**真跑**（cwd=一次性临时目录，危险变量不注入）——
     在空目录里跑，等于替读者走一遍前门；单条默认 120s 超时，
     `--timeout 60` 可收紧（注意：README 第 2 条本机实测 65s，60s 会周期性假红）；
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

跨仓 README（例如 qing-plugins/README.md）由**各自仓的 CI** 负责；本仓默认目标里
带上它，只是为了本地联调时能一键复核别仓的前门命令。本仓没有那个文件时只打一行
NOTE，不算 fail——不是漏扫，是分工。

用法（在仓根执行；也可以用 python3 tools/ 下的脚本路径直接跑）：

  python3 -m tools.front_door_check                        # 默认扫 README.md 与 qing-plugins/README.md
  python3 -m tools.front_door_check README.md 其它/README.md  # 指定文件
  python3 -m tools.front_door_check --json                 # 机器读
  python3 -m tools.front_door_check --attempts 1            # 严格口径：一次就红，不给重试
  python3 -m tools.front_door_check --timeout 300 --keep     # 慢网/排障（保留临时目录与克隆缓存）

退出码：0 = 没有 fail；1 = 有 FAIL run / FAIL drift。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

DEFAULT_TARGETS = ["README.md", os.path.join("qing-plugins", "README.md")]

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


class Block:
    def __init__(self, path, line_no, end_line, code_lines, expect_text):
        self.path = path
        self.line_no = line_no
        self.end_line = end_line
        self.code_lines = code_lines
        self.expect_text = expect_text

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


def check_block(block, timeout, keep, attempts):
    """返回 (status, detail_dict)。status ∈ ok / no-number / run / drift / skip。"""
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

    rc, out, err, attempts_used, hit = run_with_retry(block, timeout, keep, attempts)
    if err or rc is None or rc != 0:
        detail = {
            "rc": rc,
            "error": err,
            "tail": last_line(out),
            "attempts": attempts_used,
        }
        if hit:
            detail[hit[0] + "_error"] = hit[1]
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
    ap.add_argument("files", nargs="*", help="要扫的 README；默认 README.md 与 qing-plugins/README.md")
    ap.add_argument("--timeout", type=int, default=120, help="单条命令超时秒数（默认 120；60 = 严格口径）")
    ap.add_argument(
        "--attempts", type=int, default=3,
        help="网络/拉取类失败的尝试总次数（默认 3，退避 3s、6s；1 = 一次就红）",
    )
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--keep", action="store_true", help="保留临时目录（排障用）")
    args = ap.parse_args(argv)

    root = os.getcwd()
    targets = args.files or DEFAULT_TARGETS
    attempts = max(1, args.attempts)

    records = []
    skipped = []
    missing = []
    for target in targets:
        path = target if os.path.isabs(target) else os.path.join(root, target)
        if not os.path.isfile(path):
            missing.append(target)
            continue
        display = os.path.relpath(path, root)
        for block in parse_blocks(path):
            if not block.script.strip():
                continue
            status, detail = check_block(block, args.timeout, args.keep, attempts)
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
    summary_line = "SUMMARY front_door pass=%d fail=%d drifted=%d noref=%d of %d" % (
        n_pass, n_fail, n_drift, n_noref, len(runs),
    )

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
                "skipped": len(skipped),
            },
            "summary_line": summary_line,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 1 if n_fail else 0

    for rec in runs:
        loc = "%s:%d" % (rec["file"], rec["line"])
        print("%s %-22s %s" % (STATUS_LABEL[rec["status"]], loc, rec["command"]))
        detail = fmt_detail(rec["detail"])
        if detail:
            print("        " + detail)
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
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
