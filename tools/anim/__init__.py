"""熊博士動畫工具包：角色、背景、資訊圖表元件、對嘴、字幕、運鏡與轉場，全部用程式畫（Pillow + numpy + ffmpeg）。

入口是 tools/anim_bear.py；說明在 tools/anim/README.md。
"""
from __future__ import annotations

import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parent.parent
if str(_TOOLS) not in sys.path:   # 讓 `from common import ...` 在子行程（multiprocessing spawn）裡也找得到
    sys.path.insert(0, str(_TOOLS))
