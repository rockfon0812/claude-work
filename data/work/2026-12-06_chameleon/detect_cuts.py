import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

src = r"d:\Projects\lol-shorts-agent\data\work\idea5zqo020.mp4"
ranges = [
    ("FARM_SHORT", 902, 929),
    ("ROBOT_SHORT", 933, 967),
    ("INTRO_END", 152, 158),
    ("R4_START", 542, 550),
    ("R4_END", 628, 634),
    ("R7_START", 843, 848),
    ("R8_END", 1022, 1028),
    ("R9_END", 1106, 1112),
    ("END_BOUND", 1166, 1172),
]

for label, t0, t1 in ranges:
    r = subprocess.run(
        [FFMPEG, "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-vf", "select='gt(scene,0.28)',showinfo", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    pts = [round(t0 + float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    print(f"{label} ({t0}-{t1}): {pts}")
