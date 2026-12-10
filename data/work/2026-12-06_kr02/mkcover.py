import sys
from PIL import Image, ImageFilter, ImageEnhance
src, out = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
im = Image.open(src).convert("RGB")
box = (760, 160, 1830, 940)          # Keria + 四位偶像頭像（原片同一格，不含原片韓文字幕與子畫面）
fg = im.crop(box)
fg = fg.resize((W, int(W * fg.height / fg.width)), Image.LANCZOS)
bg = im.resize((int(H * im.width / im.height), H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
x0 = (bg.width - W) // 2
canvas = ImageEnhance.Brightness(bg.crop((x0, 0, x0 + W, H))).enhance(0.35)
top = 318
# 上下緣淡出接縫
mask = Image.new("L", fg.size, 255)
from PIL import ImageDraw
d = ImageDraw.Draw(mask)
for y in range(40):
    d.line([(0, y), (fg.width, y)], fill=int(255 * y / 40))
canvas.paste(fg, (0, top), mask)
canvas.save(out)
print(fg.size, top, top + fg.height)
