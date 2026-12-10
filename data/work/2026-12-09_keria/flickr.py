"""下載 LoL Esports Flickr 官方照片原圖：python flickr.py <id> ... （存 assets/scenes/keria/photos/<id>.jpg）"""
import re, sys, time, urllib.request
from pathlib import Path
OUT = Path(__file__).resolve().parents[3] / "assets/scenes/keria/photos"
OUT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
def get(u):
    for k in range(10):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as e:
            print("retry", u, e); time.sleep(3 + 3 * k)
    raise SystemExit("fail " + u)
for pid in sys.argv[1:]:
    dst = OUT / f"{pid}.jpg"
    if dst.exists() and dst.stat().st_size > 300000:
        print(pid, "exists"); continue
    html = get(f"https://www.flickr.com/photos/lolesports/{pid}/").decode("utf-8", "replace")
    m = None
    for suf in ("o", "6k", "5k", "4k", "3k", "k", "h", "b"):
        m = re.search(rf"live\.staticflickr\.com/\d+/{pid}_[0-9a-z]+_{suf}\.jpg", html)
        if m: break
    if not m:
        print(pid, "no url"); continue
    dst.write_bytes(get("https://" + m.group(0)))
    print(pid, m.group(0), dst.stat().st_size)
    time.sleep(1.5)
