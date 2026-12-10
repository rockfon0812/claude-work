"""把 Flickr 相簿頁裡的縮圖抓下來拼成一張對照表（標上照片 id）。python albthumbs.py <album.html> <out.jpg>"""
import re, sys, time, urllib.request, io
from PIL import Image, ImageDraw
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
html = open(sys.argv[1], encoding="utf-8", errors="replace").read()
urls = {}
for m in re.finditer(r"live\.staticflickr\.com/(\d+)/(\d+)_([0-9a-z]+)_[a-z]\.jpg", html):
    urls.setdefault(m.group(2), "https://" + m.group(0))
ims = []
for pid, u in urls.items():
    for k in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read(); break
        except Exception as e:
            time.sleep(2 + k * 2); b = None
    if not b: continue
    im = Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((320, 240))
    c = Image.new("RGB", (320, 260), "black"); c.paste(im, (0, 0))
    ImageDraw.Draw(c).text((4, 242), pid, fill="yellow"); ims.append(c)
cols = 6; rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 320, rows * 260))
for i, c in enumerate(ims): sheet.paste(c, ((i % cols) * 320, (i // cols) * 260))
sheet.save(sys.argv[2], quality=85); print(len(ims), "thumbs")
