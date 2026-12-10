"""Keria No.01 縮圖 3 張變體：官方照片（Flickr 55637385165）＋大字「他答應過」（使用者 12-09 定案）。
輸出 output/2026-12-09/gaming/<資料夾>/thumbnail.png（A）、thumbnail_B.png、thumbnail_C.png（1280x720）。
用法：python make_thumb.py <輸出資料夾>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import notebook_card as NC  # noqa: E402

PHOTO = ROOT / "assets/scenes/keria/photos/55637385165.jpg"
BEAR = ROOT / "assets/bear/plush/v2/front_full.png"
W, H = NC.W, NC.H


def big_text(im, xy, size=250, color=NC.PAPER, stroke=True, underline=True, ink_mode=False):
    d = ImageDraw.Draw(im)
    f = NC.font("h", size)
    x, y = xy
    txt = "他答應過"
    if stroke:
        d.text((x, y), txt, font=f, fill=color, stroke_width=14, stroke_fill=NC.INK)
    else:
        d.text((x, y), txt, font=f, fill=color)
    if underline:   # 紅筆波浪底線只標「答應」
        x0 = x + f.getlength("他")
        x1 = x + f.getlength("他答應")
        yy = y + size * 1.12
        pts = []
        n = 40
        import math
        for i in range(n + 1):
            t = i / n
            pts.append((x0 + (x1 - x0) * t, yy + 12 * math.sin(t * math.pi * 6)))
        d.line(pts, fill=NC.RED, width=16, joint="curve")


def bear(im, x, y, hgt):
    if not BEAR.exists():
        return
    b = Image.open(BEAR).convert("RGBA")
    s = hgt / b.height
    b = b.resize((int(b.width * s), int(b.height * s)), Image.LANCZOS)
    im.alpha_composite(b, (int(x - b.width / 2), int(y - b.height)))


def stamp(im, x, y, size=190, ang=-12):
    NC.place(im, NC.stamp_img("No.01", size, "round", sub="研究筆記", seed=3), x, y, ang, shadow=False)


def var_a():
    im = NC.desk()
    pol = NC.polaroid_img(PHOTO, 760, 1.15, (0.47, 0.80), "", seed=2)
    NC.place(im, pol, W * 0.27, H * 0.53, -5)
    big_text(im, (W * 0.48, H * 0.20), 222)   # 審片 12-09：250 時「過」被右緣切
    sub = NC.font("w", 74)
    ImageDraw.Draw(im).text((W * 0.52, H * 0.60), "Keria 研究筆記", font=sub, fill=NC.PAPER)
    stamp(im, W * 0.62, H * 0.84)
    bear(im, W * 0.87, H * 1.02, H * 0.42)
    return im


def var_b():
    im = NC.desk()
    ph = NC.photo_crop(PHOTO, int(W * 0.50), H, (0.47, 0.80))
    im.alpha_composite(ph, (int(W * 0.50), 0))
    grad = Image.linear_gradient("L").rotate(90).resize((int(W * 0.25), H))   # 左黑右透明
    g = Image.new("RGBA", grad.size, NC.INK + (0,))
    g.putalpha(grad)
    im.alpha_composite(g, (int(W * 0.50), 0))
    big_text(im, (W * 0.035, H * 0.26), 235)
    ImageDraw.Draw(im).text((W * 0.05, H * 0.66), "熊博士研究筆記 No.01", font=NC.font("w", 70), fill=NC.PAPER)
    return im


def var_c():
    im = NC.desk()
    pg = NC.paper(int(W * 0.94), int(H * 0.9), grid=True, seed=13, margin_line=True)
    NC.place(im, pg, W / 2, H / 2, -0.8)
    pol = NC.polaroid_img(PHOTO, 700, 1.15, (0.47, 0.80), "Keria", seed=4)
    NC.place(im, pol, W * 0.74, H * 0.50, 4)
    big_text(im, (W * 0.07, H * 0.24), 230, color=NC.TEXT, stroke=False)
    ImageDraw.Draw(im).text((W * 0.08, H * 0.62), "熊博士研究筆記 No.01", font=NC.font("w", 70), fill=NC.TEXT)
    stamp(im, W * 0.40, H * 0.80, 170, 10)
    return im


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("thumbnail.png", var_a), ("thumbnail_B.png", var_b), ("thumbnail_C.png", var_c)):
        fn().convert("RGB").resize((1280, 720), Image.LANCZOS).save(out / name, optimize=True)
        print(out / name)
