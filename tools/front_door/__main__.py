"""python3 -m tools.front_door 的入口（等价于 python3 -m tools.front_door_check）。"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
