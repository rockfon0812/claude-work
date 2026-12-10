"""原片音量曲線（每 0.25 秒 RMS dB），看說話空檔的底噪／配樂。用法：levels.py <影片> <起> <訖>"""
import subprocess, sys
import numpy as np
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
r = subprocess.run([FF, "-v", "error", "-ss", f"{a:.3f}", "-i", src, "-t", f"{b - a:.3f}", "-ac", "1", "-ar", "16000",
                    "-f", "s16le", "-"], capture_output=True)
x = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768
n = 4000
rows = []
for i in range(0, len(x) - n + 1, n):
    v = x[i:i + n]
    db = 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)
    rows.append(db)
rows = np.array(rows)
print(f"min {rows.min():.1f}  p10 {np.percentile(rows, 10):.1f}  median {np.median(rows):.1f}  max {rows.max():.1f}")
line = ""
for i, db in enumerate(rows):
    t = a + i * 0.25
    if i % 8 == 0:
        line += f"\n{t:7.2f} "
    line += f"{db:6.1f}"
print(line)
