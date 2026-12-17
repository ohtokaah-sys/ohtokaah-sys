"""parity.py — i18n_parity 六项对等闸（快照三项 + README 三项）。

中英两份快照与两份 README 必须说的是同一份东西：版本/章节/数字/命令/标题。
不做 banned-word 检测（译法自由度太大，假红率不可控）；影子期只报不判红。
"""

from __future__ import annotations

import os
import re

from .blocks import FENCE_ANY, FENCE_OPEN, read_lines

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

# ── 追加三项：README 中英对照（命令块 / 关键数字 / 边界段标题）
# 英文只许翻注释：命令逐字相同、数字集合相同、边界段标题按 BOUNDARY_MAP 一一对应
README_ZH = "README.md"
README_EN = "README.en.md"
NUM_RE = re.compile(r"\d+(?:\.\d+)?%?")          # 规格里 \d+ 与 \d+\.\d+% 的合并形态
GLOSS_PAIR_RE = re.compile(r"(\d+(?:\.\d+)?)\s*(?:billion|million|thousand)\s*[（(]\s*(\d[\d.,]*)\s*[亿万]")
ZH_HINT_RE = re.compile(r"不能|不该|边界|脱敏|限制")
EN_HINT_RE = re.compile(r"cannot|can't|limit|boundar|scope", re.I)
# 边界段标题一一对应表：显式写死（不模糊匹配、不猜），改标题必须同步改这张表
BOUNDARY_MAP = (("## 不能干什么", "## What it cannot do"),
                ("## 谁该用", "## Who should use this"),
                ("## 脱敏口径", "## Desensitization scope"))

def bash_commands(lines):
    """bash 块去注释、折成一行 -> [(起始行号, 命令)]；非 bash 块不算。"""
    out, lang, start, buf = [], False, 0, []
    for i, line in enumerate(lines, 1):
        if not lang and FENCE_OPEN.match(line):
            lang, start, buf = True, i, []
        elif lang and FENCE_ANY.match(line):
            cmd = " ".join(" ".join(buf).split())
            if cmd:
                out.append((start, cmd))
            lang = False
        elif lang and not line.strip().startswith("#"):
            buf.append(re.sub(r"\s+#.*$", "", line).strip())
    return out

def cmd_parity(zh_lines, en_lines):
    """命令块集合必须相等；红时点名哪条命令（文件:行号 + 命令原文）。"""
    zh, en = bash_commands(zh_lines), bash_commands(en_lines)
    zh_set, en_set = {c for _, c in zh}, {c for _, c in en}
    diffs = ["en-only %s:%d「%s」" % (README_EN, n, c[:70]) for n, c in en if c not in zh_set]
    diffs += ["zh-only %s:%d「%s」" % (README_ZH, n, c[:70]) for n, c in zh if c not in en_set]
    return diffs, "bash 块 %d 条（zh=%d en=%d）" % (len(zh), len(zh_set), len(en_set))

def num_index(lines):
    """token -> 行号集合（注释行也算：注释里改数字同样红）。"""
    idx = {}
    for i, line in enumerate(lines, 1):
        for m in NUM_RE.finditer(line):
            idx.setdefault(m.group(0), set()).add(i)
    return idx

def num_parity(zh_lines, en_lines):
    """数字集合必须相等；英文多出的，仅当同段有「t billion (中文数字+亿/万)」配对才放行。"""
    zh, en = num_index(zh_lines), num_index(en_lines)
    zh_only = sorted(set(zh) - set(en))
    extra = {t: ls for t, ls in en.items() if t not in zh}
    gloss = {t for t, ls in extra.items() if all(any(m[0] == t and m[1] in zh
             for m in GLOSS_PAIR_RE.findall(en_lines[i - 1])) for i in ls)}  # 只认「8.65 billion (86.5 亿)」配对
    diffs = ["zh-only=%s" % ",".join(zh_only)] if zh_only else []
    diffs += ["en-only=%s@行%s" % (t, ",".join(map(str, sorted(extra[t]))))
              for t in sorted(set(extra) - gloss)]
    return diffs, "数字 zh=%d en=%d 个（括注放行 %d）" % (len(zh), len(en), len(gloss))

def head_parity(zh_lines, en_lines):
    """边界段标题：映射表逐对存在、位置相同；未入表的边界类标题也算红。"""
    zh, en = ([l.rstrip() for l in x if l.startswith("## ")] for x in (zh_lines, en_lines))
    diffs = []
    for z, e in BOUNDARY_MAP:
        if (zh.count(z), en.count(e)) != (1, 1):
            diffs.append("缺对「%s」↔「%s」(zh=%d en=%d)" % (z, e, zh.count(z), en.count(e)))
        elif zh.index(z) != en.index(e):
            diffs.append("位置不等「%s」zh#%d↔en#%d" % (z, zh.index(z) + 1, en.index(e) + 1))
    diffs += ["未入表 %s「%s」" % (README_ZH, h) for h in zh if h not in dict(BOUNDARY_MAP) and ZH_HINT_RE.search(h)]
    diffs += ["未入表 %s「%s」" % (README_EN, h) for h in en if h not in {e for _, e in BOUNDARY_MAP} and EN_HINT_RE.search(h)]
    return diffs, "%d 对边界段标题" % len(BOUNDARY_MAP)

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
    """六项：版本号 / 章节数 / 关键数字 + README 命令块 / 数字 / 边界段标题。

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

    # 4-6 README 中英对照：命令块 / 关键数字 / 边界段标题
    missing = [n for n in (README_ZH, README_EN) if not os.path.isfile(os.path.join(root, n))]
    if missing:
        records += [{"check": c, "status": "fail", "detail": "missing " + ",".join(missing)}
                    for c in ("readme_cmds", "readme_nums", "readme_heads")]
    else:
        zl, el = read_lines(os.path.join(root, README_ZH)), read_lines(os.path.join(root, README_EN))
        for name, (diffs, ok_detail) in (("readme_cmds", cmd_parity(zl, el)), ("readme_nums", num_parity(zl, el)),
                                         ("readme_heads", head_parity(zl, el))):
            records.append({"check": name, "status": "fail" if diffs else "ok",
                            "detail": " | ".join(diffs) or ok_detail})

    n_fail = sum(1 for r in records if r["status"] == "fail")
    return records, len(records) - n_fail, n_fail