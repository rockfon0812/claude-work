import sys, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from faster_whisper import WhisperModel

m_en = WhisperModel("small", device="cpu", compute_type="int8")

def dump(model, src, s, e, lang="en"):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav = tf.name
    subprocess.run([str(FFMPEG), "-y", "-ss", str(s), "-t", str(e - s), "-i", src, "-vn", "-ar", "16000", "-ac", "1", wav],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    segs, _ = model.transcribe(wav, language=lang, word_timestamps=True, vad_filter=True)
    print(f"=== {Path(src).name} {s}-{e}s ({lang}) ===")
    for seg in segs:
        ws = " ".join(f"{w.word.strip()}({s+w.start:.2f}-{s+w.end:.2f})" for w in (seg.words or []))
        print(f"[{s+seg.start:.2f}-{s+seg.end:.2f}] {ws}")
    Path(wav).unlink(missing_ok=True)

dump(m_en, "data/cache/redbull_1206/cPy4Am-I8Zg.mp4", 34.0, 71.0, "en")
dump(m_en, "data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 0.0, 35.0, "en")
dump(m_en, "data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 224.0, 246.0, "en")
dump(m_en, "data/cache/redbull_1206/Glj5DQ5jNOY.mp4", 298.0, 315.5, "en")
dump(m_en, "data/cache/redbull_1206/Kqh_jk9lK4U.mp4", 17.0, 34.0, "en")
dump(m_en, "data/cache/redbull_1206/Kqh_jk9lK4U.mp4", 131.0, 172.0, "en")
dump(m_en, "data/cache/redbull_1206/eBbgrrEPkzY.mp4", 218.0, 266.0, "en")
