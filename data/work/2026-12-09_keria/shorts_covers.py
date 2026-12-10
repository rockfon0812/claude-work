"""Keria 4 支 Shorts 的設計封面（使用者 12-10「short 的封面改善」）。用 tools/cover.py 的固定設計規格。
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\shorts_covers.py
"""
import shutil, subprocess, sys
from pathlib import Path
import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from cover import _compose  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
LONG = ROOT / "output/2026-12-09/gaming/01_他答應過_熊博士研究筆記_No_01/long.mp4"
CLIPS = ROOT / "data/work/2026-12-09_keria/clips"
PH = ROOT / "assets/scenes/keria/photos"
OUT = ROOT / "output/2026-12-10/gaming"
WK = ROOT / "data/work/2026-12-09_keria/covers"
WK.mkdir(parents=True, exist_ok=True)
GOLD = (242, 177, 52)
TAG = {"tag": "熊博士研究筆記", "tag_color": "d7263d"}


def frame(src, t, name):
    p = WK / name
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", str(t), "-i", str(src), "-frames:v", "1", str(p)], check=True)
    return Image.open(p).convert("RGB")


def duo():
    """左 Keria、右 Peyz，各取直式半邊拼成 9:16。"""
    W, H = 1080, 1920
    out = Image.new("RGB", (W, H))
    for i, (f, fx, yt, hf) in enumerate([("55637385165.jpg", 0.52, 0.29, 0.64), ("55640090857.jpg", 0.42, 0.06, 0.72)]):
        im = Image.open(PH / f).convert("RGB")
        ch = im.height * hf          # 只取一部分高度，讓臉落在上半，避開下方大字
        cw = ch * (W / 2) / H
        x0 = min(max(0, fx * im.width - cw / 2), im.width - cw)
        y0 = im.height * yt
        out.paste(im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W // 2, H), Image.LANCZOS), (i * W // 2, 0))
    return out


COVERS = [
    ("01_他答應過_Deft的世界冠軍", lambda: frame(LONG, 261.0, "c1.png"),
     {"focus": 0.56, "focus_y": 0.5, "zoom": 1.08, "cover_subs": 0.14, "lift": 0.12}, "他答應過|卻站在對面"),
    ("02_一個開一個收_Keria與Peyz", duo, {}, "一個開|一個收"),
    ("03_四歲在網咖_Keria從哪裡來", lambda: frame(CLIPS / "R07_0v.mp4", 1.5, "c3.png"),
     {"focus": 0.50, "focus_y": 0.55, "zoom": 1.06, "lift": 0.22}, "4歲在網咖|他從哪裡來"),
    ("04_可以走卻留下_Keria續約到2029", lambda: Image.open(PH / "55637385165.jpg").convert("RGB"),
     {"focus": 0.5, "focus_y": 0.42, "lift": 0.22}, "可以走|他卻留下"),
]

if __name__ == "__main__":
    for name, src, cv, text in COVERS:
        img = src()
        out = _compose(img, {**TAG, **cv}, text, GOLD)
        od = OUT / name
        out.save(od / "cover.jpg", quality=95)
        shutil.copyfile(od / "cover.jpg", od / "preview.jpg")
        print(name, "ok")
