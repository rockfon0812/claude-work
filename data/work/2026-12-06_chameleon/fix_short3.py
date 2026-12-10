"""精修 Short #3（03_Keria狂刷破千分_Oner變身窗簾）：
1. 0:06 Oner+Keria 雙人笑瘋改完整等比滿寬（不裁左右臉）
2. 0:08–0:10 計分板改完整等比滿寬（完整露出 #1 Keria 910->934 數字）
3. 0:36 (600.8–603.6s) 鏡頭切回右下 Keria（消掉左下 SAMSUNG）
4. s3_cover_src.png 改雙人完整無裁臉大笑圖
"""
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
STACK_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "short_stack"
COV_DIR = ROOT / "data" / "cards" / "2026-12-06_chameleon_short"

W, H = 1080, 1920
GAME_Y, GAME_H = 245, 720
CAM_W, CAM_H = 660, 400
CAM_Y = GAME_Y + GAME_H + 20


def render_subshot(t0, t1, mode, game, cam, out_mp4):
    dur = t1 - t0
    frames = max(1, round(dur * 30))
    if mode == "stack":
        gx, gy, gw, gh = game
        cx, cy, cw, ch = cam
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.20[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:flags=lanczos,eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.6:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
    else:  # fit_wide: full-width 1080 proportional height (never clips left/right!)
        px, py, pw, ph = game
        target_h = int(round(W * ph / pw / 2)) * 2
        py_top = max(260, (1400 - target_h) // 2 + 120)
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.24[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{target_h}:flags=lanczos,"
            f"eq=brightness=0.03:contrast=1.06,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{py_top},format=yuv420p[v]"
        )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur + 0.15:.3f}", "-i", str(SRC),
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-frames:v", str(frames), "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], check=True)


# Exact shots for Short #3 (565.17 - 611.33s)
shots = [
    (565.17, 570.25, "stack", (140, 20, 1290, 860), (1460, 690, 460, 390)),    # Keria tabletop farming
    (570.25, 573.88, "fit_wide", (160, 0, 1600, 1080), None),                  # Full uncropped Oner + Keria laughing!
    (573.88, 577.02, "fit_wide", (0, 140, 1320, 740), None),                   # Full uncropped Scoreboard #1 Keria 910->934!
    (577.02, 579.77, "stack", (200, 20, 1260, 840), (1180, 700, 440, 380)),    # Peanut shocked
    (579.77, 583.68, "stack", (260, 20, 1260, 840), (1220, 690, 440, 380)),    # Faker POV
    (583.68, 597.18, "stack", (180, 20, 1290, 860), (1460, 690, 460, 390)),    # Keria busted + Peanut
    (597.18, 600.80, "stack", (260, 20, 1260, 840), (0, 700, 460, 380)),       # Oner POV approaching curtain (Oner BL)
    (600.80, 605.45, "stack", (260, 20, 1260, 840), (1460, 690, 460, 390)),    # Keria POV seeing curtain (Keria BR!)
    (605.45, 611.33, "stack", (260, 20, 1260, 840), (0, 700, 460, 380)),       # Oner holding head laughing + Zeus!
]

tmp_dir = STACK_DIR / "_tmp_s3_fix"
shutil.rmtree(tmp_dir, ignore_errors=True)
tmp_dir.mkdir(parents=True, exist_ok=True)
parts = []
for i, (a, b, m, g, c) in enumerate(shots):
    p = tmp_dir / f"s{i:02d}.mp4"
    render_subshot(a, b, m, g, c, p)
    parts.append(p)
lst = tmp_dir / "list.txt"
lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
v_out = tmp_dir / "v.mp4"
subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(v_out)], check=True)
out_mp4 = STACK_DIR / "s3_b1_kitchen1k_46s.mp4"
subprocess.run([
    FFMPEG, "-y", "-v", "error",
    "-i", str(v_out),
    "-ss", "565.170", "-t", "46.160", "-i", str(SRC),
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
    "-shortest", str(out_mp4),
], check=True)
shutil.rmtree(tmp_dir, ignore_errors=True)
print("REBUILT S3 BLOCK:", out_mp4)

# Clean full-width cover for Short #3: Oner + Keria laughing side-by-side (570.5s, 100% uncropped!)
tmp_cov = STACK_DIR / "_cov570.png"
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "570.5", "-i", str(SRC), "-frames:v", "1", str(tmp_cov)], check=True)
im570 = Image.open(tmp_cov).convert("RGB")
tmp_cov.unlink(missing_ok=True)
crop = im570.crop((160, 0, 1760, 1080))
canvas = Image.new("RGB", (W, H), (14, 22, 34))
bg = ImageEnhance.Brightness(crop.resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(24))).enhance(0.40)
canvas.paste(bg, (0, 0))
fg = crop.resize((W, 730), Image.Resampling.LANCZOS)
canvas.paste(fg, (0, 210))
d = ImageDraw.Draw(canvas)
d.rectangle([0, 206, W, 212], fill=(255, 255, 255))
d.rectangle([0, 938, W, 944], fill=(255, 255, 255))
canvas.save(COV_DIR / "s3_cover_src.png")
print("REBUILT S3 COVER SRC")
