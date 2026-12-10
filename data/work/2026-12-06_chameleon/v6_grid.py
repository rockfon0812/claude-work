"""v6 找人題探勘：把多張 1080p 原格（或同一區域裁切）拼成對照表。
用法：
  python v6_grid.py out.jpg cols tile_w a.png b.png ...                 （整格縮圖）
  python v6_grid.py out.jpg cols tile_w --crop x1,y1,x2,y2 a.png ...    （每張裁同一區域；加 --grid 畫 50px 座標格）
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
args = sys.argv[4:]
crop, grid = None, False
files = []
i = 0
while i < len(args):
    if args[i] == "--crop":
        crop = tuple(int(v) for v in args[i + 1].split(","))
        i += 2
    elif args[i] == "--grid":
        grid = True
        i += 1
    else:
        files.append(args[i])
        i += 1
font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 22)
tiles = []
for f in files:
    im = Image.open(f).convert("RGB")
    ox, oy = 0, 0
    if crop:
        im = im.crop(crop)
        ox, oy = crop[0], crop[1]
    sc = tw / im.width
    im = im.resize((tw, int(im.height * sc)), Image.Resampling.LANCZOS)
    dr = ImageDraw.Draw(im)
    if grid:
        step = 50
        x = (ox // step + 1) * step
        while x < ox + im.width / sc:
            px = (x - ox) * sc
            major = x % 100 == 0
            dr.line([(px, 0), (px, im.height)], fill=(255, 255, 0) if major else (0, 255, 255), width=1)
            if major:
                dr.text((px + 2, 2), str(x), font=font, fill=(255, 255, 0))
            x += step
        y = (oy // step + 1) * step
        while y < oy + im.height / sc:
            py = (y - oy) * sc
            major = y % 100 == 0
            dr.line([(0, py), (im.width, py)], fill=(255, 255, 0) if major else (0, 255, 255), width=1)
            if major:
                dr.text((2, py + 2), str(y), font=font, fill=(255, 255, 0))
            y += step
    dr.rectangle([0, im.height - 30, 260, im.height], fill=(0, 0, 0))
    dr.text((6, im.height - 28), Path(f).stem, font=font, fill=(255, 224, 0))
    tiles.append(im)
th = max(t.height for t in tiles)
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new("RGB", (tw * cols, th * rows), (0, 0, 0))
for k, t in enumerate(tiles):
    sheet.paste(t, ((k % cols) * tw, (k // cols) * th))
sheet.save(out, quality=90)
print(out, sheet.size)
