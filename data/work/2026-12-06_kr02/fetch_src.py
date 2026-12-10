import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from common import FFMPEG, ytdlp

URL = "https://www.youtube.com/watch?v=P6XNKpeJQvs"
OUT_DIR = Path(__file__).resolve().parent / "src"
OUT_DIR.mkdir(parents=True, exist_ok=True)

r = ytdlp(["-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b", "-g", "--no-playlist", URL], timeout=60)
if r.returncode != 0:
    print("yt-dlp -g failed:", r.stderr)
    sys.exit(1)

urls = [line.strip() for line in r.stdout.splitlines() if line.strip()]
print("Got URLs:", len(urls))

# Download 3 windows with exact start offsets (fast HTTP seek via -ss before -i):
# w1: 2805.0 to 2850.0 (45s) -> Keria/Oner/Faker options + Keria + Faker
# w2: 2920.0 to 2950.0 (30s) -> Oner Han River
# w3: 2970.0 to 3052.0 (82s) -> Doran + Peyz + Doran betrayal + MCs laughing
windows = [
    ("w1_2805.mp4", 2805.0, 45.0),
    ("w2_2920.mp4", 2920.0, 30.0),
    ("w3_2970.mp4", 2970.0, 82.0),
]

for name, start, dur in windows:
    out = OUT_DIR / name
    if out.exists() and out.stat().st_size > 100_000:
        print("Exists:", out)
        continue
    if len(urls) >= 2:
        cmd = [
            FFMPEG, "-hide_banner", "-y",
            "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", urls[0],
            "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", urls[1],
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out),
        ]
    else:
        cmd = [
            FFMPEG, "-hide_banner", "-y",
            "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", urls[0],
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out),
        ]
    print(f"Downloading {name} ({start}s, {dur}s)...")
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0:
        print("ffmpeg failed:", res.stderr.decode("utf-8", "replace")[-600:])
        sys.exit(1)
    print(f"Done {name}: {out.stat().st_size} bytes")
