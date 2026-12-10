"""畫頻道片尾（YouTube 長片「片尾畫面」用的 16:9 底圖，1920x1080 PNG）。

使用者 2026-11-19：「幫我製作一個頻道專屬的片尾宣傳」。
版面照 YouTube 片尾畫面元素預留位置：左右兩個影片格（16:9）、中間訂閱按鈕，上方頻道名與標語，下方行動呼籲。
上架時在 Studio「片尾畫面」把兩個影片元素、一個訂閱元素拖到預留框上即可（元素會蓋住框裡的字）。
Shorts 不加片尾（會打斷循環，Shorts 也不支援片尾畫面）。

用法： python tools/endscreen.py [設定.json]
設定（全部可省略，預設寫在 DEFAULT）：handle、tagline、cta、left_label、right_label、out
做好後在長片 plan 最後加一段：
  {"image": "assets/outro/endscreen_16x9.png", "seconds": 12, "transition": "dip", "chapter": "片尾",
   "say": "<片尾旁白>", "mute": true}
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from common import ROOT, ffmpeg, load_config, read_json

DEFAULT = {
    "handle": "@rockfon-kai",
    "tagline": "追最熱的話題，只講查得到的",
    "cta": "訂閱＋開小鈴鐺，下一支馬上看",
    "left_label": "最新影片",
    "right_label": "為你推薦",
    "out": "assets/outro/endscreen_16x9.png",
}
W, H = 1920, 1080
BG, ACCENT, SUB = "0E1116", "FFE000", "B0B8C4"
# 預留框（YouTube 片尾影片元素是 16:9）：左右各 720x405，中間留給訂閱按鈕
BOX_W, BOX_H, BOX_Y = 720, 405, 330
LEFT_X, RIGHT_X = 100, W - 100 - BOX_W
SUB_C = (W // 2, BOX_Y + BOX_H // 2)   # 訂閱按鈕中心


def build(cfg: dict, font: str) -> Path:
    out = ROOT / cfg["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "font.ttc").write_bytes(Path(font).read_bytes())
        n = 0

        def text(s: str, size: int, color: str, x: str, y: int | str) -> str:
            nonlocal n
            n += 1
            (t / f"t{n}.txt").write_text(s, encoding="utf-8")
            return (f"drawtext=fontfile=font.ttc:textfile=t{n}.txt:expansion=none:fontsize={size}:"
                    f"fontcolor={color}:x={x}:y={y}")

        vf = [
            # 頂部細色條（品牌色）
            f"drawbox=x=0:y=0:w={W}:h=10:color=0x{ACCENT}:t=fill",
            text(cfg["handle"], 96, f"0x{ACCENT}", "(w-text_w)/2", 70),
            text(cfg["tagline"], 46, "white", "(w-text_w)/2", 196),
        ]
        for x, label in ((LEFT_X, cfg["left_label"]), (RIGHT_X, cfg["right_label"])):
            vf.append(f"drawbox=x={x}:y={BOX_Y}:w={BOX_W}:h={BOX_H}:color=0x1C2230:t=fill")
            vf.append(f"drawbox=x={x}:y={BOX_Y}:w={BOX_W}:h={BOX_H}:color=0x{ACCENT}@0.55:t=4")
            vf.append(text(label, 44, f"0x{SUB}", f"{x}+({BOX_W}-text_w)/2", BOX_Y + BOX_H // 2 - 22))
        # 訂閱按鈕位置：方形淡框＋下方小字（YouTube 會疊上圓形頭像按鈕）
        cx, cy, r = SUB_C[0], SUB_C[1], 110
        vf.append(f"drawbox=x={cx - r}:y={cy - r}:w={2 * r}:h={2 * r}:color=0x1C2230:t=fill")
        vf.append(text("訂閱", 44, f"0x{ACCENT}", f"{cx}-text_w/2", cy - 22))
        vf.append(text(cfg["cta"], 52, "white", "(w-text_w)/2", BOX_Y + BOX_H + 90))
        ffmpeg(["-f", "lavfi", "-i", f"color=c=0x{BG}:s={W}x{H}", "-vf", ",".join(vf), "-frames:v", "1", str(out)], cwd=t)
    if not out.exists():
        raise RuntimeError(f"片尾沒畫出來：{out}")
    return out


def main() -> None:
    cfg = {**DEFAULT, **(read_json(Path(sys.argv[1]), {}) if len(sys.argv) > 1 else {})}
    print("[完成]", build(cfg, load_config()["font_bold"]))


if __name__ == "__main__":
    main()
