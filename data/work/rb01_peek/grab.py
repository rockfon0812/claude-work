import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG

out = Path("data/work/rb01_peek")
out.mkdir(parents=True, exist_ok=True)
font = "C\\:/Windows/Fonts/arial.ttf"

def grid(src, base_t, rels, name):
    for i, r in enumerate(rels):
        p = out / f"{name}_{i:02d}.jpg"
        lbl = f"{base_t + r:.1f}s"
        vf = f"scale=480:-2,drawtext=fontfile='{font}':text='{lbl}':x=8:y=8:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.7"
        subprocess.run([str(FFMPEG), "-y", "-ss", str(r), "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "3", str(p)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cols = 4
    rows = (len(rels) + cols - 1) // cols
    subprocess.run([str(FFMPEG), "-y", "-i", str(out / f"{name}_%02d.jpg"), "-vf", f"tile={cols}x{rows}", "-frames:v", "1", "-q:v", "3", str(out / f"{name}_grid.jpg")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

grid("data/work/rb01_src/mxt_c1.mp4", 2.5, [0.9, 2.0, 3.5, 5.5, 7.5, 9.5, 11.0, 11.8], "c1")
grid("data/work/rb01_src/mxt_c2.mp4", 35.0, [1.1, 2.5, 4.0, 6.0, 8.0, 10.0, 12.0, 14.5], "c2")
grid("data/work/rb01_src/mxt_c3.mp4", 1300.0, [1.1, 2.5, 3.5, 5.5, 7.5, 10.0, 12.5, 15.0], "c3")
grid("data/work/rb01_src/ebb_c4.mp4", 350.0, [1.8, 4.0, 6.5, 9.0, 11.5, 14.0, 20.0, 30.0], "c4")
# Also save 1 full-res 1920x1080 frame from c1, c2, c3, c4 to measure exact webcam pixel box
for name, src, r in [("c1_full", "data/work/rb01_src/mxt_c1.mp4", 5.5),
                     ("c2_full", "data/work/rb01_src/mxt_c2.mp4", 4.0),
                     ("c3_full", "data/work/rb01_src/mxt_c3.mp4", 3.5),
                     ("c4_full", "data/work/rb01_src/ebb_c4.mp4", 6.5)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(r), "-i", src, "-frames:v", "1", "-q:v", "3", str(out / f"{name}.jpg")],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("ALL GRIDS DONE")
