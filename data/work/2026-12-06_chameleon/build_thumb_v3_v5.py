"""v5：thumbnail_v3 換字換圖。
舊版「騙人的吧」配 Keria 大笑臉，會被看成 Keria 說的（其實是鏡頭外找人的人說的）→ 改成頻道口吻的「這也藏人」，
左圖換成 906.3s 乳牛立牌（金教練）清楚可見的畫面。版面沿用 build_thumbnails.py 的 make_split_thumb。
"""
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402

SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
THUMBS = ROOT / "data" / "work" / "2026-12-06_chameleon" / "thumbs"
OUTDIR = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋"
W, H = 1280, 720
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
if not FONT.exists():
    FONT = Path("C:/Windows/Fonts/msjhbd.ttc")


def font(size, weight="Black"):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def grab(t):
    p = THUMBS / f"_raw_{t}.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1", str(p)], check=True)
    im = Image.open(p).convert("RGB")
    p.unlink(missing_ok=True)
    return im


def pop(im):
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.18)
    return ImageEnhance.Sharpness(im).enhance(1.25)


def cover_fit(im, tw, th):
    sw, sh = im.size
    s = max(tw / sw, th / sh)
    nw, nh = int(round(sw * s)), int(round(sh * s))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - tw) // 2, (nh - th) // 2
    return im2.crop((x0, y0, x0 + tw, y0 + th))


def make(left, right, text, accent, out, badge="T1 實況"):
    c = Image.new("RGB", (W, H))
    lw = int(W * 0.54)
    c.paste(pop(cover_fit(left, lw, H)), (0, 0))
    c.paste(pop(cover_fit(right, W - lw, H)), (lw, 0))
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for y in range(int(H * 0.60), H):
        gd.line([(0, y), (W, y)], fill=(0, 0, 0, int(215 * (max(0.0, (y - H * 0.60) / (H * 0.40))) ** 1.35)))
    gd.rectangle([lw - 4, 0, lw + 4, H], fill=(255, 255, 255, 245))
    c = Image.alpha_composite(c.convert("RGBA"), g).convert("RGB")
    d = ImageDraw.Draw(c)
    bf = font(38, "Bold")
    bb = d.textbbox((0, 0), badge, font=bf)
    d.rounded_rectangle([28, 24, 28 + bb[2] - bb[0] + 34, 24 + bb[3] - bb[1] + 22], radius=12, fill=(225, 29, 72))
    d.text((45, 30), badge, font=bf, fill=(255, 255, 255))
    tf = font(148, "Black")
    tb = d.textbbox((0, 0), text, font=tf)
    tx, ty = 38, H - (tb[3] - tb[1]) - 48
    d.text((tx + 8, ty + 8), text, font=tf, fill=(0, 0, 0), stroke_width=14, stroke_fill=(0, 0, 0))
    d.text((tx, ty), text, font=tf, fill=accent, stroke_width=12, stroke_fill=(0, 0, 0))
    c.save(out, quality=94)
    print("SAVED", out)


old = OUTDIR / "thumbnail_v3.jpg"
keep = THUMBS / "thumbnail_v3_v4版_騙人的吧_停用.jpg"
if old.exists() and not keep.exists():
    shutil.copy2(old, keep)
cow = grab(906.3).crop((400, 360, 1300, 1060))      # 乳牛立牌整隻入鏡（避開左側 T1 頭像字幕）
keria = grab(906.0).crop((1520, 778, 1920, 1080))   # Keria 大笑（他在觀戰，不是說話的人）
make(cow, keria, "這也藏人", (74, 222, 128), old)
