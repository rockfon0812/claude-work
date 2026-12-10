import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from stream_stack import build as stack_build

src = "data/cache/redbull_1206/Kqh_jk9lK4U.mp4"
work = Path("data/work/2026-12-06_rb04")
work.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

# c1: 15.80-31.30s? Wait: host says "yesterday was Peyz's birthday" at 18.08s!
# So start at 15.60-31.30s -> 15.7s is >15s! Keep 15.60-30.50s? Wait host finishes "Happy Birthday" at 31.24s!
# Better: start at 17.00-31.40s (14.40s)! Wait: 17.00-18.08s is only 1.08s before "yesterday was Peyz's birthday".
# Let's start at 16.50-31.40s (14.90s <=15s!) and make our opening TTS super punchy ("Peyz驚喜慶生，Oner像老爸" = ~2.0s) ducking 0-1.6s,
# OR even cleaner: start c1 at 18.00-31.50s (13.50s) and put opening TTS right at 0.15-2.1s over crowd cheering? No, host speaks at 18.08-20.04s, then crowd cheers 20.04-22.10s!
# So start at 16.50-31.40s (14.90s <=15s!): host speaks "Yesterday was Peyz's birthday" at local 1.58-3.54s -> duck 0-1.55s, TTS "全場幫Peyz驚喜慶生！" is ~1.7s -> ends at 1.85s, zero collision!
raw_c1 = work / "c1_raw.mp4"
stack_build(src, 16.5, 31.4, raw_c1, game=(340, 20, 1280, 980), cam=(0, 760, 340, 320), game_y=210, cam_w=400, gap=20)
c1 = work / "c1_rb04.mp4"
af_duck = "volume='if(lt(t,1.50),0.12,if(lt(t,1.65),0.12+0.88*(t-1.50)/0.15,1.0))':eval=frame"
subprocess.run([str(FFMPEG), "-y", "-i", str(raw_c1), "-c:v", "copy", "-af", af_duck,
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raw_c1.unlink(missing_ok=True)
print("BUILT rb04 c1:", c1)

# c2: 48.00-60.00s (12.00s) - Giant birthday cake carried on stage + Barcelona crowd singing Happy Birthday
# Full stage zoom directly via make_short (zoom 1.32, focus 0.52)

# c3: 132.20-144.20s (12.00s) - Translator: "Honestly everything in Barcelona has been so wonderful... last my lifetime"
# Stage crop (x=340..1620, y=40..980 -> avoids bottom-left Caedrel & bottom-right Twitch chat!), Bottom: Caedrel cam (0,760,340,320)
c3 = work / "c3_rb04.mp4"
stack_build(src, 132.2, 144.2, c3, game=(340, 40, 1280, 920), cam=(0, 760, 340, 320), game_y=215, cam_w=420, gap=20)
print("BUILT rb04 c3:", c3)

# c4: 158.00-171.80s (13.80s) - Oner filming in right-background corner + Caedrel mimicking 50-year-old dad!
# Look at rb04_164_ruler.jpg: Oner is at x=1260..1380, y=380..540!
# Crop stage x=350..1600, y=80..980 (1250x900 -> scales to 1080x778 at y=215..993) AND draw a bright yellow highlight box around Oner during t=3.5..10.5s (orig 161.5-168.5s)!!
# In cropped coords (offset x=350, y=80): Oner is at x=900..1050, y=290..490 -> in 1080x778: scale = 1080/1250 = 0.864 -> x=778..907, y=250..423 (screen y = 215+250 = 465)!
c4 = work / "c4_rb04.mp4"
fc4 = (
    f"[0:v]fps=30,split=3[bg][top][cam];"
    f"[bg]crop=1250:900:350:80,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=22:5,eq=brightness=-0.22[b];"
    f"[top]crop=1250:900:350:80,scale=1080:-2,"
    f"drawbox=x=765:y=240:w=155:h=190:color=yellow@0.95:t=8:enable='between(t,3.4,10.2)'[t];"
    f"[cam]crop=340:320:0:760,scale=450:-2[c];"
    f"[b][t]overlay=0:215[b1];"
    f"[b1][c]overlay=(W-w)/2:1010[v]"
)
subprocess.run([str(FFMPEG), "-y", "-ss", "158.0", "-t", "13.8", "-i", src,
                "-filter_complex", fc4, "-map", "[v]", "-map", "0:a",
                "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c4)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("BUILT rb04 c4:", c4)

# Cover image: 171.0s Peyz smiling with giant birthday cake (crop out Caedrel & chat) OR 164.0s Peyz + cake + Oner filming in back!
subprocess.run([str(FFMPEG), "-y", "-ss", "171.0", "-i", src, "-frames:v", "1", "-vf", "crop=1260:920:340:60", "-q:v", "2",
                str(work / "cover_peyz_171.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for name, p, t in [("chk_c1", c1, 4.0), ("chk_c3", c3, 5.0), ("chk_c4_box", c4, 6.0)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", str(p), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                    str(work / f"{name}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("RB04 PREP DONE")
