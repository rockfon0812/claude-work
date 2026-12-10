import sys, subprocess
from pathlib import Path
sys.path.insert(0, "tools")
from common import FFMPEG
from stream_stack import build as stack_build

src = "data/cache/redbull_1206/cPy4Am-I8Zg.mp4"
work = Path("data/work/2026-12-06_rb02")
work.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920

# c1: 34.00-44.50s (10.50s)
# At 34-42.5s full game + bottom-right Jojo cam + left Caedrel cam; at 42.5-44.5s Caedrel enlarges cam.
# Build clean 9:16 video with full game zoomed slightly (1.28) centered, AND duck first 1.95s gently for opening TTS premise!
c1 = work / "c1_rb02.mp4"
fc1 = (
    f"[0:v]fps=30,split=2[bg][fg];"
    f"[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=20:5,eq=brightness=-0.18[b];"
    f"[fg]scale=1380:-2,crop={W}:min(ih\\,{H}):(iw-{W})/2:0[f];"
    f"[b][f]overlay=0:390[v]"
)
af1 = "volume='if(lt(t,1.90),0.12,if(lt(t,2.08),0.12+0.88*(t-1.90)/0.18,1.0))':eval=frame"
subprocess.run([str(FFMPEG), "-y", "-ss", "34.0", "-t", "10.5", "-i", src,
                "-filter_complex", fc1, "-map", "[v]", "-map", "0:a", "-af", af1,
                "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c1)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("BUILT c1:", c1)

# c2: 44.50-57.00s (12.50s)
# Top pane: right half (x=820..1860, y=0..1080 -> full Jojopyun x Faker selfie post at 45-47.8s, then live game!), scaled to h=660 centered on blur bg
# Bottom pane: enlarged Caedrel reaction cam (x=0..770, y=330..1080), scaled to w=560 (h=546) below!
c2 = work / "c2_rb02.mp4"
fc2 = (
    f"[0:v]fps=30,split=3[bg][top][cam];"
    f"[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=22:5,eq=brightness=-0.22[b];"
    f"[top]crop=1040:1080:820:0,scale=-2:650[t];"
    f"[cam]crop=770:750:0:330,scale=560:-2[c];"
    f"[b][t]overlay=(W-w)/2:230[b1];"
    f"[b1][c]overlay=(W-w)/2:900[v]"
)
subprocess.run([str(FFMPEG), "-y", "-ss", "44.5", "-t", "12.5", "-i", src,
                "-filter_complex", fc2, "-map", "[v]", "-map", "0:a",
                "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c2)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("BUILT c2:", c2)

# c3: 57.00-68.20s (11.20s)
# Bleep swear word at orig 61.04-61.48s (= local 4.04-4.48s) cleanly with a short 1000Hz beep!
# Top pane: live game (x=780..1920, y=0..1080 -> h=460), Bottom pane: HUGE Caedrel shocked/laughing face (w=700, h=682)!
c3 = work / "c3_rb02.mp4"
fc3 = (
    f"[0:v]fps=30,split=3[bg][top][cam];"
    f"[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=22:5,eq=brightness=-0.22[b];"
    f"[top]crop=1140:760:780:120,scale=1080:-2[t];"
    f"[cam]crop=770:750:0:330,scale=640:-2[c];"
    f"[b][t]overlay=0:230[b1];"
    f"[b1][c]overlay=(W-w)/2:790[v];"
    f"[0:a]volume='if(between(t,4.02,4.50),0,1)':eval=frame[a_clean];"
    f"sine=frequency=1000:sample_rate=48000:duration=11.2,aformat=channel_layouts=stereo,"
    f"volume='if(between(t,4.04,4.46),0.22,0)':eval=frame[beep];"
    f"[a_clean][beep]amix=inputs=2:normalize=0:duration=first[aout]"
)
subprocess.run([str(FFMPEG), "-y", "-ss", "57.0", "-t", "11.2", "-i", src,
                "-filter_complex", fc3, "-map", "[v]", "-map", "[aout]",
                "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(c3)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("BUILT c3:", c3)

# Cover image: crop clean Jojopyun x Faker selfie + Caedrel shocked face (45.3s has Caedrel holding phone + big X selfie!)
subprocess.run([str(FFMPEG), "-y", "-ss", "45.5", "-i", src, "-frames:v", "1", "-q:v", "2",
                str(work / "cover_45.5.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# Extract check frames for visual verification
for name, p, t in [("chk_c1", c1, 4.0), ("chk_c2_selfie", c2, 2.0), ("chk_c3", c3, 7.0)]:
    subprocess.run([str(FFMPEG), "-y", "-ss", str(t), "-i", str(p), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "3",
                    str(work / f"{name}.jpg")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("RB02 PREP DONE")
