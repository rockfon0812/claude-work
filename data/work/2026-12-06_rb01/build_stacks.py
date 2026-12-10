import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from stream_stack import build as stack_build

work = Path("data/work/2026-12-06_rb01")
work.mkdir(parents=True, exist_ok=True)

# 1) c1: orig 3.05-14.30 (local 0.55-11.80 of mxt_c1.mp4, dur 11.25s)
# Gives 2.53s before caster says "Caps and Rekkles are switching sides!" at orig 5.58s!
raw_c1 = work / "c1_stack_raw.mp4"
stack_build(
    "data/work/rb01_src/mxt_c1.mp4", 0.55, 11.80, raw_c1,
    game=(360, 140, 1340, 860), cam=(32, 420, 292, 268),
    game_y=230, cam_w=460, gap=22
)
c1 = work / "c1_stack.mp4"
af_duck = "volume='if(lt(t,2.35),0.12,if(lt(t,2.53),0.12+0.88*(t-2.35)/0.18,1.0))':eval=frame"
subprocess.run([str(FFMPEG), "-y", "-i", str(raw_c1), "-c:v", "copy", "-af", af_duck,
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw_c1.unlink(missing_ok=True)
print("BUILT c1:", c1)

# 2) c2: orig 36.10-49.60 (local 1.10-14.60 of mxt_c2.mp4, dur 13.50s)
# Start game crop at x=318 so Caedrel's bottom-left cam never peeks into the top panel!
c2 = work / "c2_stack.mp4"
stack_build(
    "data/work/rb01_src/mxt_c2.mp4", 1.10, 14.60, c2,
    game=(318, 60, 1480, 740), cam=(28, 700, 286, 262),
    game_y=250, cam_w=540, gap=24
)
print("BUILT c2:", c2)

# 3) c3: orig 1301.10-1315.20 (local 1.10-15.20 of mxt_c3.mp4, dur 14.10s)
# Use mxt_c3.mp4 directly in plan with layout: zoom, zoom: 1.32, focus: 0.5 (keep scoreboard + Nexus + T1 bench + Faker + Caedrel intact)

# 4) c4: orig 351.80-365.70 (local 1.80-15.70 of ebb_c4.mp4, dur 13.90s)
# Top: arena rift atmosphere (no conflicting MKOI scoreboard); Bottom: HUGE Caedrel + red-jersey Caps interview cam
c4 = work / "c4_stack.mp4"
stack_build(
    "data/work/rb01_src/ebb_c4.mp4", 1.80, 15.70, c4,
    game=(300, 110, 1320, 430), cam=(0, 566, 424, 242),
    game_y=240, cam_w=1020, gap=24
)
print("BUILT c4:", c4)

# Extract sample frames from c1, c2, c4 stacks + cover candidates from mxt_c2
for name, p, t in [("chk_c1", c1, 4.0), ("chk_c2", c2, 3.0), ("chk_c2_late", c2, 11.5), ("chk_c4", c4, 5.0)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", str(p), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                    str(work / f"{name}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Clean cover source crop (no bottom-left cam or sponsor bar): Caps (red) + Faker + Red Bull crest + Rekkles (black)
subprocess.run([str(FFMPEG), "-y", "-ss", "1.4", "-i", "data/work/rb01_src/mxt_c2.mp4", "-frames:v", "1",
                "-vf", "crop=1520:760:318:50", "-q:v", "2",
                str(work / "cover_36.4.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([str(FFMPEG), "-y", "-ss", "8.0", "-i", "data/work/rb01_src/mxt_c2.mp4", "-frames:v", "1", "-q:v", "2",
                str(work / "cover_43.0.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("ALL RB01 PREP DONE")
