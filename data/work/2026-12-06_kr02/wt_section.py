import sys, wave, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
from faster_whisper import WhisperModel
src, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
w = wave.open(src); sr = w.getframerate()
a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if w.getnchannels() > 1: a = a.reshape(-1, w.getnchannels()).mean(1)
seg = a[int(t0*sr):int(t1*sr)]
m = WhisperModel(sys.argv[4] if len(sys.argv) > 4 else "medium", device="cpu", compute_type="int8")
ss, _ = m.transcribe(seg, language="ko", word_timestamps=True, vad_filter=False)
for s in ss:
    print(f"{s.start+t0:6.2f}-{s.end+t0:6.2f} | {s.text.strip()}")
    print("   " + " ".join(f"[{x.start+t0:.2f}-{x.end+t0:.2f}]{x.word.strip()}" for x in s.words))
