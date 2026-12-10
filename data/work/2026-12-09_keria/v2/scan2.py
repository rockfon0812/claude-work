"""快速掃描：取 360p 直連網址，ffmpeg 逐格 seek 抓圖，出時間戳縮圖表。python scan2.py NAME a b step [vid]"""
import sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import ytdlp, FFMPEG
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent / "scan"; D.mkdir(exist_ok=True)
IDS = {"G17": "REFARlys_6A", "S22": "fZlupZFIEIw", "W24": "jWjrdz-lLdU", "S26": "LgiefI3GNbw", "D20": "6VoIo9SKIpM",
       "Q20": "CTxK2tDyWkU", "T21": "58TxMcsjs8w", "KI": "-dyK1IYdbMo", "Z27": "gfVF1LRvluY"}
name, a, b, step = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
W = int(__import__("os").environ.get("W", "320"))
vid = sys.argv[5] if len(sys.argv) > 5 else IDS[name]
r = ytdlp(["-g", "-f", "bv*[height<=360]/b[height<=360]/b", "--no-playlist", f"https://www.youtube.com/watch?v={vid}"], timeout=120)
url = r.stdout.strip().splitlines()[0]
ts = []; t = a
while t <= b: ts.append(round(t, 2)); t += step
tmp = D / f"_{name}_{int(a)}"; tmp.mkdir(exist_ok=True)
def grab(t):
    out = tmp / f"{t:09.2f}.jpg"
    if not out.exists():
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", str(t), "-i", url, "-frames:v", "1", "-vf", f"scale={W}:-2,format=yuvj420p", str(out)], timeout=90)
    return t, out
with ThreadPoolExecutor(8) as ex:
    res = [x for x in ex.map(grab, ts) if x[1].exists()]
if not res: print("FAIL"); sys.exit(1)
w, h = Image.open(res[0][1]).size; per = 40
for p in range(0, len(res), per):
    sub = res[p:p + per]
    sheet = Image.new("RGB", (w * 5, h * ((len(sub) + 4) // 5))); dr = ImageDraw.Draw(sheet)
    for i, (t, f) in enumerate(sub):
        sheet.paste(Image.open(f), ((i % 5) * w, (i // 5) * h)); dr.text(((i % 5) * w + 4, (i // 5) * h + 2), f"{t:g}", fill="yellow")
    out = D / f"{name}_{int(a)}_{p // per}.jpg"; sheet.save(out); print(out.name, len(sub))
