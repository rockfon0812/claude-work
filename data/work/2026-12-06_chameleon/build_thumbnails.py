"""產出長片 3 張 1280x720 高點擊率縮圖變體（v2 精修：零殘字、完整主體、清晰人臉、大字 ≤4 字）。"""
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
OUT = ROOT / "data" / "work" / "2026-12-06_chameleon" / "thumbs"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1280, 720
FONT_PATH = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
if not FONT_PATH.exists():
    FONT_PATH = Path("C:/Windows/Fonts/msjhbd.ttc")


def load_font(size: int, weight: str = "Black"):
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def grab(t: float, name: str) -> Image.Image:
    p = OUT / f"_raw_{name}.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1", str(p)], check=True)
    im = Image.open(p).convert("RGB")
    p.unlink(missing_ok=True)
    return im


def pop_enhance(im: Image.Image) -> Image.Image:
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.18)
    im = ImageEnhance.Sharpness(im).enhance(1.25)
    return im


def make_split_thumb(left_im: Image.Image, right_im: Image.Image, big_text: str, accent_rgb: tuple, out_path: Path, badge: str = "T1 實況"):
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    lw = int(W * 0.54)
    rw = W - lw

    def cover_fit(im: Image.Image, tw: int, th: int) -> Image.Image:
        sw, sh = im.size
        scale = max(tw / sw, th / sh)
        nw, nh = int(round(sw * scale)), int(round(sh * scale))
        im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = (nw - tw) // 2
        y0 = (nh - th) // 2
        return im2.crop((x0, y0, x0 + tw, y0 + th))

    canvas.paste(pop_enhance(cover_fit(left_im, lw, H)), (0, 0))
    canvas.paste(pop_enhance(cover_fit(right_im, rw, H)), (lw, 0))

    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(int(H * 0.60), H):
        alpha = int(215 * (max(0.0, (y - H * 0.60) / (H * 0.40))) ** 1.35)
        gd.line([(0, y), (W, y)], fill=(0, 0, 0, alpha))
    gd.rectangle([lw - 4, 0, lw + 4, H], fill=(255, 255, 255, 245))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), grad).convert("RGB")

    draw = ImageDraw.Draw(canvas)
    bf = load_font(38, "Bold")
    bb = draw.textbbox((0, 0), badge, font=bf)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    draw.rounded_rectangle([28, 24, 28 + bw + 34, 24 + bh + 22], radius=12, fill=(225, 29, 72))
    draw.text((45, 30), badge, font=bf, fill=(255, 255, 255))

    tf = load_font(148, "Black")
    tb = draw.textbbox((0, 0), big_text, font=tf)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx, ty = 38, H - th - 48
    draw.text((tx + 8, ty + 8), big_text, font=tf, fill=(0, 0, 0), stroke_width=14, stroke_fill=(0, 0, 0))
    draw.text((tx, ty), big_text, font=tf, fill=accent_rgb, stroke_width=12, stroke_fill=(0, 0, 0))

    canvas.save(out_path, quality=94)
    print("SAVED THUMB:", out_path)


# V1: BOTH Blue-White Robots clearly centered above text + Faker laughing cleanly ("這也能藏")
f957 = grab(957.6, "957")   # Close-up of BOTH robots side-by-side!
f937 = grab(937.2, "937")   # Faker laughing cleanly
make_split_thumb(
    f957.crop((560, 120, 1520, 960)),    # Both robots centered in upper-middle!
    f937.crop((1250, 520, 1920, 1080)),  # Clean Faker laughing (no red header bar!)
    "這也能藏",
    (255, 224, 0),
    OUT / "thumbnail_v1.jpg",
)

# V2: Faker Izakaya Cat Signboard + Real Faker laughing (1133.5s, cropped cleanly above bottom sub!) ("神級偽裝")
f1114 = grab(1114.5, "1114")
f1133 = grab(1133.5, "1133")
make_split_thumb(
    f1114.crop((470, 55, 1370, 900)),
    f1133.crop((480, 40, 1400, 840)),
    "神級偽裝",
    (255, 255, 255),
    OUT / "thumbnail_v2.jpg",
)

# V3: Farm Cow + Hay Gnome (902.5s, zero burned-in subs!) + Keria laughing (906.0s, no header bar!) ("騙人的吧")
f902 = grab(902.5, "902")
f906 = grab(906.0, "906")
make_split_thumb(
    f902.crop((320, 60, 1420, 920)),
    f906.crop((1520, 778, 1920, 1080)),
    "騙人的吧",
    (74, 222, 128),
    OUT / "thumbnail_v3.jpg",
)
