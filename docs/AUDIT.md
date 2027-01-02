# 复核记录 · 命令怎么复跑、数字怎么复算

本文件收的是**从 README 首屏移下来的自证式说明**——原话逐字照抄，一条没删，只是不再摆在门口。
移走的原因：首屏要回答「这是什么 / 怎么跑 / 能看什么 / 边界」；「命令当时是怎么跑的、闸怎么判的、状态怎么定」属于复核材料，放在这里给愿意深看的人。三条命令、期望数字、劝退句、脱敏声明仍在 README。

中文原文与英文原文并列保留（改造前的 `README.md` / `README.en.md`，逐字）。

## 1. 三条命令当时是怎么跑的

**原文（中文）**

- 不用先读完下面两份文档：三个公开仓各有一条命令，从零克隆到出结果，都在 5 分钟内。
- 三条命令于 **2026-12-15** 在本机（Linux + bash + python3，只用系统自带包）从**空目录**逐个实跑过；下面的「期望输出」都是当时的真实回显，不是设计意图。

**Original（English）**

- You do not need to read the two documents below first: each of the three public repositories has one command that goes from a fresh clone to a result, all within 5 minutes.
- All three commands were actually run one by one from an **empty directory** on **2026-12-15** on this machine (Linux + bash + python3, system packages only); the "expected output" below is the real output from that run, not design intent.

最近一次复跑（本机实测，命令与 README 完全一致）见本文件末尾「复跑记录」。

2026-12-26 校正注：上面两条原文是改造前的逐字存档，保留不改；其中「三个公开仓各有一条命令」实为 2 个公开仓 3 条命令（qing-plugins 两条、hermes-capability-forest 一条），README 中英文已改。

## 2. 门禁自检：探针自检与「条数不钉死」

**原文（中文）**

- 6 条门禁自检，判据写在仓里、不写在文档里；末段打印 `SUMMARY`。
- 期望输出（含）：`SUMMARY pass=6 fail=0 total=6`，RC=0。末行是探针自检：`PROBE 期望比对有效（expected 改错 ⇒ RC=1，BLOCK → 不一致）`。
- 一条命令吐出**当前全部**检查的结果（条数以命令现读为准），stdout 只有一段 JSON（结构化、可直接给机器读）。
- 期望末段：`"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`，RC=0；**条数不钉死**（`tools/ci_entry.py --json` 现读 `total`，加一项检查不该让这一行过期）。
- `examples/cm01` 是「门禁判据」的可跑夹具：10 条 accept/reject 对 + 1 条失败关闭探针（拿不存在的规则表路径去判一条只读命令，必须 block，不许 fail-open）。

**Original（English）**

- 6 gate self-checks; the enforcement rules live in the repository, not in the docs; the last section prints `SUMMARY`.
- Expected output (includes): `SUMMARY pass=6 fail=0 total=6`, RC=0. The final line is the probe's own self-check: `PROBE 期望比对有效（expected 改错 ⇒ RC=1，BLOCK → 不一致）`.
- One command prints the results of **all current** checks (count as printed by the command); stdout is a single JSON block (structured, directly machine-readable).
- Expected tail: `"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`, RC=0; **the count is not pinned** (`tools/ci_entry.py --json` reads `total` as printed by the command — adding a check should not make this line stale).
- `examples/cm01` is a runnable fixture for "gate enforcement rules": 10 accept/reject pairs plus 1 fail-closed probe (point the decision at a nonexistent rules-table path for a read-only command — it must block, never fail open).

## 3. 证据怎么读

**原文（中文）**

- **解决什么问题**：回答「这套东西现在能干什么、哪些干不了、边界在哪」——不用读实现，也不用相信自我评价，每条能力都指回它做过的事。
- **怎么读证据**：每条能力都附「怎么算成功 / 什么情况会失败」，并标出证据强弱；做不到的部分直接写成限制，不藏进附录。

**Original（English）**

- **What problem it solves**: it answers "what this thing can do now, what it cannot do, and where the boundaries are" — without reading the implementation and without trusting self-assessment; every capability points back to something it has actually done.
- **How to read the evidence**: every capability carries "what counts as success / what makes it fail" and states how strong the evidence is; the parts it cannot do are written out as limitations, not tucked into an appendix.

## 4. 仓库状态口径与复跑

**原文（中文）**

- 下列 10 个仓是本账号当前**全部自有公开仓**（`gh repo list ohtokaah-sys --visibility public` 现读，2027-01-02 为 10 个自有 + 1 个上游 fork `hermes-agent-1`，共 11 个公开仓；fork 用于向上游提 PR，不计入自有仓）。状态口径只有三条，写死在这里：**现役** = 2026-12 仍有提交、且 README 没有退役自述；**归档** = GitHub `archived=true`（只读保留）；**早期实现** = 本仓早期表里自述为早期、此后不再更新。判不了的不猜——本表 10 行（自有仓），没有「未标」项。
- 上表怎么来的，可自己复跑（本机 `gh 2.45.0`，2027-01-02 实测）：
- 实测回显（只截仓库名列，顺序与 gh 返回一致）：
- **版本前提**：`--visibility` 自 **gh 2.28** 起支持（2.28 之前没有这个参数，旧教程用裸布尔开关 `public` 的写法已被废弃、会打 deprecation 警告）；照旧教程抄会得到警告或失败，以 `--visibility public` 为准。
- 早期 9 个单插件仓库已合并至 `qing-plugins`（`packages/` 下）；原仓一律保持**私有 + archived**（含 `hermes-plugin-system_prompt_stability`，未删除，仅归档，匿名访问一律不通），不再对外维护。

**Original（English）**

- The following 10 repositories are this account's **full set of self-owned public repositories** right now (`gh repo list ohtokaah-sys --visibility public`, read live, 2027-01-02: 10 self-owned + 1 upstream fork `hermes-agent-1`, 11 public repositories in total; the fork is used for pull requests to the upstream and is not counted as self-owned). There are only three status values, fixed here: **active** = still has commits in 2026-12 and its README does not declare retirement; **archived** = GitHub `archived=true` (kept read-only); **early implementation** = described as early in this repository's earlier table, not updated since. What cannot be determined is not guessed — this table has 10 rows (self-owned) and no "unmarked" entries.
- You can re-run how the table above was produced yourself (this machine runs `gh 2.45.0`, measured 2027-01-02):
- Real output (repository-name column only; order matches what gh returned):
- **Version prerequisite**: `--visibility` has been supported since **gh 2.28** (before 2.28 the parameter did not exist; the old tutorials' bare boolean flag `public` form is deprecated and prints a deprecation warning); copying the old tutorials will get you a warning or a failure — `--visibility public` is the form to use.
- The 9 earlier single-plugin repositories have been merged into `qing-plugins` (under `packages/`); the original repositories are all kept **private + archived** (including `hermes-plugin-system_prompt_stability` — not deleted, only archived, and unreachable for anonymous access), and are no longer maintained externally.

`gh` 复跑（原文照抄，两个语言版本同一条命令）：

```bash
gh repo list ohtokaah-sys --visibility public --limit 100 | wc -l
```

当时实测回显（原文照抄，只截仓库名列）：

```
ohtokaah-sys/hermes-agent-1
ohtokaah-sys/ohtokaah-sys
ohtokaah-sys/knowledge-base
ohtokaah-sys/qing-plugins
ohtokaah-sys/gate-platform-selftest
ohtokaah-sys/hermes-qing
ohtokaah-sys/hermes-progressive-disclosure
ohtokaah-sys/hermes-capability-forest
ohtokaah-sys/ppt-master-kit
ohtokaah-sys/dsh-plugins
ohtokaah-sys/hermes-memory-architecture
```

（2026-12-26 现读新增 1 个公开仓 `ohtokaah-sys/hermes-agent-1`，GitHub 标为 `public, fork`，是上游 fork、不计入自有仓。2027-01-02 现读新增 1 个自有公开仓 `ohtokaah-sys/gate-platform-selftest`（迭代 11 MU-17 门禁平台语义自测仓，2026-12-28 推送；5 个 MU-17 探针 PR 已于 2027-01-02 关闭）⇒ 自有公开仓 10 个、加 fork 共 11 个公开仓。）
(Read live on 2026-12-26: one more public repository, `ohtokaah-sys/hermes-agent-1`, marked `public, fork` on GitHub — an upstream fork, not counted among the self-owned repositories. Read live on 2027-01-02: one more self-owned public repository, `ohtokaah-sys/gate-platform-selftest` (iteration 11 MU-17 gate-platform semantics self-test repository, pushed 2026-12-28; its 5 MU-17 probe PRs were closed on 2027-01-02) ⇒ 10 self-owned public repositories, 11 public repositories in total with the fork.)

## 5. 「这是什么」一节的原句（已移到首屏开头）

**原文（中文）**

- 一套常驻的 AI 工作系统：读材料、出成品、跨月记事、按时自己干活。

**Original（English）**

- An always-on AI working system: it reads materials, produces finished deliverables, keeps notes across months, and does its own work on schedule.

## 6. 复跑记录（2026-12-18，本机实测）

改造后连跑三次，命令与 README 完全一致（`python3 -m tools.front_door_check --timeout 300`），末两行原样照抄。

普通运行 #1（21:48）
```
SUMMARY front_door pass=6 fail=0 drifted=0 noref=0 of 6 reused=3
SUMMARY i18n_parity ok=6 fail=0
RC=0
```

普通运行 #2（21:50）
```
SUMMARY front_door pass=6 fail=0 drifted=0 noref=0 of 6 reused=3
SUMMARY i18n_parity ok=6 fail=0
RC=0
```

`--strict` 运行（21:51）
```
SUMMARY front_door pass=6 fail=0 drifted=0 noref=0 of 6 reused=3
SUMMARY i18n_parity ok=6 fail=0
RC=0
```

三次 RC 均为 0。三条命令的实测值与 README 期望一致：`pass=6 fail=0 total=6` / `pass=22 fail=0 skip=0 total=22` / `pass=11 fail=0 of 11`。

> 2026-12-26 复跑（迭代8 R1→R3）：第二条命令的期望值已随代码现数变为 `pass=25 fail=0 skip=0 total=25`（本机 fresh clone `--depth 2` 实测 RC=0；R1 时为 23，R3 接线新增 `meta_r3` 与 `name_hygiene` 两步后为 25）；README 命令块已把该条 `--depth 1` 改成 `--depth 2`（`declaration` 检查需要 `HEAD~1`）。前门 `python3 -m tools.front_door_check --strict` 复跑 `pass=6 fail=0 total=6` RC=0。森林仓那条同日复跑（2026-12-26 17:34 +08，本地 fresh clone `fe6270f`，无需出网，`bash examples/cm01/run.sh`）：RC=0，末行 `SUMMARY cm01 pass=11 fail=0 of 11`（只依赖本仓 + python3 标准库，不需 qing 兄弟仓）。

> 2026-12-27 复跑（迭代9 R4）：第二条命令的期望值随代码现数变为 `pass=27 fail=0 skip=0 total=27`（R3b/R3c 新增 `declarations` 与 `attack_surface` 两步）；且该条命令改为**全量 clone**（去掉 `--depth 2`）——`gen_declarations --check` 需 `git log --all` 全历史别名计数，shallow clone 下现算只见可见提交（会得 0），自 2026-12-27 起 shallow 一律返回 `UNVERIFIED` rc=2（不误红、不装绿），full clone 才严格 `--check`。前门 `python3 -m tools.front_door_check --strict` 复跑 `pass=6 fail=0 total=6` RC=0。

> 2026-12-27 复跑（迭代10 R4）：第二条命令的期望值随代码现数变为 `pass=30 fail=0 skip=0 unverified=0 total=30`（T6 接线新增 `generalization`（三态出口/provider e2e/scope e2e）、`attack_battery`、`portability_literals` 三步）；qing-plugins 引用 `4149cdad` → **`223de89`**（iter10 T7 最终基线；anchor 由 `release-gate.policy.yaml` 的 `anchor.provider=api`（ls-remote 受保护 ref）解析——本地无 CI 事件负载；CI 上建议 `provider=event`）。`attack_battery --tree .` = `reproduced=0 guarded=28 error=0 controls_ok=True`。前门 `python3 -m tools.front_door_check --strict` 复跑 `pass=6 fail=0 total=6` RC=0。

> 2026-12-30 迭代12 T12-7 更新 pin（重钉 9f10b1b）：qing-plugins 引用 `223de89` → **`9f10b1b21eddc735f575bf5ff54c52d54244908c`**（短 `9f10b1b`，已 push 到远端 main，`git ls-remote origin main` 回读确认；相对 `6774267` 共 66 个提交：代码基线 `e3edb78` = T12-9+T12-10，T12-7 文档提交 `5a0e1b0`，T12-11 workflow bootstrap 修复 = `gate.yml` push 事件 checkout `after`、PR 仍 `base.sha`，T12-12 = t4c1/t4dfix2 静态审计同步到 T12-11 push 规则；全量 runner 47/42/0/5 369.7s 为主控回显）。README 的 5 分钟块已加固定 checkout 命令。**本轮未复跑三条 quickstart 命令**（README 期望值仍为 2026-12-27 实测：前门 6/6、ci_entry 当时 30 步、森林 cm01 11/11；`python3 tools/ci_entry.py --list` 现读 21 步名目——与 summary 的总计口径不同，以 `--json` 回显为准）。

网络出口说明：当天本机直连 GitHub 出现 GnuTLS 抖动（clone 连续失败），三次运行都经本机自身 SOCKS5 出口（`https_proxy=socks5h://127.0.0.1:1080`）拉取；除出口之外命令一字未改，期望数字也未因出口不同而变。

> 2026-12-30 迭代13 最终对齐（重钉 3e056e5）：qing-plugins 引用 `9f10b1b` → **`3e056e590bf03e99459838def149158fc81f2460`**（短 `3e056e5`，已 push 到远端 main，`git ls-remote origin main` 回读确认；相对 `6774267` 共 106 个提交；`3e056e5` 为最终 docs 口径修正提交（docs-only：只改 README/KNOWN_LIMITS 中英 4 个 md）；其前结构：代码 `deb357b` = B1–B6，B3fix `34392dd`/`deb357b`，文档 `f0929a3`，B7fix `ff7e3f0`/`965b6a4` 把 `KNOWN_LIMITS*.md` 入 neutral 文档白名单并重生成 manifest digest）。口径：50 个 selftest 模块、clean-env runner 50/45/0/5（verify9 388.9s @ `deb357b`；B7fix clean 392.5s @ `965b6a4`）、tracked 504、manifest 33 items rc0、quality 205/0、ci_checks 15/15、t13b3 19/19、t4dfix3 10/10、attack battery guarded=28 error=0；CI run `52706211133` 6/6 jobs success（headSha `3e056e5`，2026-12-30 `gh run view` 回读；上一提交 `965b6a4` 的 `52694833897` 也 6/6）、gate-shadow `52706211263` success（上一提交 `965b6a4` 的 `52694833791` success）。**本轮未复跑三条 quickstart 命令**（README 期望值仍按 2026-12-27 实测口径；`ci_entry --json` 条数以命令现读为准）。enforcement 仍未启用（F01/F04/F06/F10 为平台残余）。

## 7. 同行评审与其他外部意见（事实边界）

- 本仓不是团队成果：没有公司资源，没有外部采用，也不代表任何公司的立场。
- 个别同行评审意见确实存在：同批公开的 `hermes-capability-forest` 仓 Makefile 中注明，2026-12-15 收到过三方同行评审（§4 证据可核验比例、§5.6 复核时限闸等条目即按该意见补充）；评审人身份未公开。
- 除此之外没有其他已知外部评审。

**Peer review and other outside comments (facts only)**

- These repositories are not team output: no company resources, no external adoption, and nothing here speaks for any company.
- A few peer-review comments do exist: the Makefile of the companion public repository `hermes-capability-forest` notes that on 2026-12-15 a three-party peer review was received (the evidence-verifiability ratio (§4) and review-due gate (§5.6) entries were added in response); the reviewers are not named in public.
- No other outside review is known.
> 2026-12-30 迭代14 最终对齐（重钉 `a05d86e`）：qing-plugins 引用 `3e056e590bf03e99459838def149158fc81f2460` → **`a05d86e90efd6150b3c4a8b5540c9f5fcf118544`**（短 `a05d86e`，已 push 到远端 main，GitHub ref 回读确认；相对 `6774267` 共 140 个提交；B1–B6 已合并，B5fix docs 终态 +1）。口径：51 个 selftest 模块（50 + 聚合 selftest；clean-env runner `total=51 pass=46 fail=0 unverified=5 timeout=0`，verify13 392.8s @ `246a2e6`、B1 430.1s、并发 510.7s）、tracked 505、manifest 33/10 rc0、quality 205/0、ci_checks 15/15、t12_5 66/66、t5c6 7/7、t12fix6b 28/28、t4dfix4c 13/13、t4b3e 6/6、t7c2 15/15、privacy TOTAL 0 SCANNED 498（B5fix 复测 497，差 1 未定位）。CI：`52768241130` 回读为未通过（portable 3.11 declaration_consistency `UNVERIFIED(no-base-anchor)` rc=2，fail-fast 取消 3.10/3.12；已报主控待复跑，不写成绿）；gate-shadow `52768241127` success。预审 v1.21：P0=0；19 P1 中 15 关闭/2 部分/2 backlog；残余：YAML-only env_policy/attack_surface 仍 rc2、--profile 仅 blackbox、第三方 39/50、base 快照无锚 P2、ci_boundary 66 不在 51 runner、t12fix4f 并发子步超时。enforce 仍未启用。
> 2026-12-30 迭代14 最终 HEAD 对齐（重钉 `a05d86e`）：`4e802c1` 已被 `a05d86e` 取代（作废）——push 时 remote main==HEAD，api anchor 自锚被 B3 拒绝（portable 3.11 declaration_consistency UNVERIFIED(no-base-anchor) rc=2，run 52768241130 失败）；修复=`ci.yml` portable ci_checks 显式传事件 base anchor + lock。新 pin：**`a05d86e90efd6150b3c4a8b5540c9f5fcf118544`**（短 `a05d86e`，已 push，远端 main 回读确认；相对 `6774267` 共 149 个提交，本机 worktree 现读）；tracked 505；selftest 51（50 + 聚合 selftest）；runner 51/46/0/5；manifest/quality 绿。CI：run `52770601383`（headSha a05d86e）：回读为**未全绿**：portable 3.10/3.11/3.12+secrets success，full/evidence completed failure（真实 FAIL：meta_r3、gate_selftests total=51 pass=45 fail=1 unverified=5 417.4s、attack_battery reproduced=1 guarded=27），已报主控待修/复跑、gate-shadow `52770601337` success。残余同迭代14（YAML-only env_policy/attack_surface rc2、--profile 仅 blackbox、第三方 39/50、base 快照无锚 P2、ci_boundary 66 不在 51 runner、t12fix4f 并发子步超时）；enforce 仍未启用。
> 2026-12-30 迭代14 最终 HEAD 再对齐（重钉 `a05d86e`）：`dd80f4a` 已被 `a05d86e` 取代（作废）——dd80f4a 的 CI（52770601383）full/evidence 失败（meta_r3、attack_battery 因 push 自锚 no-base-anchor、gate_selftests 并发子步超时）；修复=ci.yml portable anchor、meta_r3 推父提交作受保护 base、attack_battery 传 HEAD~1 anchor、t12fix4f 子步超时 120→300、lock regen。新 pin：**`a05d86e90efd6150b3c4a8b5540c9f5fcf118544`**（短 `a05d86e`，已 push，GitHub ref 回读确认；相对 `6774267` 共 149 个提交，compare API 回读 ahead_by=144）；tracked 505。CI：run `52774955139`（ci）收口回读时 in_progress（portable 3.10/3.11/3.12+secrets success，full/evidence 进行中；未写绿，以主控最终回读为准）；`52774955194`（gate-shadow）success。残余同迭代14（YAML-only env_policy/attack_surface rc2、--profile 仅 blackbox、第三方 39/50、base 快照无锚 P2、ci_boundary 66 不在 51 runner、t12fix4f 并发子步超时）；enforce 仍未启用。
> 2026-12-30 迭代14 最终终态（重钉 `a05d86e`）：新 pin **`a05d86e90efd6150b3c4a8b5540c9f5fcf118544`**（短 `a05d86e`，已 push，GitHub ref 回读确认；compare `6774267...a05d86e` ahead_by=148）；tracked 505；selftest 51（50+聚合 selftest）；runner 以 CI full 绿为准。CI `52782097212` **6/6 completed success**（portable 3.10/3.11/3.12、secrets、full、evidence；headSha a05d86e）；gate-shadow `52782097279` completed success。前序 `a41457e`/`dd80f4a` 作废（dd80f4a full/evidence 失败：meta_r3、attack_battery 自锚 no-base-anchor、t12fix4f 子步超时；已在 a41457e 修，t12fix4f 子步超时已 300s）。残余同迭代14（YAML-only env_policy/attack_surface rc2、--profile 仅 blackbox、第三方 39/50、base 快照无锚 P2、ci_boundary 66 不在 51 runner）；enforce 仍未启用。
> 2026-12-30 最终 HEAD 再对齐（重钉 `a05d86e`）：新 pin **`a05d86e90efd6150b3c4a8b5540c9f5fcf118544`**（短 `a05d86e`，docs-only，已 push，GitHub ref 回读确认；compare `6774267...a05d86e` ahead_by=149；tracked 505）。docs-only 内容：README/KNOWN_LIMITS 中英把代码/CI 基线更新到 `e9e93e5`（148 commits / CI 52782097212 6/6 / shadow 52782097279），并说明后续 docs-only 不复述自身 SHA。CI：`52796985845` 收口回读时 in_progress（portable 3.10/3.11/3.12+secrets success，full/evidence 进行中；未写绿，以主控最终回读为准）、gate-shadow `52796985866` completed success。残余同迭代14（YAML-only env/attack_surface rc2、--profile 仅 blackbox、第三方 39/50、base 快照无锚 P2、ci_boundary 66 不在 51 runner、t12fix4f 子步超时 300s）；enforce 仍未启用。
> 2026-12-30 迭代15 最终终态（重钉 `233441e`）：新 pin **`233441e76ff81bec422f26c22198333fcf94ee0f`**（短 `233441e`，已 push，GitHub ref 回读确认；compare `6774267...233441e` ahead_by=184）；tracked 505；selftest 51（50+聚合 selftest）；docs 写代码/CI 基线 `ebbcfad`（180 commits）。新计数：t12_5 82/82（CI 环境清平台锚）、t5c6 11（8 pass/3 unverified/0 fail）、t12fix6b 37/37（部署字面改 policy 派生，portability 0 命中）、t13b1 32/32、ci_checks 15/15、meta 64/64、privacy TOTAL 0/SCANNED 497、runner 51/46/0/5（TMPDIR=/tmp）。CI：`52903729445` 收口回读时 in_progress（portable 3.10/3.11/3.12+secrets success，full/evidence 进行中；未写绿，以主控最终回读为准）；`52903729541`（gate-shadow）completed success。新披露：P2-3（tools/ci_contract.py 是候选代码，判定器与被审对象同源不能自证；enforce 未启用 backlog）、P2-new（runner TMPDIR 不得位于 git 工作树内；Hermes 默认 ~/.hermes/cache/scratch 在 git 树内会 4 项假红；验收/CI 用 TMPDIR=/tmp）；残余同迭代14；enforce 仍未启用。
> 2026-12-30 迭代15 残余清零（重钉 `4be15e7`）：新 pin **`4be15e786c2f75e7cb2d41438663afe9ab6e6231`**（短 `4be15e7`，已 push，GitHub ref 回读确认；compare `6774267...4be15e7` ahead_by=243）；tracked 508；selftest 51（50+聚合）。已关闭：B7 TMPDIR 已修（默认 TMPDIR 全量 51/46/0/5；P2-new 关闭）、B9 YAML-only 已修、B10 --profile 主链 10 步消费（ci_checks/name_hygiene/manifest_check/privacy_scan/declarations/attack_surface/trustroot_gate/gate_selftests/portability_literals/meta_r3；generalization/attack_battery 不是 policy 消费者）、B14/B8 base 快照权威 + base ledger snapshot-change 批准 + push before 锚（无锚仅显式 local-dev；W fd7a1ed/F 34509ca）、B11/B13 第三方矩阵 51 selftests pass=15 fail=0 unverified=36（5 name-key + 31 fixture-missing）；qing@local 入 policy allowed_emails（B11 两 commit 身份）。计数：quality 207/0、t12_5 82/82、t4b2 16/16、t4c2 22/22、t7c2 15/15、t12fix4f 16/16、t12fix6b 37/37、t12fix9 12/12、t13b1 32/32、ci_checks 15/15。CI：52951325187（ci，headSha 4be15e7）**6/6 completed success**、52951325214（gate-shadow）completed success。残余：enforce 未启用；平台 required ci_contract 候选代码/F01/F04/F06/F10；31 fixture-missing 已披露。docs 将随后文档轮更新为 4be15e7（最终 HEAD 可能 docs-only D，double-anchor）。
> 再前进 `4be15e7`（243 commits）：修 portability 从 allowed_emails 派生 qing 造成 61 命中（`check_portability_literals` 跳过 @local 身份）；重生成 snapshot/lock；t12_5 82/82、t12fix8 15/15；前序 `2952e19` CI 52948356750 failed（portability_literals）。
> 2026-12-31 迭代16 最终态（重钉 `e368b9c`）：新 pin **`e368b9c18024713bb18936a36cb7857a4eabdce2`**（短 `e368b9c`，已 push，代码基线；相对 `6774267` 281 commits；`git rev-list --count e368b9c` = 288；提交身份：203 条 `ohtokaah-sys`（GitHub noreply 提交邮箱）+ 83 条 `ohtok`（GitHub noreply 提交邮箱）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明），policy allowed_emails 已声明；不再称全部 noreply）。最终 main HEAD 为 docs-only `3b96ff5b3b7a3dda506ebeb62f81ee88c11b6fb4`（282 commits，double-anchor）。tracked 512；selftest 52 个模块 + 聚合 = runner total 53；clean-env runner 两轮（scratch 468.4s / TMPDIR=/tmp 455.4s）53/48/0/5（unverified_name_key 5 项、fixture_missing 0 项）。计数：t12_5 107/107、t4b2 16/16、t4c2 22/22、t7c2 15/15、t12fix8 15/15、t4b4a 22/22、t12fix6b 37/37、t12fix9 12/12、t13b1 34/34、t12fix4f 16/16、t5c6 11（8/3/0）、t16b1 18/18、t16s3 PASS、t4b4b 30/30、t13b3 27/27、quality 209/0 RC0、manifest 33/10 OK、ci_checks 15/15（需完整 40-hex 锚）、attack_surface 25/25 envs 44 RC0、trustroot RC0、portability scanned 378 literals 12 hits 0、privacy TOTAL 0 / SCANNED 512 / tracked 512 / skipped 0 verdict unverified（human_names off, rc2）；第三方矩阵（C6 脚本化 `make third-party-matrix`）total 53 pass 16 fail 0 unverified 37（5 name-key + 32 fixture-missing）。CI：run 53033899423（headSha 3b96ff5）**6/6 completed success**（portable 3.10/3.11/3.12、secrets、full、evidence）；gate-shadow 53033899345 completed success。迭代16 修复：C1 snapshot-change 必须 target_digest 精确绑定（`ca2dc789…`，W 4e3b6fd；旧无摘要记录无效；base 锚 40-hex、非 HEAD、严格祖先）；C2 manifest discovery 捕 BaseException/SystemExit 空壳 fail-closed、runner 结构化 unverified（fixture-missing 不得被 name-key 吞）、ci_entry 步级超时+进程组；C3 privacy 全 tracked（setup.cfg 等纳入；不可解码/二进制显式 SKIPPED；维度 unverified 进顶层 verdict）、portability @local 精确 token；C4 data_subject/attack_surface 用被审根上下文；C5 --profile 端到端（t13b3 27/27）；C6 第三方矩阵脚本化；P2：KNOWN_LIMITS.en.md、blackbox no-key→unverified、--local-dev CLI、GATE_ALLOW 留痕、evidence 预算派生、--only 空集 rc2、regenerate 文案；CI 修复：`.gitleaks.toml` 仅 t16s3 夹具路径 allowlist（运行时拼接）、t12fix4_anchor commit-tree 固定 fixture 身份、evidence `_ci_unverified_marker` 按步骤分节只认结构化 reason。文档纠错：SCANNED 512、quality 209/0、205/207 已消、私有 handoff 路径移除、`DSH_kaah`→`<workspace>`、旧家目录/历史路径不 rewrite 如实披露、B8 新口径。残余：enforce 未启用/shadow-only；平台 required `ci_contract` 候选代码（F01/F04/F06/F10）；32 fixture-missing；ci_boundary 107 不在 53 runner；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）。
> 2027-01-01 迭代17 最终态（重钉 `85322a5`）：新 pin **`85322a57e7afbc921277a5e8df047dcbbeb63eb1`**（短 `85322a5`，已 push，代码基线；相对 `6774267` 314 commits；`git rev-list --count 85322a5` = 321；tracked 514；提交身份：236 条 `ohtokaah-sys`（GitHub noreply 提交邮箱）+ 83 条 `ohtok`（GitHub noreply 提交邮箱）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）；不再称全部 noreply）。最终 main HEAD 以实际 ls-remote 回读为准：本轮回读为 `85322a57e7afbc921277a5e8df047dcbbeb63eb1`（321 commits，与 pin 同锚；若后续 docs-only D2 提交落地则为 315/322，double-anchor）。selftest 53 个模块 + 聚合 = runner total 54；clean-env runner 两轮 54/49/0/5（unverified_name_key 5 项、fixture_missing 0 项）。计数：t12_5 124/124、t16b1 35/35、t12fix4_anchor 34/34、r17b3 16/16、t7c2 15/15、t13b1 46/46、t13b3 27/27、quality 210/0、manifest 33/10 OK、ci_checks 15/15（需完整 40-hex 锚）、privacy TOTAL 0 / SCANNED 514 / tracked 514 / skipped 0 verdict unverified、portability scanned 379 / literals 12 / hits 0、attack_surface 25/25 envs 44、trustroot RC0；第三方矩阵（C6 脚本化 `make third-party-matrix`）默认 total 54 pass 16 fail 0 unverified 38（5 name-key + 33 fixture-missing）RC0。CI：run 53148201030（headSha 85322a5）**6/6 completed success**（portable 3.10/3.11/3.12、secrets、full、evidence）；gate-shadow 53148200981 completed success；分支保护 6 项必需检查 / strict / enforce admins / reviews=1。迭代17 修复：R17-01…09 + Fix3/Fix4——v1→v2 精确 digest、os._exit/零输出全 plain marker、可信路径禁 local-dev、attack_surface --root、二进制 skipped 拒、矩阵预算单源 300s、profile 守卫派生、docs 事实、trustroot scan_roots、t12_5 环境隔离。残余：平台 required `ci_contract` 候选代码 + F01/F04/F06/F10；enforce 未启用/shadow-only；33 fixture-missing；ci_boundary 124 不在 54 runner；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）。
> 2027-01-02 迭代18 最终态（重钉 `87ee246`）：新 pin **`87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`**（短 `87ee246`，已 push，代码基线（A9）；相对 `6774267` 322 commits；`git rev-list --count 87ee246` = 329；tracked 516；提交身份：244 条 `ohtokaah-sys` + 83 条 `ohtok`（均为 GitHub noreply 提交邮箱）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）；不再称全部 noreply）。最终 main HEAD 以实际 ls-remote 回读为准：本轮回读为 `87ee246e3831b3e7a6f5afbd0340e71dbd5acea5`（329 commits，与 pin 同锚；若后续 docs-only D3 提交落地则为 323/330，double-anchor）。selftest 53 个模块 + 聚合 = runner total 54；clean-env runner 两轮 54/49/0/5（unverified_name_key 5 项、fixture_missing 0 项）。计数：t12_5 124/124、t16b1 35/35、t12fix4_anchor 34/34、r17b3 16/16、t7c2 15/15、t13b1 46/46、t13b3 27/27、quality 210/0、manifest 33/10 OK、ci_checks 15/15（需完整 40-hex 锚）、privacy TOTAL 0 / SCANNED 516 / tracked 516 / skipped 0 verdict unverified、portability scanned 380 / literals 12 / hits 0、attack_surface 25/25 envs 44、trustroot RC0；第三方矩阵（C6 脚本化 `make third-party-matrix`）默认 total 54 pass 16 fail 0 unverified 38（5 name-key + 33 fixture-missing）RC0；机读 release-facts（`release-facts.json` + `tools/release_facts.py`）tracked 516 / selftest 53 / runner 54 / manifest 33 / snapshot `1e1fef01` / debt 0、`--check` RC0。CI：run 53169104020（headSha 87ee246）**6/6 completed success**（portable 3.10/3.11/3.12、secrets、full、evidence）；gate-shadow 53169104036 completed success；分支保护 6 项必需检查 / strict / enforce admins / reviews=1。迭代18 清残：①gitleaks allowlist 从整文件 path allowlist 收窄为两条精确 regex（`t12-5-synthetic-fixture-key` + `NEVER_PRESENT_ALIAS_16S3`），全历史实测 no leaks RC0；TEST_BASELINE 复跑（`make baseline` RC0、`gen_baseline --check` RC0）；②CI artifact 字节已回读（仅 gitleaks SARIF；无 gate artifact；workflow 未改）；③新增 `tools/release_facts.py` + `release-facts.json` 单一机读事实源；④`.gitleaks.toml` + `release-facts.json` 入 `CONTROL_EXTRA`（修 `t4dfix3` mixed 类 5 fail）。旧残余 4 项已关闭（TEST_BASELINE / CI artifact 回读 / release-facts 生成器 / gitleaks 路径 allowlist）。残余：平台 F01/F04/F06/F10；enforce 未启用/shadow-only；33 fixture-missing；ci_boundary 124 不在 54 runner；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）；P2-2 缺 marker 记 unverified；上游 PR #173487 OPEN。

> 2027-01-02 迭代19 最终态（重钉 `0bbc090`）：新 pin **`0bbc0906eeb87c229e1e7ef88ebb7dd70bf419b5`**（短 `0bbc090`，已 push，代码基线（A13）；相对 `6774267` 352 commits；`git rev-list --count 0bbc090` = 359；tracked 519；提交身份：274 条 `ohtokaah-sys` + 83 条 `ohtok`（均为 GitHub noreply 提交邮箱）+ 2 条 `qing@local`（本地证据身份，policy `allowed_emails` 已声明）；不再称全部 noreply）。最终 main D5 docs-only 以主控 push 后 ls-remote 回读为准。selftest 53 个模块 + 聚合 = runner total 54；clean-env runner 54/49/0/5（unverified_name_key 5 项、fixture_missing 0 项）。计数：t12_5 144/144、t16b1 35/35、quality 212/0、manifest 33/10 OK、privacy TOTAL 0 / SCANNED 519 / tracked 519 / skipped 0 verdict unverified、portability scanned 383 / literals 12 / hits 0；第三方矩阵（C6 脚本化 `make third-party-matrix`，默认）total 54 pass 16 fail 0 unverified 38（5 name-key + 33 fixture-missing）RC0；机读 release-facts（`release-facts.json` + `tools/release_facts.py`）tracked 519 / selftest 53 / runner 54 / manifest 33 / snapshot `de9e8409` / debt 0。CI：run 53320954693（headSha 0bbc090）**6/6 completed success**（portable 3.10/3.11/3.12、secrets、full、evidence）；gate-shadow 53320954767 completed success；分支保护 6 项必需检查 / strict / enforce admins / reviews=1。迭代19 清残：P1 5 项→0——trustroot 空扫描面 fail-closed（rc2 ENV-SCAN-INCOMPLETE）、privacy skipped>0 不再 pass（SKIPPED_FILES unverified rc2）、selftest 结构化结果契约 + plain 步骤机读结果契约、KNOWN_LIMITS.en 补全 KL-03..KL-16 + 7 项文档漂移修复、裸 python3.11 无 PyYAML 修复（t5a2a yaml13 golden 刷新 + t8fix3 fallback yaml_mini）；P2 关闭；sanfix（t5c6 修复、README.en 去 noreply 邮箱字面量、整仓 sanitize RC0 HITS=0）；B5 name-hygiene 路径豁免 + unverified rc 单源 + _check_exec fail-closed + probe tree kill。残余：平台 F01/F04/F06/F10；enforce 未启用/shadow-only；33 fixture-missing；ci_boundary 124 不在 54 runner；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）；P2-2 缺 marker 记 unverified；上游 PR #173487 OPEN；非 Linux 平台未实测（t4b4c 仅 Linux）；policy/trustroot 2 条措辞差异（语义一致，未动）。
