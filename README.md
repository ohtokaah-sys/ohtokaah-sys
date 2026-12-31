# 能力快照 · Capability snapshot

> **English version**: [`README.en.md`](README.en.md)（全文英译；中文为准）

**是什么**：一套常驻的 AI 工作系统——读材料、出成品、跨月记事、按时自己干活。

**来历**：一个人在自己的机器上、给家里 6 个人用的日常系统里，把这套门禁与上下文工程跑了一年多；这些仓是其中能公开的部分，没有公司资源、没有外部采用；个别同行评审意见的出处见 [docs/AUDIT.md](docs/AUDIT.md)——所以这里不给背书，只给判据：每条能力都指回它做过的事，命令都写在页面上，你跑一遍，对不上算我说错。

## 5 分钟怎么跑（从零克隆到出结果）

不用先读完下面两份文档：三条命令分布在两个公开仓（qing-plugins 两条、hermes-capability-forest 一条），从零克隆到出结果，都在 5 分钟内。

三条命令于 **2026-12-15** 在本机（Linux + bash + python3，只用系统自带包）从空目录逐个跑过；当时的完整输出与今天的复跑记录见 [docs/AUDIT.md](docs/AUDIT.md)。

> qing-plugins 引用基线：**`e368b9c18024713bb18936a36cb7857a4eabdce2`**（短 `e368b9c`，2026-12-31 迭代16 最终代码基线，已 push 到远端 main；相对 `6774267` 281 commits；最终 main HEAD 为 docs-only `3b96ff5b3b7a3dda506ebeb62f81ee88c11b6fb4`，282 commits，double-anchor；复跑时先 `git clone https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && git checkout e368b9c18024713bb18936a36cb7857a4eabdce2`）。tracked 512；selftest 52 个模块 + 聚合 = runner total 53；clean-env runner 两轮（scratch 468.4s / TMPDIR=/tmp 455.4s）53/48/0/5（unverified_name_key 5 项、fixture_missing 0 项）；counts：t12_5 107/107、t4b2 16/16、t4c2 22/22、t7c2 15/15、t12fix8 15/15、t4b4a 22/22、t12fix6b 37/37、t12fix9 12/12、t13b1 34/34、t12fix4f 16/16、t5c6 11（8/3/0）、t16b1 18/18、t16s3 PASS、t4b4b 30/30、t13b3 27/27、ci_checks 15/15（需完整 40-hex 锚）、quality 209/0、manifest 33/10 OK、attack_surface 25/25 envs 44、portability scanned 378 hits 0、privacy TOTAL 0 / SCANNED 512 / tracked 512 / skipped 0 verdict unverified、trustroot RC0；第三方矩阵（C6 脚本化，`make third-party-matrix`）total 53 pass 16 fail 0 unverified 37（5 name-key + 32 fixture-missing）。CI：run 53033899423（headSha 3b96ff5，**6/6 completed success**：portable 3.10/3.11/3.12、secrets、full、evidence）、gate-shadow 53033899345 completed success。迭代16 修复：C1 snapshot-change 必须 target_digest 精确绑定（base 锚 40-hex、非 HEAD、严格祖先）；C2 manifest discovery 捕 BaseException/SystemExit 空壳 fail-closed、runner 结构化 unverified、ci_entry 步级超时+进程组；C3 privacy 全 tracked（不再扩展名白名单）、portability @local 精确 token；C4 data_subject/attack_surface 用被审根上下文；C5 --profile 端到端（t13b3 27/27）；C6 第三方矩阵脚本化；P2：KNOWN_LIMITS.en.md、blackbox no-key→unverified、--local-dev、GATE_ALLOW 留痕、evidence 预算派生、--only 空集 rc2；CI 修复：gitleaks 仅 t16s3 夹具路径 allowlist、t12fix4_anchor fixture 身份、evidence marker 只认结构化 reason。残余：enforce 未启用/shadow-only；平台 required `ci_contract` 候选代码 + F01/F04/F06/F10；32 fixture-missing；ci_boundary 107 不在 53 runner；TEST_BASELINE 未复跑；CI artifact 字节未回读；历史含 `/home/<user>/<workspace>/...` 与 `/tmp/r15b11b/acme_tp`（不 rewrite）；单一机读 release-facts 生成器未引入（P2）。

### 1. 机械门禁自检 · qing-plugins

6 条门禁自检；末段打印 `SUMMARY`。

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && bash quickstart/check.sh
```

期望输出（含）：`SUMMARY pass=6 fail=0 total=6`，RC=0。

### 2. 整仓 CI 汇总 · qing-plugins

一条命令吐出**当前全部**检查的结果（条数以命令现读为准），stdout 只有一段 JSON（结构化、可直接给机器读）。

```bash
git clone https://github.com/ohtokaah-sys/qing-plugins && cd qing-plugins && python3 tools/ci_entry.py --json
```

期望末段：`"summary": {"fail": 0, "skip": 0}, "rc": 0, "partial": false}`，RC=0。

### 3. 跑一个真实例子 · hermes-capability-forest

`examples/cm01` 是「门禁判据」的可跑夹具：10 条 accept/reject 对 + 1 条失败关闭探针（拿不存在的规则表路径去判一条只读命令，必须 block，不许 fail-open）。

```bash
git clone --depth 1 https://github.com/ohtokaah-sys/hermes-capability-forest && cd hermes-capability-forest && bash examples/cm01/run.sh
```

期望末行：`SUMMARY cm01 pass=11 fail=0 of 11`，RC=0。

## 你想看什么

| 你想看什么 | 一句话回答 | 去哪看 |
|---|---|---|
| 这到底是什么 | 装在网关 hook 层的机械门禁 + 上下文工程实践，跑在真实个人系统上 | 本页开头（是什么 / 来历） |
| 能不能接进我的栈 | 绑定 Hermes hook 协议；换框架要重写接入层，成本与解耦路线写在 qing-plugins README | 那条「绑定与迁移」 |
| 要接手/排障 | 一条命令、出 bug 先 clone `qing-plugins`、依赖关系见一行图 | 本页命令块 / 依赖图 |
| 这套方法值不值得借鉴 | 值得借的是判据/证据/失败关闭的做法，不是这些具体规则 | `hermes-qing` 的方法论页 |

## 仓库依赖

```
qing-plugins（门禁实现·主仓）
  ├─ hermes-progressive-disclosure（上下文层，独立）
  ├─ hermes-capability-forest（证据层，引用 qing 的判据）
  ├─ hermes-qing（方法论 + 跨仓快照，依赖 qing 的 main）
  ├─ hermes-memory-architecture / knowledge-base / ppt-master-kit（相互独立）
  └─ ohtokaah-sys（本页：能力快照）
```

## 不能干什么

> **公开边界**（先说清不给你什么）：不含源码与实现细节；不含凭据 / 客户信息 / 内部系统名；不含可复现实验环境；**不可复现**：绝对数字（口径见「做到什么程度」一节）、具体交付物与客户场景。

**已知限制**（先写在这，不在附录角落）：多账号隔离属应用层；消息通道需对方先联系过；部分安卓机型无系统级推送；长任务保活不证明有进展。

**谁不该用**：要装完即用的聊天助手——本仓只有能力快照，没有可运行的产品；要做多租户或团队级 Agent 平台——这里的门禁与记忆是单机单人形态，没有租户隔离；要合规审计报告或等保/密评材料——本仓不给合规结论，也不含审计证据链；指望数字对上自己环境——那组数来自一台具体机器，换环境不可复现。

## 谁该用

想要一个长期运行、能记住跨月上下文和规矩的个人助理的人；已经在用 Agent 但被「规则越写越长、越长越不守」困住、想借鉴压缩与门禁做法的人；需要向别人解释「这套东西能干什么、边界在哪」、要一张现成对照表的人。

> 下面是往下看的材料：做到什么程度（数字与算式）、自有公开仓、脱敏口径。复核细节——命令怎么复跑、仓状态怎么判、证据怎么读——在 [docs/AUDIT.md](docs/AUDIT.md)。

## 做到什么程度

下面两份文档只回答三件事——**能做什么、做到什么程度、边界在哪**；不写实现，不写过程。

| 版本 | 文档 | 规模 |
|---|---|---|
| 中文（完整） | [小青能力快照_20261028.md](小青能力快照_20261028.md) | 13 个能力类别（章节 5–17） · 272 条明细（含 8 条非能力记录）· 14 类已知限制 |
| English (full) | [CAPABILITY-SNAPSHOT-EN-FULL.md](CAPABILITY-SNAPSHOT-EN-FULL.md) | 13 capability areas · about 272 entries · boundaries stated per row |

> 文件名沿用首版日期 `2026-10-28`（保持外部链接稳定）；两份文档的**内容都是 2026-12-20 第 4 版**。

**月用量（2026-10-28 口径，脱敏后不可复现）**：单月 **86.5 亿 token 输入**，其中缓存命中 **97.54%**。

**这里有两笔完全不同、不可相加的账**（口径变更记录见 `docs/CHANGELOG.md`）：

1. **缓存带来的费用节省**（token 一个没少发，只是命中部分按缓存价计）：
   `8650 × 97.54% ≈ 8437`（百万 token）→ `8437 × $0.147 = $1,240`（谷时）/ `8437 × $0.294 = $2,481`（峰时）。
2. **上下文压缩省下的 token 量**（口径不同，是「量」不是「价差」）：约 **4,600 万 token/月**，占月总输入 **0.53%**；
   若这些 token 原本按未命中价计 → `46 × $0.15–$0.30 = $6.9–$13.8/月`；若原本会命中缓存 → `46 × $0.003–$0.006 = $0.14–$0.28/月`。
   **具体是哪种取决于场景，公开版不给结论。**

单价（DeepSeek Flash 官方价目表 <https://api-docs.deepseek.com/quick_start/pricing>，2026-12-16 查价）：未命中输入 $0.15/1M（谷）–$0.30/1M（峰），
命中输入 $0.003（谷）–$0.006（峰），峰时 = 谷时 × 2。**单价可替换，算式不变**：把上面两式的单价换掉即可复算。

口径提醒：这两组数是全仓唯一的绝对数字，来自一台具体生产机的账目；公开版不含原始账目，**无法在此环境重现**。
**别把第 1 项读成"省了 8437 百万 token"**——那些 token 照常发送，省的是单价。

## 自有公开仓

下列 9 个仓是本账号当前**全部自有公开仓**；另有 1 个上游 fork（[hermes-agent-1](https://github.com/ohtokaah-sys/hermes-agent-1)，用于向上游提交 PR），不计入自有仓。状态口径（现役 / 归档 / 早期）与复跑命令见 [docs/AUDIT.md](docs/AUDIT.md)。

| 仓库 | 内容 | 先看哪个 | 状态 |
|---|---|---|---|
| [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure) | 上下文工程案例：239KB → 34KB 的做法、数字与代码片段 | ← 建议从这里进 | 现役 |
| [qing-plugins](https://github.com/ohtokaah-sys/qing-plugins) | 网关层机械门禁插件集（9 个包：3 个拦截、2 个已退役、4 个建议/提醒/观测；含测试与 CI） | 想看代码 | 现役 |
| [hermes-qing](https://github.com/ohtokaah-sys/hermes-qing) | 为什么这么设计：三条命题 + 32 处定制点 | 想看判断 | 现役 |
| [hermes-capability-forest](https://github.com/ohtokaah-sys/hermes-capability-forest) | 能力地图证据层：每条含判据/失败模式/可移植性/证据（条数以该仓 `capabilities/CM-*.md` 现读为准） | 想看边界 | 现役 |
| [ppt-master-kit](https://github.com/ohtokaah-sys/ppt-master-kit) | PPT 设计 DNA 工具链：抽取 / 映射 / 对比 / 重做 | 想看工具链 | 现役 |
| [knowledge-base](https://github.com/ohtokaah-sys/knowledge-base) | 方法论文章（发布隐私审计、门禁设计等） | 想看方法 | 现役 |
| [ohtokaah-sys](https://github.com/ohtokaah-sys/ohtokaah-sys) | 本仓：两份能力快照 | 想看全景 | 现役 |
| [dsh-plugins](https://github.com/ohtokaah-sys/dsh-plugins) | 会话编排与记忆分层插件 | 早期实现 | 早期实现 |
| [hermes-memory-architecture](https://github.com/ohtokaah-sys/hermes-memory-architecture) | 记忆架构说明：渐进披露摘要注入 + 约束守门 | 想看记忆 | 归档 |

这张表怎么来的、状态口径怎么定、`gh` 复跑命令，都在 [docs/AUDIT.md](docs/AUDIT.md)。

## 脱敏口径

> **脱敏说明**：本仓是个人 AI 工作系统的公开版能力快照——只写「做了什么、做到什么程度」，不写实现细节、不含凭据、不含他人信息、不含客户与内部系统名。
> Public edition notice: this repository is a desensitized capability snapshot, not the system itself. No credentials, no third-party personal data, no customer scenarios.

**账号显示名**：本账号的 GitHub 显示名为 `yang`，属于**账号标识**，不在本仓脱敏范围内（脱敏针对的是能力条目里的家庭/客户/内网/主机/人名等可识别细节）。当前及后续提交使用 GitHub 的 noreply 邮箱（具体地址不在此写出，避免被扫描器当成凭据面）；历史中少量早期或合并提交可能含个人邮箱（未重写历史）。

Display-name scope: the account display name `yang` is an account identifier, not a personal name; it is outside this repository's redaction scope. Current and future commits use GitHub's noreply address (the literal address is intentionally not spelled out here, so a scanner does not read it as a credential surface); a small number of early or merge commits in history may contain a personal email address (history has not been rewritten).