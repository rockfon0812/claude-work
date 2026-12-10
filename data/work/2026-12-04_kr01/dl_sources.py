"""Download source ranges for 2026-12-04 kr01 (YHHzLYWUFTA) and kr02 (yZKi0i1aA7U)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from make_short import download, probe  # noqa: E402

WORK1 = ROOT / "data/work/2026-12-04_kr01/src"
WORK2 = ROOT / "data/work/2026-12-04_kr02/src"
WORK1.mkdir(parents=True, exist_ok=True)
WORK2.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("https://www.youtube.com/watch?v=YHHzLYWUFTA", 44.0, 66.0, WORK1, "kr01_c1"),
    ("https://www.youtube.com/watch?v=YHHzLYWUFTA", 384.0, 434.0, WORK1, "kr01_c234"),
    ("https://www.youtube.com/watch?v=YHHzLYWUFTA", 488.0, 500.0, WORK1, "kr01_c5"),
    ("https://www.youtube.com/watch?v=yZKi0i1aA7U", 215.0, 265.0, WORK2, "kr02_worlds25"),
]

for url, a, b, outdir, name in JOBS:
    p = download(url, outdir, (a, b), name=name)
    info = probe(p)
    print(f"{name}: {p}  {info.get('width')}x{info.get('height')} dur={info.get('duration'):.2f}s")
