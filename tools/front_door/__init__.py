"""tools.front_door — README 前门数字闸。

实现由 tools/front_door_check.py（786 行单文件）拆成四块：blocks / numbers / parity / cli。
行为一字不变：判据、阈值、输出文案、退出码都照旧；`python3 -m tools.front_door_check`
与 `python3 -m tools.front_door` 等价。公开名字照旧可从包根取到。
"""

from __future__ import annotations

from .blocks import *      # noqa: F401,F403  Block / parse_blocks / DANGER_PATTERNS …
from .numbers import *     # noqa: F401,F403  expect_numbers / measured_numbers / check_block …
from .parity import *      # noqa: F401,F403  check_i18n_parity / SNAPSHOT_ZH / PARITY_LABEL …
from .cli import *         # noqa: F401,F403  DEFAULT_TARGETS / STATUS_LABEL / main

run = main  # 入口别名（拆包前模块里只有 main；run 是同物别名，不引入新行为）
