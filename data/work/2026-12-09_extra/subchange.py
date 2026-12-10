"""燒錄字幕區（畫面下緣帶狀）變化時間。用法：subchange.py <影片> <起> <訖> [y0 y1 比例，預設 0.84 0.98]"""
import subprocess, sys
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
y0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.84
y1 = float(sys.argv[5]) if len(sys.argv) > 5 else 0.98
w, h = 320, 180
r = subprocess.run([FF, "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}", "-vf",
                    f"fps=30,scale={w}:{h},format=gray", "-f", "rawvideo", "-"], capture_output=True)
fr = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.float32)
band = fr[:, int(h * y0):int(h * y1), :]
white = (band > 235).mean(axis=(1, 2)) * 100
mask = band > 235
prev = None
for i in range(len(band)):
    t = a + i / 30
    has = white[i] > 0.4
    if i == 0:
        print(f"{t:.2f} start white={white[i]:.2f}")
    else:
        inter = (mask[i] & mask[i - 1]).sum()
        uni = (mask[i] | mask[i - 1]).sum() or 1
        j = inter / uni
        if (has or prev) and j < 0.5:
            print(f"{t:.2f} change white={white[i]:.2f} jac={j:.2f}")
    prev = has
