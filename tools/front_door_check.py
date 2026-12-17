#!/usr/bin/env python3
"""front_door_check.py — 薄壳：实现在 tools/front_door/（拆包，行为一字不变）。

CI 用的是这条：python3 -m tools.front_door_check
也照旧支持用脚本路径直跑：python3 tools/front_door_check.py
"""

from __future__ import annotations

import os
import sys

if __package__ in (None, ""):  # 用脚本路径直跑时 sys.path[0] 是 tools/，补回仓根
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.front_door import *            # noqa: F401,F403  公开常量/函数照旧可用
from tools.front_door.cli import main     # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
