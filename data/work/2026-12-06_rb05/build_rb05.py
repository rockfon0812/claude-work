import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from stream_stack import build as stack_build

src_ebb = "data/cache/redbull_1206/eBbgrrEPkzY.mp4"
src_glj = "data/cache/redbull_1206/Glj5DQ5jNOY.mp4"
work = Path("data/work/2026-12-06_rb05")
work.mkdir(parents=True, exist_ok=True)

# c1: eBbgrrEPkzY 221.00-234.00s (13.00s) - ENDS BEFORE 234.36s swear word!
# Rekkles drafting Senna for G2 + Oner laughing spinning pen + Caedrel commenting
# Top: stage players (x=360..1620, y=140..1080 -> 1260x940 -> scales to 1080x806 -> keep y=180..1040 = 1260x860 -> 1080x738 at y=220..958)
# Bottom: Caedrel cam (x=0..360, y=750..1080) -> cam_w=460 -> 460x422 (y=978..1400)
raw_c1 = work / "c1_raw.mp4"
stack_build(src_ebb, 221.0, 234.0, raw_c1, game=(360, 180, 1260, 860), cam=(0, 750, 360, 330), game_y=215, cam_w=450, gap=20)
c1 = work / "c1_rb05.mp4"
af_duck = "volume='if(lt(t,1.85),0.12,if(lt(t,2.00),0.12+0.88*(t-1.85)/0.15,1.0))':eval=frame"
subprocess.run([str(FFMPEG), "-y", "-i", str(raw_c1), "-c:v", "copy", "-af", af_duck,
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw_c1.unlink(missing_ok=True)
print("BUILT rb05 c1:", c1)

# c2: eBbgrrEPkzY 253.60-262.40s (8.80s >=8s!) - G2 comms "Nice! Nice! We killed Caps! Worth!" + Oner laughing + G2 smiling
c2 = work / "c2_rb05.mp4"
stack_build(src_ebb, 253.6, 262.4, c2, game=(360, 160, 1340, 900), cam=(0, 750, 360, 330), game_y=215, cam_w=450, gap=20)
print("BUILT rb05 c2:", c2)

# c3: Glj5DQ5jNOY 229.60-243.20s (13.60s) - Caps joking on Caedrel's stream about looking like win-trading ("classic European experience!")
# Top: Rift action (x=300..1620, y=100..540 -> 1320x440 -> 1080x360 at y=220..580), Bottom: HUGE dual Caedrel + Caps cam (x=0..424, y=566..808) cam_w=1020 -> 1020x582 (y=604..1186)!
c3 = work / "c3_rb05.mp4"
stack_build(src_glj, 229.6, 243.2, c3, game=(300, 100, 1320, 440), cam=(0, 566, 424, 242), game_y=220, cam_w=1020, gap=24)
print("BUILT rb05 c3:", c3)

# Cover image: 256.0s Oner laughing OR 236.0s Caps & Caedrel laughing together -> grab 237.0s Caps+Caedrel cam crop & 226.0s Rekkles!
subprocess.run([str(FFMPEG), "-y", "-ss", "237.0", "-i", src_glj, "-frames:v", "1", "-vf", "crop=424:242:0:566,scale=1080:-2", "-q:v", "2",
                str(work / "cover_caps_caedrel.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([str(FFMPEG), "-y", "-ss", "256.5", "-i", src_ebb, "-frames:v", "1", "-vf", "crop=1200:900:360:160", "-q:v", "2",
                str(work / "cover_oner_256.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for name, p, t in [("chk_c1", c1, 5.0), ("chk_c2", c2, 4.0), ("chk_c3", c3, 5.0)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", str(p), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                    str(work / f"{name}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("RB05 PREP DONE")
