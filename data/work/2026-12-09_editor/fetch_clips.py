"""Download target clip sections for 2026-12-09 kr01 and kr02 at 1080p using project's make_short.download."""
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from make_short import download

WORK = ROOT / "data" / "work" / "2026-12-09_editor" / "raw"
WORK.mkdir(parents=True, exist_ok=True)

TARGETS = [
    ("kr01_s1", "https://www.youtube.com/watch?v=wr9h36dv3Mo", 166.0, 174.0),
    ("kr01_s2", "https://www.youtube.com/watch?v=wr9h36dv3Mo", 182.0, 203.0),
    ("kr01_s3", "https://www.youtube.com/watch?v=wr9h36dv3Mo", 347.0, 367.0),
    ("kr01_s4", "https://www.youtube.com/watch?v=wr9h36dv3Mo", 554.0, 570.0),
    ("kr02_s1", "https://www.youtube.com/watch?v=YHHzLYWUFTA", 95.0, 105.0),
    ("kr02_s2", "https://www.youtube.com/watch?v=YHHzLYWUFTA", 388.0, 412.5),
    ("kr02_s3", "https://www.youtube.com/watch?v=YHHzLYWUFTA", 422.0, 446.5),
    ("kr02_s4", "https://www.youtube.com/watch?v=YHHzLYWUFTA", 490.0, 514.0),
]

for name, url, t0, t1 in TARGETS:
    existing = list(WORK.glob(f"{name}.*"))
    if existing and existing[0].suffix not in (".part", ".ytdl"):
        print(f"SKIP {name}: {existing[0].name}")
        continue
    p = download(url, WORK, (t0, t1), name=name)
    print(f"OK {name}: {p.name} ({p.stat().st_size // 1024} KB)")
