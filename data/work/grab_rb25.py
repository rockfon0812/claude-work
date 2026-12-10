import sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, "tools")
from common import FFMPEG

out = Path("data/work/rb25_peek")
out.mkdir(parents=True, exist_ok=True)
font = "C\\:/Windows/Fonts/arial.ttf"

def grid(src, ts, name):
    for i, t in enumerate(ts):
        p = out / f"{name}_{i:02d}.jpg"
        vf = f"scale=480:-2,drawtext=fontfile='{font}':text='{t:.1f}s':x=8:y=8:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.7"
        subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "3", str(p)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cols = 4
    rows = (len(ts) + cols - 1) // cols
    subprocess.run([str(FFMPEG), "-y", "-i", str(out / f"{name}_%02d.jpg"), "-vf", f"tile={cols}x{rows}", "-frames:v", "1", "-q:v", "3", str(out / f"{name}_grid.jpg")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def ruler(src, t, name):
    p = out / f"{name}_raw.jpg"
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", src, "-frames:v", "1", "-q:v", "2", str(p)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(p)
    w, h = im.size
    d = ImageDraw.Draw(im)
    for x in range(0, w, 100):
        d.line([(x,0),(x,h)], fill=(0,255,0), width=2)
        d.text((x+4, 10), str(x), fill=(255,255,0))
    for y in range(0, h, 100):
        d.line([(0,y),(w,y)], fill=(0,255,0), width=2)
        d.text((10, y+4), str(y), fill=(255,255,0))
    im.resize((960, 540)).save(out / f"{name}_ruler.jpg", quality=85)

grid("data/cache/redbull_1206/cPy4Am-I8Zg.mp4", [35,38,41,44,47,51,56,60,64,68,69.5,70], "rb02")
grid("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", [1,5,10,20,24,29,33,252,276,285,302,312], "rb03")
grid("data/cache/redbull_1206/Kqh_jk9lK4U.mp4", [19,26,32,49,55,59,134,142,158,162,166,171], "rb04")
grid("data/cache/redbull_1206/eBbgrrEPkzY.mp4", [220,224,228,233,255,258,261,264], "rb05a")
grid("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", [229,233,237,241,243,250,252,254], "rb05b")

ruler("data/cache/redbull_1206/cPy4Am-I8Zg.mp4", 44.0, "rb02_44")
ruler("data/cache/redbull_1206/cPy4Am-I8Zg.mp4", 60.0, "rb02_60")
ruler("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 5.0, "rb03_5")
ruler("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 285.0, "rb03_285")
ruler("data/cache/redbull_1206/Kqh_jk9lK4U.mp4", 164.0, "rb04_164")
ruler("data/cache/redbull_1206/eBbgrrEPkzY.mp4", 226.0, "rb05_226")
ruler("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 236.0, "rb05_236")
# Also save rb03 scoreboard proof screenshot (252s) required by leader_fact_gate!
subprocess.run([str(FFMPEG), "-y", "-ss", "252.0", "-i", "data/cache/redbull_1206/Glj5DQ5jNOY.mp4", "-frames:v", "1", "-q:v", "2",
                str(out / "rb03_scoreboard_252s.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("RB25 GRIDS & RULERS DONE")
