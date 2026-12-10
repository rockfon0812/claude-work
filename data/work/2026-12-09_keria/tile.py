"""把多張圖拼成對照表：python tile.py out.jpg img1 img2 ... [--cols 3 --w 640]"""
import sys
from PIL import Image, ImageDraw
args = sys.argv[1:]; cols = 3; w = 640
if "--cols" in args: i = args.index("--cols"); cols = int(args[i+1]); del args[i:i+2]
if "--w" in args: i = args.index("--w"); w = int(args[i+1]); del args[i:i+2]
out, files = args[0], args[1:]
h = int(w * 9 / 16) + 24
sheet = Image.new("RGB", (cols * w, ((len(files) + cols - 1) // cols) * h), "gray")
for k, f in enumerate(files):
    im = Image.open(f).convert("RGBA"); bg = Image.new("RGBA", im.size, (80, 80, 80, 255)); bg.alpha_composite(im)
    t = bg.convert("RGB"); t.thumbnail((w, h - 24))
    sheet.paste(t, ((k % cols) * w, (k // cols) * h + 24)); ImageDraw.Draw(sheet).text(((k % cols) * w + 4, (k // cols) * h + 4), f.split("/")[-1][-40:], fill="yellow")
sheet.save(out, quality=88)
