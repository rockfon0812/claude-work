"""找換鏡頭的時間點（逐格差異）。用法：cuts.py <影片> <起> <訖> [門檻]"""
import subprocess, sys
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
th = float(sys.argv[4]) if len(sys.argv) > 4 else 25
w, h = 96, 54
r = subprocess.run([FF, "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}", "-vf",
                    f"fps=30,scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
for i, v in enumerate(d):
    if v > th:
        print(f"cut ~ {a + (i + 1) / 30:.3f}  diff={v:.1f}")
