"""Zeus 紀錄片封面：2024 舉盃背影（背號 ZEUS）＋閃電＋紅黑調色＋「回家了」。
用法：python make_thumb.py  → thumb_zeus.png（1280x720）、thumb_zeus_preview.jpg
"""
from __future__ import annotations
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageChops, ImageFont

HERE = Path(__file__).parent
SRC = HERE / "frames" / "t213.1.jpg"           # 長片 3:33.1，原片 jWjrdz-lLdU 約 23292 秒
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
W, H = 1280, 720
random.seed(7)

# 1) 裁切：Zeus 在右，左邊留給大字；去掉下方字幕與右上來源字
crop = (600, 190, 600 + 960, 190 + 540)
img = Image.open(SRC).convert("RGB").crop(crop).resize((W, H), Image.LANCZOS)
img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=90, threshold=2))

# Zeus 中心（縮放後座標）：原圖 x≈1150、頭 y≈330、背號 y≈645
sx, sy = W / 960, H / 540
zx, zy_head, zy_num = (1150 - 600) * sx, (330 - 190) * sy, (645 - 190) * sy

# 2) 調色：Zeus 保留中性白（微冷），其餘壓成暗紅黑
neutral = ImageEnhance.Color(img).enhance(0.25)
neutral = ImageEnhance.Contrast(neutral).enhance(1.25)
nr, ng, nb = neutral.split()
neutral = Image.merge("RGB", (nr.point(lambda v: int(v * 0.97)), ng, nb.point(lambda v: min(255, int(v * 1.04)))))
lum = ImageEnhance.Color(img).enhance(0.0).split()[0]
bg = Image.merge("RGB", (lum.point(lambda v: int(14 + v * 0.30)), lum.point(lambda v: int(v * 0.10)), lum.point(lambda v: int(4 + v * 0.10))))
bg = ImageEnhance.Contrast(bg).enhance(1.2)

# 3) 聚光：以 Zeus 為中心
mask = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(mask)
md.ellipse([zx - 150, zy_head - 150, zx + 280, H + 300], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(55))
img = Image.composite(neutral, bg, mask)

# 左側黑色漸層，給大字
grad = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(grad)
for x in range(W):
    t = max(0.0, 1 - x / 560)
    gd.line([(x, 0), (x, H)], fill=int(235 * t ** 1.3))
img = Image.composite(Image.new("RGB", (W, H), (8, 4, 6)), img, grad)

# 4) 閃電（中點位移法），白色核心＋藍紫光暈
def bolt(x0, y0, x1, y1, disp, depth=0, out=None):
    out = out if out is not None else []
    if disp < 3:
        out.append(((x0, y0), (x1, y1), depth))
        return out
    mx = (x0 + x1) / 2 + random.uniform(-disp, disp)
    my = (y0 + y1) / 2 + random.uniform(-disp * 0.3, disp * 0.3)
    bolt(x0, y0, mx, my, disp / 2, depth, out)
    bolt(mx, my, x1, y1, disp / 2, depth, out)
    if depth < 2 and random.random() < 0.18:      # 分岔
        ang = math.atan2(y1 - y0, x1 - x0) + random.uniform(-0.9, 0.9)
        ln = math.hypot(x1 - x0, y1 - y0) * random.uniform(0.4, 0.8)
        bolt(mx, my, mx + math.cos(ang) * ln, my + math.sin(ang) * ln, disp / 2, depth + 1, out)
    return out

segs = []
targets = [(zx + 150, zy_head + 175), (zx + 40, zy_head - 55), (zx + 230, zy_num - 70)]
starts = [(zx + 380, -20), (zx + 10, -20), (W + 20, 80)]
for (sx0, sy0), (tx, ty) in zip(starts, targets):
    segs += bolt(sx0, sy0, tx, ty, 120)
segs += bolt(330, -20, 470, 230, 90)   # 遠方一道（字後方）

def draw_bolts(width_main, width_branch, color, blur):
    layer = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(layer)
    for p0, p1, dep in segs:
        d.line([p0, p1], fill=color, width=width_main if dep == 0 else width_branch)
    return layer.filter(ImageFilter.GaussianBlur(blur)) if blur else layer

glow_wide = draw_bolts(26, 12, (90, 60, 255), 22)
glow_mid = draw_bolts(10, 5, (150, 190, 255), 6)
core = draw_bolts(3, 2, (255, 255, 255), 0)
for layer in (glow_wide, glow_mid, glow_mid, core):
    img = ImageChops.screen(img, layer)

# 閃電打到的地方：Zeus 肩背的電光與邊緣光
flash = Image.new("RGB", (W, H), (0, 0, 0))
fd = ImageDraw.Draw(flash)
for tx, ty in targets:
    fd.ellipse([tx - 55, ty - 55, tx + 55, ty + 55], fill=(90, 110, 255))
img = ImageChops.screen(img, flash.filter(ImageFilter.GaussianBlur(45)))

# 5) 暗角
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([-260, -200, W + 260, H + 220], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(160))
img = Image.composite(img, Image.new("RGB", (W, H), (0, 0, 0)), vig)

# 6) 大字「回家了」：白字、紅色厚描邊、黑影
def font(size, weight="Black"):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

d = ImageDraw.Draw(img)
big = font(200)
x0, y0 = 48, 150
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(shadow).text((x0 + 10, y0 + 14), "回家了", font=big, fill=(0, 0, 0, 230))
img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(10))).convert("RGB")
d = ImageDraw.Draw(img)
d.text((x0, y0), "回家了", font=big, fill=(255, 255, 255), stroke_width=12, stroke_fill=(200, 16, 46))

# 小字：ZEUS／2 年後
small = font(54)
d.text((x0 + 8, y0 + 262), "ZEUS", font=small, fill=(255, 214, 0), stroke_width=4, stroke_fill=(0, 0, 0))
mid = font(40, "Bold")
d.text((x0 + 175, y0 + 272), "離開 T1 的兩年", font=mid, fill=(235, 235, 235), stroke_width=3, stroke_fill=(0, 0, 0))

out = HERE / "thumb_zeus.png"
img.save(out, optimize=True)
img.save(HERE / "thumb_zeus_preview.jpg", quality=90)
print(out, img.size, out.stat().st_size // 1024, "KB")
