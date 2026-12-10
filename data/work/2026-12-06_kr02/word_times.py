import subprocess
import sys
from pathlib import Path
from faster_whisper import WhisperModel

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from common import FFMPEG

src_dir = Path(__file__).resolve().parent / "src"
model = WhisperModel("small", device="cpu", compute_type="int8")

for name in ["w1_2805.mp4", "w2_2920.mp4", "w3_2970.mp4"]:
    p = src_dir / name
    wav = src_dir / f"{p.stem}.wav"
    if not wav.exists():
        subprocess.run([FFMPEG, "-hide_banner", "-y", "-i", str(p), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True, capture_output=True)
    print(f"\n=== {name} ===")
    segs, _ = model.transcribe(str(wav), language="ko", word_timestamps=True, vad_filter=False)
    for s in segs:
        words = " ".join(f"[{w.start:.2f}-{w.end:.2f}]{w.word.strip()}" for w in (s.words or []))
        print(f"{s.start:6.2f}-{s.end:6.2f} | {s.text.strip()}")
        if words:
            print(f"    {words}")
