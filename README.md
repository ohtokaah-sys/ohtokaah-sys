# 能力快照 · Capability snapshot

> **脱敏说明**：本文件为脱敏公开版。部分能力与效果无法在此复现或验证；脱敏处理可能造成信息损失，以实际交付为准。
> **Public edition notice** — This is a desensitized public edition. Some capabilities and results cannot be reproduced or verified here; desensitization may cause information loss.

**是什么**：一套常驻单机的个人 AI 工作系统——Agent 内核、机械门禁、分层记忆；对外只交能力快照与边界。
**解决什么问题**：把「读材料 → 出成品 → 跨月记事 → 按时自己干活」这条链交给一个长期运行的 Agent，并且每条能力都能被追问「做到什么程度、哪里做不到」。
**凭什么可信**：每条能力对应一次真实交付或一次带日期的实测口径；做不到的地方直接写成限制；判据、门禁与证据锚点可在相邻仓库核验。

> **公开边界**
> 公开：能力清单、做到的程度、已知限制、数字的来源与日期。
> 不公开：实现细节与提示词全文、客户与家庭的可识别信息、内网地址、凭据与账号。
> 可复现：能力分类与限制描述可直接当对照表用；数字给出日期与来源类别。
> 不可复现：86.5 亿 token / 97.54% 缓存命中等绝对数字（依赖单台生产机账目）、具体交付物与客户场景。

一套常驻的 AI 工作系统：读材料、出成品、跨月记事、按时自己干活。下面两份文档只回答三件事——**能做什么、做到什么程度、边界在哪**；不写实现，不写过程。

| 版本 | 文档 | 规模 |
|---|---|---|
| 中文（完整） | [小青能力快照_20261028.md](小青能力快照_20261028.md) | 17 个能力类别 · 约 270 条明细 · 14 类已知限制 |
| English (full) | [CAPABILITY-SNAPSHOT-EN-FULL.md](CAPABILITY-SNAPSHOT-EN-FULL.md) | 17 areas · about 270 entries · boundaries stated per row |

**数字（2026-10-28 口径，脱敏后不可复现）**：单月 **86.5 亿 token**；缓存命中 **97.54%**；单人月省约 **4,600 万 token**。这组数来自一台具体生产机的账目，公开版不含原始账目，无法在此环境重现。

> **已知限制**（先写在这，不在附录角落）：多账号隔离属应用层；消息通道需对方先联系过；部分安卓机型无系统级推送；长任务保活不证明有进展。

> **覆盖口径**：每一条能力都能对应到它做过的事；做不到的部分直接写成限制。

## 谁该用 / 谁不该用

**谁该用**：想要一个长期运行、能记住跨月上下文和规矩的个人助理的人；已经在用 Agent 但被「规则越写越长、越长越不守」困住、想借鉴压缩与门禁做法的人；需要向别人解释「这套东西能干什么、边界在哪」、要一张现成对照表的人。

**谁不该用**：要装完即用的聊天助手——本仓只有能力快照，没有可运行的产品；要做多租户或团队级 Agent 平台——这里的门禁与记忆是单机单人形态，没有租户隔离；要合规审计报告或等保/密评材料——本仓不给合规结论，也不含审计证据链；指望数字对上自己环境——86.5 亿 token、97.54% 缓存命中来自一台具体机器，换环境不可复现。

## 仓库

| 仓库 | 内容 | 先看哪个 |
|---|---|---|
| [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure) | 上下文工程案例：239KB → 34KB 的做法、数字与代码片段 | ← 建议从这里进 |
| [qing-plugins](https://github.com/ohtokaah-sys/qing-plugins) | 网关层机械门禁插件集（9 个包：3 个拦截、2 个已退役、4 个建议/提醒/观测；含测试与 CI） | 想看代码 |
| [hermes-qing](https://github.com/ohtokaah-sys/hermes-qing) | 为什么这么设计：三条命题 + 32 处定制点 | 想看判断 |
| [hermes-capability-forest](https://github.com/ohtokaah-sys/hermes-capability-forest) | 能力地图证据层：46 条能力，每条含判据/失败模式/可移植性/证据 | 想看边界 |
| [knowledge-base](https://github.com/ohtokaah-sys/knowledge-base) | 方法论文章（发布隐私审计、门禁设计等） | 想看方法 |
| [dsh-plugins](https://github.com/ohtokaah-sys/dsh-plugins) | 会话编排与记忆分层插件 | 早期实现 |

早期 9 个单插件仓库已合并至 `qing-plugins`（`packages/` 下）；原仓已设为**私有**（其中 `hermes-plugin-system-prompt-stability` 已删除），匿名访问一律 404，不再对外可访问。
