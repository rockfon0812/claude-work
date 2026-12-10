import sys, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from faster_whisper import WhisperModel

m = WhisperModel("medium", device="cpu", compute_type="int8")

def dump(src, s, e, lang, boost=False):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav = tf.name
    af = ["-af", "highpass=f=120,loudnorm=I=-16"] if boost else []
    subprocess.run([str(FFMPEG), "-y", "-ss", str(s), "-t", str(e - s), "-i", src, "-vn", *af, "-ar", "16000", "-ac", "1", wav],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    segs, _ = m.transcribe(wav, language=lang, vad_filter=False, condition_on_previous_text=False, word_timestamps=True)
    print(f"=== {Path(src).name} {s}-{e}s ({lang}) ===")
    for seg in segs:
        print(f"[{s+seg.start:.2f}-{s+seg.end:.2f}] {seg.text.strip()}")
    Path(wav).unlink(missing_ok=True)

# 1) rb03 Faker interview: English interviewer + Korean Faker + English translator
dump("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 262.0, 282.0, "en", boost=True)
dump("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 278.0, 297.0, "ko", boost=True)
dump("data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 295.0, 315.0, "en", boost=True)

# 2) rb04 Peyz birthday translator + Oner 50-year-old dad
dump("data/cache/redbull_1206/Kqh_jk9lK4U.mp4", 128.0, 172.0, "en", boost=True)
