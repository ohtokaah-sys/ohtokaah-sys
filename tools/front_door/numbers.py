"""numbers.py — 期望数字 / 实测数字 / 三档判定（ok · drift · run · no-number）。

原 front_door_check.py 的第 3–4 步：从期望段取数字，从命令输出末行取 summary 数字，
两者比对。判定口径（阈值、档位、文案）与拆包前逐字一致。
"""

from __future__ import annotations

import json
import re
import shutil
import sys

from .blocks import ALLOWED_PREFIX, danger_reason, last_line, run_with_retry

# 实测侧：summary 行里的数字。total: N / pass=N / of N checks 都要接住。
KV_KEYS = ("pass", "fail", "skip", "total", "drifted", "noref", "cases", "ran")
KV_RE = re.compile(r"\b(" + "|".join(KV_KEYS) + r")\s*[:=]\s*(\d+)\b")
OF_RE = re.compile(r"\bof\s+(\d+)\b(?:\s*checks?)?", re.IGNORECASE)
RC_RE = re.compile(r"\brc\s*[:=]\s*(\d+)\b", re.IGNORECASE)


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


def _mark_reuse(detail, reuse_from):
    """复用实测值时留痕：reuse=1 明示「跑过、但本轮没再跑第二遍」（不是 skip）。"""
    if reuse_from:
        detail["reuse"] = 1
        detail["reuse_from"] = reuse_from


# 环境缺件：块里要用、本机没有的解释器。缺 bash/python3 是环境问题，不是前门数字错。
INTERP_RE = re.compile(r"(?:^|[\s;&|(])(bash|sh|python3|python)(?=\s|$)", re.M)


def missing_tool(script):
    """块要用、本机找不到的解释器 → 返回名字（起进程本身就要 bash，缺了全跑不起来）。"""
    need = ["bash"] + sorted(set(INTERP_RE.findall(script)) - {"bash"})
    for name in need:
        if name in ("python", "python3"):
            found = bool(sys.executable or shutil.which("python3"))
        else:
            found = bool(shutil.which(name))
        if not found:
            return name
    return None


def _shown(nums):
    """报告里露出的数字：口径键 + rc（其余内部键不外露）。"""
    return {k: v for k, v in nums.items() if k in ("pass", "fail", "skip", "total", "of", "rc")}


def _diffs(want, got):
    """期望 vs 实测：缺键与不等分开写文案（缺键不误报成 0）。"""
    diffs = []
    for key, want_val in want.items():
        got_val = got.get(key)
        if got_val is None:
            diffs.append("%s: expected %s, no such number in output" % (key, want_val))
        elif got_val != want_val:
            diffs.append("%s: expected %s, got %s" % (key, want_val, got_val))
    return diffs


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

    # 环境缺件（缺 bash/python3）⇒ SKIP 并写明原因：缺件 ≠ 前门数字错，不判 FAIL run
    miss = missing_tool(script)
    if miss:
        return "skip", {"reason": "missing-tool:%s" % miss, "note": "缺件按环境问题 SKIP，不计入本仓数字"}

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
        # 归因分离：命令跑到底、自己打了 summary 行，红的是它自己的判据 ⇒ 上游/被克隆仓的红，
        # 单列 UPSTREAM FAIL，不再被当成「本仓数字对不上」；数字照比，真对不上另报 drift。
        got, red_summary = measured_numbers(out, rc)
        if rc is not None and err is None and red_summary:
            want = expect_numbers(block.expect_text)
            diffs = _diffs(want, got)
            detail.update(
                {
                    "error": "UPSTREAM FAIL: 被跑的命令自己判红（rc=%s）——归因上游，不计入本仓 drift" % rc,
                    "upstream_fail": 1,
                    "expect": want,
                    "measured": _shown(got),
                    "summary_line": (red_summary or "")[:200],
                }
            )
            if diffs:
                detail["diffs"] = diffs
                return "drift", detail
        return "run", detail

    want = expect_numbers(block.expect_text)
    got, summary_line = measured_numbers(out, rc)
    detail = {
        "rc": rc,
        "attempts": attempts_used,
        "expect": want,
        "measured": _shown(got),
        "summary_line": (summary_line or "")[:200],
        "tail": last_line(out)[:200],
    }
    _mark_reuse(detail, reuse_from)

    if not want:
        return "no-number", detail

    diffs = _diffs(want, got)
    if diffs:
        detail["diffs"] = diffs
        return "drift", detail
    return "ok", detail
