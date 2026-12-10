import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG

out = Path("data/work/rb25_peek")
font = "C\\:/Windows/Fonts/arial.ttf"
ts = [43, 44, 45, 46, 47, 48, 49, 50]
for i, t in enumerate(ts):
    vf = f"scale=480:-2,drawtext=fontfile='{font}':text='{t}s':x=8:y=8:fontsize=28:fontcolor=yellow:box=1:boxcolor=black@0.7"
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", "data/cache/redbull_1206/cPy4Am-I8Zg.mp4", "-frames:v", "1",
                    "-vf", vf, "-q:v", "3", str(out / f"selfie_{i:02d}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([str(FFMPEG), "-y", "-i", str(out / "selfie_%02d.jpg"), "-vf", "tile=4x2", "-frames:v", "1", "-q:v", "3",
                str(out / "rb02_selfie_sec.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# Also grab full-res 47.0s frame for rb02 cover & ruler!
subprocess.run([str(FFMPEG), "-y", "-ss", "47.0", "-i", "data/cache/redbull_1206/cPy4Am-I8Zg.mp4", "-frames:v", "1", "-q:v", "2",
                str(out / "rb02_47_full.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("SELFIE CHECK DONE")
