import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from stream_stack import build as stack_build

src = "data/cache/redbull_1206/Glj5DQ5jNOY.mp4"
work = Path("data/work/2026-12-06_rb03")
work.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

# c1: 0.00-11.50s (11.50s) - Untara Teemo hat + T1 locking Teemo & Rengar
# Top: Untara in Teemo hat + T1 draft row (x=0..1150, y=160..1080? Wait: Untara is centered x=400..1300 y=150..780, T1 draft is x=0..1080 y=760..1080; Caedrel cam is top-left x=0..300 y=0..280)
# Use clean 9:16 stack: Top = full Untara Teemo hat + T1 draft (x=0..1450, y=150..1080? Avoid Caedrel sliver at x=0..300 y=0..280 -> crop x=0..1450 y=280..1080? That cuts top of Teemo hat y=190!)
# Better: Top = Untara + T1 draft (x=310..1450, y=150..1080 -> 1140x930 -> wait too tall! Keep x=310..1550, y=160..980 = 1240x820 -> scales to 1080x714! Shows full Teemo hat + Untara face + T1 Rengar/Teemo draft + T1 vs MKOI logo, ZERO Caedrel sliver!)
# Bottom: Caedrel cam (x=0..300, y=0..280), cam_w=440 -> 440x410 (y=960..1370)!
raw_c1 = work / "c1_raw.mp4"
stack_build(src, 0.0, 11.5, raw_c1, game=(310, 160, 1240, 820), cam=(0, 0, 300, 280), game_y=230, cam_w=440, gap=22)
c1 = work / "c1_rb03.mp4"
af_duck = "volume='if(lt(t,2.75),0.12,if(lt(t,2.95),0.12+0.88*(t-2.75)/0.20,1.0))':eval=frame"
subprocess.run([str(FFMPEG), "-y", "-i", str(raw_c1), "-c:v", "copy", "-af", af_duck,
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw_c1.unlink(missing_ok=True)
print("BUILT rb03 c1:", c1)

# c2: 19.00-33.20s (14.20s) - Faker Rengar jungle killing Elyoya + bush jumps
# Full game zoom 1.32 directly via make_short (keep kill banner "T1 Faker has slain MKOI Elyoya!" & Red Bull logo intact)

# c3: 263.50-274.50s (11.00s) - Interviewer asking Faker about Barcelona crowd & vibe (full context!)
# Faker/interviewer centered on stage, Caedrel cam top-left (x=0..300 y=0..240)
# Top: stage (x=310..1650, y=80..1080 -> 1340x1000? Keep 1420x880 at x=310,y=100 -> scales to 1080x670 at y=230..900), Bottom: Caedrel cam (0,0,295,240) cam_w=480 -> 480x390 (y=922..1312)
c3 = work / "c3_rb03.mp4"
stack_build(src, 263.5, 274.5, c3, game=(310, 100, 1420, 880), cam=(0, 0, 295, 240), game_y=230, cam_w=480, gap=22)
print("BUILT rb03 c3:", c3)

# c4: 298.00-312.50s (14.50s) - Translator "I feel like this is better than Worlds" + Faker sly smile + Caedrel "WHAT THE HELL?!"
c4 = work / "c4_rb03.mp4"
stack_build(src, 298.0, 312.5, c4, game=(310, 60, 1480, 960), cam=(0, 0, 295, 240), game_y=230, cam_w=480, gap=22)
print("BUILT rb03 c4:", c4)

# Cover candidate: 302.0s Faker sly smile + translator OR 5.0s Untara Teemo hat -> let's grab BOTH and pick best!
# Actually Faker close-up with Red Bull mic (285.0s) or 302.0s + 5.0s Untara Teemo hat:
subprocess.run([str(FFMPEG), "-y", "-ss", "285.0", "-i", src, "-frames:v", "1", "-vf", "crop=1300:1080:320:0", "-q:v", "2",
                str(work / "cover_faker_285.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run([str(FFMPEG), "-y", "-ss", "5.0", "-i", src, "-frames:v", "1", "-vf", "crop=1240:820:310:160", "-q:v", "2",
                str(work / "cover_untara_5.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for name, p, t in [("chk_c1", c1, 4.0), ("chk_c3", c3, 5.0), ("chk_c4", c4, 5.0)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", str(p), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                    str(work / f"{name}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("RB03 PREP DONE")
