"""g01 v2：每段依當下鏡頭各自設定裁切，做成直式上下分割素材（上＝畫布＋題目、下＝Oner 視訊框），給 make_short 用。

用 tools/stream_stack.py 的 build()，只在本腳本裡把版面常數改成 g01 v2 用的位置（不改工具檔）：
  meme 大標條 8–164（plan title_y 0.02）→ 遊戲區 GAME_Y=170、高 726（170–896）
  → 跳字／字幕帶 896–1100（callout y 0.492、sub_margin 830）→ 視訊框 1106–1668（寬 720）→ 出處 credit_y 0.875。
Oner 全螢幕臉的兩段（619、657）不拆兩格：整張放大成一格（170–1668），原片燒錄字幕那條霧化，背景是整張畫面霧化（含 T1 浮水印）。
素材來源：srcA.mp4（原片 436–445s）、srcB.mp4（原片 590–733s），由 make_short.download 從 YouTube 分段下載。
不鏡像、不變速、不變調。
用法：.venv\\Scripts\\python.exe data\\work\\gartic_v2\\build_stacks.py
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import stream_stack as ss  # noqa: E402
from common import FFMPEG  # noqa: E402

ss.GAME_Y, ss.CAM_W, ss.GAP = 170, 720, 210
WORK = ROOT / "data/work/gartic_v2"
OUT = WORK / "stack"
SRC = {"A": (WORK / "srcA.mp4", 436.0), "B": (WORK / "srcB.mp4", 590.0)}

# 版面類型（原片 1920x1080 座標 x,y,w,h）
ZOOM = dict(game=(640, 20, 1250, 840), cam=(0, 600, 615, 480))     # T1 放大相簿：畫布＋題目泡泡、左下大視訊框
DESK = dict(game=(940, 250, 950, 639), cam=(0, 756, 414, 324))     # 整個桌面：Gartic 視窗在中間、左下小視訊框（避開下方燒錄字幕）
INTRO = dict(game=(630, 200, 980, 659), cam=(0, 770, 380, 297))    # 438s 白畫布桌面（左邊廣告、右下 SAMSUNG 不收）
CANVAS = dict(game=(640, 40, 1270, 853), cam=(0, 600, 615, 480))   # 441s 放大白畫布＋左側聊天
FACE = "face"

# 名稱, 原片起, 原片訖, 來源, 版面, 臉的裁切 x（只給 FACE）
CLIPS = [
    ("c01", 645.0, 649.0, "B", ZOOM),
    ("c02", 593.5, 598.8, "B", ZOOM),
    ("c03", 611.8, 616.0, "B", ZOOM),   # v3：611.6–611.75 還是上一個鏡頭（瀏覽器縮圖）
    ("c04", 619.15, 620.8, "B", FACE, (600, 300, 752, 780, 885)),   # v3：燒錄韓文從 885 起整條霧化，我們的字幕落在霧化帶裡、不壓鼻嘴
    ("c05", 621.0, 624.8, "B", DESK),
    ("c06", 626.8, 628.8, "B", DESK),
    ("c07", 638.0, 640.8, "B", ZOOM),
    ("c08", 650.0, 652.8, "B", DESK),
    ("c09", 653.8, 656.8, "B", ZOOM),
    ("c10", 657.42, 658.3, "B", FACE, (50, 70, 1048, 1010, 885)),   # v3：放大到滿寬，保留左上 T1 STREAM HIGHLIGHTS
    ("c11", 668.2, 673.2, "B", ZOOM),
    ("c12", 678.0, 681.5, "B", ZOOM),
    ("c13", 723.8, 728.8, "B", ZOOM),
    ("c14", 729.6, 731.8, "B", DESK),
    ("c15", 437.8, 440.6, "A", INTRO),
    ("c16", 440.9, 443.2, "A", CANVAS),
]


def face(src: Path, a: float, b: float, out: Path, spec: tuple) -> None:
    """全螢幕臉：取原片 (x0,y0,cw,ch) 放大到寬 1080，從 y=170 往下放；sub_y＝原片燒錄字幕起點（落在取景內就霧化那條）。
    619s：(700,0,771,1070) 放大 1.4 倍到 170–1668，下巴約在 1010，字幕帶在下巴下面。
    657s：他彎腰、臉佔滿上下，放大會被字幕壓臉 → (0,40,1080,840) 原尺寸放 170–1010（含左上 T1 STREAM HIGHLIGHTS），下方是整張霧化背景。"""
    x0, y0, cw, ch, sub_y = spec
    oh = int(round(1080 * ch / cw / 2)) * 2
    k = oh / ch
    blur = ""
    if sub_y is not None and sub_y < y0 + ch:
        by = int((sub_y - y0) * k)
        blur = f",split=2[f1][f2];[f2]crop=1080:{oh - by}:0:{by},boxblur=26:3[f3];[f1][f3]overlay=0:{by}"
    fc = (f"[0:v]fps=30,split=2[a][b];"
          f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.18[bg];"
          f"[b]crop={cw}:{ch}:{x0}:{y0},scale=1080:{oh}:flags=lanczos{blur}[fg];"
          f"[bg][fg]overlay=0:170,format=yuv420p[v]")
    subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(src),
                    "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)], check=True)


index = {}
OUT.mkdir(parents=True, exist_ok=True)
for c in CLIPS:
    name, a, b, s, lay = c[:5]
    src, base = SRC[s]
    out = OUT / f"{name}.mp4"
    if lay == FACE:
        face(src, a - base, b - base, out, c[5])
        crop = f"face {c[5]}"
    else:
        ss.build(str(src), a - base, b - base, out, lay["game"], lay["cam"])
        crop = f"game={lay['game']} cam={lay['cam']}"
    index[name] = {"orig_start": a, "orig_end": b, "file": str(out.relative_to(ROOT)).replace("\\", "/"), "crop": crop}
    print(name, a, b, crop)
(WORK / "stack_index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
