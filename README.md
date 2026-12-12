# 能力快照 · Capability snapshot

> **脱敏说明**：本文件为脱敏公开版。部分能力与效果无法在此复现或验证；脱敏处理可能造成信息损失，以实际交付为准。
> **Public edition notice** — This is a desensitized public edition. Some capabilities and results cannot be reproduced or verified here; desensitization may cause information loss.


一套常驻的 AI 工作系统：读材料、出成品、跨月记事、按时自己干活。下面两份文档只回答三件事——**能做什么、做到什么程度、边界在哪**；不写实现，不写过程。

| 版本 | 文档 | 规模 |
|---|---|---|
| 中文（完整） | [小青能力快照_20261028.md](小青能力快照_20261028.md) | 17 个能力类别 · 约 270 条明细 · 14 类已知限制 |
| English (full) | [CAPABILITY-SNAPSHOT-EN-FULL.md](CAPABILITY-SNAPSHOT-EN-FULL.md) | 17 areas · about 270 entries · boundaries stated per row |

**数字（2026-10-28 口径，脱敏后不可复现）**：单月 **86.5 亿 token**；缓存命中 **97.54%**；单人月省约 **4,600 万 token**。这组数来自一台具体生产机的账目，公开版不含原始账目，无法在此环境重现。

> **已知限制**（先写在这，不在附录角落）：多账号隔离属应用层；消息通道需对方先联系过；部分安卓机型无系统级推送；长任务保活不证明有进展。

> **覆盖口径**：每一条能力都能对应到它做过的事；做不到的部分直接写成限制。

## 仓库

| 仓库 | 内容 | 先看哪个 |
|---|---|---|
| [hermes-progressive-disclosure](https://github.com/ohtokaah-sys/hermes-progressive-disclosure) | 上下文工程案例：239KB → 34KB 的做法、数字与代码片段 | ← 建议从这里进 |
| [qing-plugins](https://github.com/ohtokaah-sys/qing-plugins) | 网关层机械门禁插件集（9 个包，含测试与 CI） | 想看代码 |
| [hermes-qing](https://github.com/ohtokaah-sys/hermes-qing) | 为什么这么设计：三条命题 + 32 处定制点 | 想看判断 |
| [hermes-capability-forest](https://github.com/ohtokaah-sys/hermes-capability-forest) | 能力地图证据层：46 条能力，每条含判据/失败模式/可移植性/证据 | 想看边界 |
| [knowledge-base](https://github.com/ohtokaah-sys/knowledge-base) | 方法论文章（发布隐私审计、门禁设计等） | 想看方法 |
| [dsh-plugins](https://github.com/ohtokaah-sys/dsh-plugins) | 会话编排与记忆分层插件 | 早期实现 |

早期 9 个单插件仓库已迁移至 `qing-plugins`，旧仓仅作归档。
