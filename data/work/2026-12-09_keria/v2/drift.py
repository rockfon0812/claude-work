"""熊段對嘴檢查：成品音訊 vs 熊影片自帶 TTS 音訊，前後 4 秒窗互相關，偏移差＝漂移。"""
import json, subprocess, sys
import numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import FFMPEG
ROOT = Path(__file__).resolve().parents[4]
def pcm(f, ss, t, sr=8000):
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{t:.3f}", "-i", str(f), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, "<i2").astype(float)
def off(a, b, sr=8000):
    n = len(a) + len(b); A = np.fft.rfft(a - a.mean(), n); B = np.fft.rfft(b - b.mean(), n)
    c = np.fft.irfft(A * np.conj(B), n); k = int(np.argmax(c)); k = k - n if k > n // 2 else k
    return k / sr
p = json.loads((ROOT / "data/plans/2026-12-09_keria-notebook.json").read_text(encoding="utf-8"))[0]
long = ROOT / sys.argv[1]
t = 0.0
for s in p["segments"]:
    d = s["end"] - s["start"]
    if "/bear/" in s["url"] and s.get("say"):
        bf = ROOT / s["url"]
        o1 = off(pcm(long, t + 0.2, 4), pcm(bf, 0.2, 4)); o2 = off(pcm(long, t + d - 4.5, 4), pcm(bf, d - 4.5, 4))
        print(f"{s['_row']}  開頭偏移 {o1:+.3f}s  結尾偏移 {o2:+.3f}s  漂移 {o2 - o1:+.3f}s")
    t += d
