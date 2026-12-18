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

第二件事（i18n_parity）：中英两份能力快照必须说的是同一份东西。做六项——

  1. 版本号：两份快照 `Version` 行的主版本号一致（中文「第 N 版」对英文 `vN`）；
  2. 章节数：`^## ` 计数相等；
  3. 关键数字：附录 C 覆盖表里的数字集合相等（263/271/243/152/395/119 这些），
     外加「N 个能力类别 / N capability areas」与附录 A 的限制条数。
  4. README 命令块：`README.md` 与 `README.en.md` 的 ```bash 块去注释后命令文本集合相等
     （英文只能翻注释，不能改命令；红了点名文件:行号 + 命令原文）；
  5. README 关键数字：两份 README 的数字集合相等（英文多出的仅当同一行有「数字+亿/万」
     中文括注才放行，如 `8.65 billion (86.5 亿)`）；
  6. README 边界段标题：`BOUNDARY_MAP` 显式一一对应（`## 不能干什么` ↔ `## What it cannot do`
     等三对），缺对/位置不等/未入表的边界类标题都红。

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

# ↑ 拆包前 tools/front_door_check.py 的模块 docstring，逐字保留当总说明。
#   本文件 = 拆包后的 cli 部分：参数解析 / 输出渲染 / 退出码（main）。

from __future__ import annotations

import argparse
import json
import os

from .blocks import parse_blocks
from .numbers import check_block
from .parity import PARITY_LABEL, check_i18n_parity

# 默认目标：中英双语的四份前门 + 跨仓那份 KNOWN_LIMITS（在 qing 仓根跑时生效）。
# qing-plugins/* 在本仓根通常不存在 → 一行 NOTE（见文件头「前门文件」段）。
DEFAULT_TARGETS = [
    "README.md",
    "README.en.md",
    os.path.join("qing-plugins", "README.md"),
    os.path.join("qing-plugins", "README.en.md"),
    "KNOWN_LIMITS.en.md",
]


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
    ap.add_argument(
        "--allow-upstream-fail",
        action="store_true",
        help=("把「被跑的命令自己判红（UPSTREAM FAIL）」只当 WARN、不影响退出码；"
              "数字真对不上（drift）与跑不起来（run 且非 upstream）仍红。"
              "给 CI 用：本仓前门测的是 README 数字，不该当别的仓的健康镜子。"),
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

    # 退化输入必须判红，不许「真空绿」（外部评审 R1，2026-12-18 实测：空文件/不存在路径都是 RC=0 of 0）：
    # 一个「数字闸」如果连一条命令都没跑就返回 0，等于宣称"全都对上了"。
    vacuous = None
    if not runs:
        if missing and len(missing) == len(targets):
            vacuous = "目标文件全部不存在（missing=%d/%d）" % (len(missing), len(targets))
        elif not missing:
            vacuous = "目标里没有任何可执行代码块（0 条命令被验证）"
    if vacuous is not None:
        print("FAIL vacuous  %s ⇒ 本闸什么都没验，不能算通过" % vacuous)
        if args.json:
            print(json.dumps({"vacuous": vacuous, "summary_line": "SUMMARY front_door vacuous=1"}, ensure_ascii=False))
        return 2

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
    # 归因分离（DB-2277）：上游/被克隆仓自己判红（detail.upstream_fail）不等于本仓数字错。
    # --allow-upstream-fail 时它只算 WARN；drift 与「跑不起来」照旧红。
    upstream_fail = [
        r for r in runs
        if r["status"] in ("run", "drift") and r.get("detail", {}).get("upstream_fail")
    ]
    blocking_fail = [
        r for r in runs
        if r["status"] in ("run", "drift") and not r.get("detail", {}).get("upstream_fail")
    ]
    tolerated = bool(args.allow_upstream_fail and upstream_fail and not blocking_fail)
    rc = 0 if tolerated else (1 if n_fail else 0)
    if args.strict and parity_fail:
        rc = 1

    if tolerated:
        print("WARN upstream-fail  %d 条被跑的命令自己判红（归因上游，不计本仓 drift）⇒ --allow-upstream-fail 下不判红"
              % len(upstream_fail))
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
