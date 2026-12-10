"""kr02 小修（2026-12-08 重審必改 1、5）：重建 c02（game_t0=138.5，畫面到 145.45 後凍結最後一格補滿）＋重做數據卡第一行。"""
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SCOUT = ROOT / "data" / "work" / "2026-12-08_scout"
STACK = SCOUT / "stack_1208"
CARD_DIR = ROOT / "data" / "cards" / "2026-12-08_kr-lol"
CFO_SRC = SCOUT / "t1_cfo.mp4"
W, H = 1080, 1920
GAME_Y, GAME_H = 170, 726
CAM_Y = GAME_Y + GAME_H + 210
CAM_W, CAM_H = 720, 562
GAME_MID = (360, 0, 1200, 810)
CAM_RED = (580, 150, 760, 615)

what = sys.argv[1:] or ["c02", "card"]

if "c02" in what:
    out = STACK / "c02_kaisa_fed.mp4"
    bak = STACK / "c02_kaisa_fed_v1_183.mp4"
    if out.exists() and not bak.exists():
        shutil.copy2(out, bak)
    t0, t1, game_t0, game_avail = 147.4, 154.8, 138.5, 6.95  # 原片 145.55 切到紅框，遊戲畫面只取到 145.45
    dur = t1 - t0
    gx, gy, gw, gh = GAME_MID
    cx, cy, cw, ch = CAM_RED
    fc = (
        f"[1:v]fps=30,tpad=stop_mode=clone:stop_duration={dur - game_avail + 0.2:.2f},trim=duration={dur:.3f},setpts=PTS-STARTPTS,split=2[a][b];"
        f"[0:v]fps=30,crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
        f"unsharp=5:5:0.5[cam];"
        f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"boxblur=28:3,eq=brightness=-0.22[bg];"
        f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:force_original_aspect_ratio=increase,crop={W}:{GAME_H},"
        f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
        f"[bg][game]overlay=0:{GAME_Y}[t];"
        f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.60:t=fill[t2];"
        f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(CFO_SRC),
        "-ss", f"{game_t0:.3f}", "-t", f"{game_avail:.3f}", "-i", str(CFO_SRC),
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0", "-t", f"{dur:.3f}",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out),
    ], check=True)
    print("BUILT", out)

if "card" in what:
    card = CARD_DIR / "c01_cfo_comeback.png"
    bak = CARD_DIR / "c01_cfo_comeback_v1.png"
    if card.exists() and not bak.exists():
        shutil.copy2(card, bak)
    raw_bg = CARD_DIR / "_tmp_cfo_bg.png"
    raw_cam = CARD_DIR / "_tmp_keria_cam.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "236.0", "-i", str(CFO_SRC), "-frames:v", "1", str(raw_bg)], check=True)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "148.5", "-i", str(CFO_SRC), "-frames:v", "1", str(raw_cam)], check=True)
    bg_full = Image.open(raw_bg).convert("RGB")
    s = max(W / bg_full.width, H / bg_full.height)
    bgr = bg_full.resize((int(bg_full.width * s), int(bg_full.height * s)), Image.Resampling.LANCZOS)
    bx, by = (bgr.width - W) // 2, (bgr.height - H) // 2
    card_im = bgr.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(radius=22))
    card_rgba = Image.alpha_composite(card_im.convert("RGBA"), Image.new("RGBA", (W, H), (10, 14, 22, 165)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rounded_rectangle([42, 195, W - 42, 875], radius=24, fill=(14, 19, 30, 225), outline=(59, 130, 246, 220), width=4)
    f_tag = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 48)
    f_txt = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 52)
    f_hdr = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 56)
    hdr_s = "2026 世界賽｜T1 vs 台灣 CFO"
    hbb = dr.textbbox((0, 0), hdr_s, font=f_hdr)
    dr.text(((W - (hbb[2] - hbb[0])) // 2, 238), hdr_s, font=f_hdr, fill=(255, 224, 0, 255))
    rows = [
        ("危機", "CFO 凱莎超肥 T1 喊要小心", (239, 68, 68)),
        ("轉折", "24分 Faker 中婭＋銳空開團", (250, 204, 21)),
        ("翻盤", "27分鐘逆轉晉級 2勝1敗組", (34, 197, 94)),
    ]
    for i, (tag, body, col) in enumerate(rows):
        ry = 365 + i * 165
        dr.rounded_rectangle([84, ry, 254, ry + 86], radius=14, fill=(*col, 255))
        tbb = dr.textbbox((0, 0), tag, font=f_tag)
        dr.text((84 + (170 - (tbb[2] - tbb[0])) // 2 - tbb[0], ry + (86 - (tbb[3] - tbb[1])) // 2 - tbb[1]),
                tag, font=f_tag, fill=(10, 14, 20, 255))
        bb = dr.textbbox((284, ry + 14), body, font=f_txt)
        print("row", i, "right edge", bb[2])
        dr.text((284, ry + 14), body, font=f_txt, fill=(255, 255, 255, 255))
    cam_src = Image.open(raw_cam).convert("RGB").crop((580, 150, 1340, 765)).resize((CAM_W, CAM_H), Image.Resampling.LANCZOS)
    cam_x = (W - CAM_W) // 2
    dr.rectangle([cam_x - 6, CAM_Y - 6, cam_x + CAM_W + 6, CAM_Y + CAM_H + 6], fill=(0, 0, 0, 160))
    card_rgba = Image.alpha_composite(card_rgba, ov)
    card_rgba.paste(cam_src, (cam_x, CAM_Y))
    card_rgba.convert("RGB").save(card)
    raw_bg.unlink(missing_ok=True)
    raw_cam.unlink(missing_ok=True)
    print("BUILT", card)
