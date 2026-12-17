# 口径变更记录

README 里只放当前口径与算式；被改掉的旧说法、为什么改、怎么回溯，记在这里。

## 2026-12-17 · 前门扩到中英双语五份面（同一条命令本轮只跑一次）

`tools/front_door_check.py` 的默认目标从 2 份扩到 5 份：`README.md`、`README.en.md`、
`qing-plugins/README.md`、`qing-plugins/README.en.md`、`KNOWN_LIMITS.en.md`。
此前只有中文那份进闸，今天新增的两份英文面（`README.en.md`、qing 的 `README.en.md`）
里的命令块与数字完全不进闸——英文读者照着抄的那条路没人替他们走过。

中英两份 README 的命令块是同一批 `git clone …`，逐份真跑等于同一条命令跑两遍
（双倍时间、双倍抖动面）。改为按「命令文本规范化后的 sha256」在**本轮内**复用实测值：
第一次真跑，第二份文件只拿同一份实测结果比**自己那份文件**的期望数字，输出标
`reuse=1 reuse_from=<file>:<line>`，`SUMMARY front_door` 尾上 `reused=N`。
判定口径没松：英文那份期望数字写错照样 `FAIL drift` + RC=1（阳性实测过）；
没有 bash 块的文件（`KNOWN_LIMITS.en.md`）自然 0 条记录，不红。

回溯方式：`git log --grep 前门扩到中英双语`。

## 2026-12-17 · 英文快照编号对齐中文 v3（不重翻）

`CAPABILITY-SNAPSHOT-EN-FULL.md` 头部版本号从 `v2` 改为 `v3`，标注 `numbering follows the Chinese v3`；附录 C 版本历史补一行：**English v2 == Chinese v3**（同一版本，早期编号没跟上中文的「第 3 版」）。正文一个字没重翻。

同时 `tools/front_door_check.py` 新增 `i18n_parity` 三项对等闸：①版本号（第 N 版 = vN）②`^## ` 章节数 ③附录 C 覆盖表数字集合 + 能力类别数 + 附录 A 限制条数。不做 banned-word 检测（假红率不可控）。影子期口径：不加 `--strict` 只报不判红，CI 行为不变。

回溯方式：`git log --grep 英文快照编号对齐`。

## 2026-12-16 · 两笔账拆开（原文把「量」当成了「价差」）

此前版本把它们混成了一句「据此月省 4,600 万 token」，是错的，已改。

错在哪：

- 「月省 4,600 万 token」是**上下文压缩少发的 token 量**（约 4,600 万/月，占月总输入 0.53%）；
- 真正的**费用节省**来自**缓存命中**：`8650 × 97.54% ≈ 8437` 百万 token → `8437 × $0.147 = $1,240`（谷时）/ `8437 × $0.294 = $2,481`（峰时）；
- 前者的钱取决于这些 token 原本会不会命中缓存，后者是同一批 token 换了计价。两笔账口径不同，不能相加，也不能互相顶替。

现正文只保留两笔账与算式（`README.md`「做到什么程度」一节），本段旧说法移到这里留档。

回溯方式：`git log --grep 拆开两笔账`。
