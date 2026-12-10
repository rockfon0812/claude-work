"""依原本 15/16 PASS 的標準直式格式（data/work/gartic_v2/build_stacks.py）完全重建 3 支 Chameleon Shorts（v4）：
固定原版幾何（絕不自創縮小底框，且逐鏡實測原片 1920x1080 座標，零重複視訊框、零壓臉、零標題蓋畫面）：
  - 頂部單行大標：title_y = 0.02（單行 ≤10 字，橫幅止於 y=164，100% 不蓋 GAME_Y=170！）
  - 上方遊戲區：GAME_Y = 170、高 726（y = 170–896，寬幅保留完整場地與偽裝主體，精準避開原片角落視訊框與底部燒錄韓字）
  - 中間字幕帶：GAP = 210（y = 896–1106），sub_margin = 830、callout y = 0.488（與 gartic_v2 完全一致，零重疊不壓臉）
  - 下方大視訊框：CAM_W = 720、CAM_H = 562（y = 1106–1668，實測各選手視訊框精準座標，零多餘遊戲條）
  - 全螢幕人臉段：比照 gartic_v2 face() 寬幅置中取臉（不切臉），原片底部韓英字幕條（y≥860）霧化，我們的中文字幕落在霧化帶內
  - 來源出處：credit_y = 0.875（y = 1680），底部空區嚴格僅 13%（252px）！
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
STACK_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "short_stack_v4"
STACK_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
GAME_Y = 170
GAME_H = 726      # 170..896 (aspect 1.4876)
GAP = 210         # 896..1106 (subtitles sit here: sub_margin=830, callout y=0.488)
CAM_Y = GAME_Y + GAME_H + GAP  # 1106
CAM_W = 720
CAM_H = 562       # 1106..1668 (bottom margin = 252px = 13.1%!)
FULL_H = 1498     # 170..1668


def render_subshot(t0: float, t1: float, mode: str, game, cam, out_mp4: Path):
    dur = t1 - t0
    frames = max(1, round(dur * 30))
    if mode == "stack":
        gx, gy, gw, gh = game
        cx, cy, cw, ch = cam
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.18[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:force_original_aspect_ratio=increase,crop={W}:{GAME_H},"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.55:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
    elif mode == "face_full":
        # Exact gartic_v2 face(): full-width 1080 centered on player's face, placed at y=GAME_Y,
        # blurring T1's bottom KR/EN burned subtitle strip (y >= sub_y) right behind our Chinese subtitle!
        px, py, pw, ph, sub_y = game
        oh = int(round(W * ph / pw / 2)) * 2
        k = oh / ph
        blur = ""
        if sub_y is not None and sub_y < py + ph:
            by = int((sub_y - py) * k)
            blur = f",split=2[f1][f2];[f2]crop={W}:{oh - by}:0:{by},boxblur=26:3[f3];[f1][f3]overlay=0:{by}"
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,eq=brightness=-0.18[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{oh}:flags=lanczos,"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4{blur}[fg];"
            f"[bg][fg]overlay=0:{GAME_Y},format=yuv420p[v]"
        )
    else:  # wide_tall: Oner+Keria side-by-side or Scoreboard — full width 1080 centered cleanly in 170..1668
        px, py, pw, ph = game
        oh = min(FULL_H, int(round(W * ph / pw / 2)) * 2)
        oy = GAME_Y + (FULL_H - oh) // 2
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.20[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{oh}:flags=lanczos,"
            f"eq=brightness=0.03:contrast=1.06,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{oy},format=yuv420p[v]"
        )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur + 0.15:.3f}", "-i", str(SRC),
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-frames:v", str(frames), "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], check=True)


def build_block(name: str, t_start: float, t_end: float, shots: list, out_mp4: Path):
    tmp_dir = STACK_DIR / f"_tmp_{name}"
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
    dur = t_end - t_start
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(v_out),
        "-ss", f"{t_start:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ], check=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"BUILT {name}: {out_mp4.name} ({dur:.2f}s)")


# Pixel-verified webcam boxes from cam_probe/sheet_a, sheet_b, sheet_c:
CAM_FAKER_BIG = (1200, 440, 720, 620)     # p01_937
CAM_FAKER_FAR = (1355, 720, 400, 360)     # p02_942, p04_955 (Faker cam at x=1355..1755, y=720..1080)
CAM_FAKER_BR  = (1255, 755, 370, 315)     # p07, p10, p15, q06
CAM_ONER_BL   = (0, 735, 425, 345)        # p03, q02, q05, q07, q11
CAM_ONER_BIG  = (0, 590, 615, 490)        # q01_960
CAM_ONER_ZOOM = (0, 675, 550, 405)        # p16_608, q09_626
CAM_KERIA_BR  = (1490, 735, 430, 345)     # p05, q04, q12
CAM_KERIA_Z   = (1370, 640, 550, 440)     # q10_567
CAM_UNT_FAR   = (1470, 800, 450, 280)     # p06_915, q03_1110
CAM_UNT_MID   = (1195, 800, 475, 280)     # p14_578, q08_620
CAM_UNT_ZOOM  = (1220, 670, 490, 410)     # p09_1112

# ---------- SHORT #1 ----------
s1_b1_shots = [
    (934.00, 940.90, "stack", (0, 0, 1190, 800), CAM_FAKER_BIG),         # Robot sofa left + Big Faker right
    (940.90, 945.20, "stack", (240, 0, 1080, 715), CAM_FAKER_FAR),       # Toy room dice (clear of Faker cam 1355,720)
    (945.20, 954.13, "stack", (435, 0, 1290, 865), CAM_ONER_BL),         # Oner POV dice (right of Oner BL cam)
    (954.13, 956.28, "stack", (240, 0, 1080, 715), CAM_FAKER_FAR),       # Robot mid (clear of Faker cam 1355,720)
    (956.28, 966.50, "stack", (620, 0, 1295, 870), CAM_ONER_BIG),        # Robot close-up (right of Big Oner BL cam)
]
build_block("s1_b1", 934.00, 966.50, s1_b1_shots, STACK_DIR / "s1_b1_robot.mp4")

s1_b2_shots = [
    (903.50, 913.53, "stack", (0, 0, 1290, 865), CAM_KERIA_BR),          # Farm cow + hay gnome (left of Keria BR cam)
    (913.53, 917.55, "stack", (170, 0, 1290, 865), CAM_UNT_FAR),         # Oner dirt mound (left of Untara far-BR cam)
    (917.55, 919.48, "stack", (240, 0, 1120, 748), CAM_FAKER_BR),        # Faker farm POV above Faker cam
    (919.48, 924.38, "stack", (435, 0, 1290, 865), CAM_ONER_BL),         # Oner dirt mound caught (right of Oner BL cam)
    (924.38, 928.55, "face_full", (420, 80, 1000, 1000, 860), None),     # Oner full face centered + blurred KR sub!
]
build_block("s1_b2", 903.50, 928.55, s1_b2_shots, STACK_DIR / "s1_b2_farm.mp4")

# ---------- SHORT #2 ----------
s2_b1_shots = [
    (1109.80, 1111.60, "stack", (200, 0, 1265, 850), CAM_UNT_FAR),       # Izakaya 肉 sign (left of Untara far-BR)
    (1111.60, 1113.85, "stack", (160, 0, 1000, 670), CAM_UNT_ZOOM),      # Zoomed 肉 cat sign (above/left of Untara zoom)
    (1113.85, 1117.48, "stack", (360, 0, 1120, 748), CAM_FAKER_BR),      # Faker POV 肉 cat sign (above Faker cam)
    (1117.48, 1121.05, "stack", (200, 0, 1280, 860), CAM_KERIA_BR),      # Keria POV 肉 cat sign (left of Keria BR)
    (1121.05, 1123.37, "stack", (435, 0, 1280, 860), CAM_ONER_BL),       # Oner POV 肉 cat sign (right of Oner BL)
    (1123.37, 1125.05, "stack", (200, 0, 1280, 860), CAM_KERIA_BR),      # Keria POV 肉 cat sign (left of Keria BR)
    (1125.05, 1127.22, "stack", (480, 0, 1120, 748), CAM_FAKER_BR),      # Faker caught POV (above Faker cam)
    (1127.22, 1131.73, "stack", (480, 0, 1120, 748), CAM_FAKER_BR),      # Faker caught reaction (above Faker cam)
    (1131.73, 1137.90, "face_full", (180, 80, 1080, 1000, 860), None),   # Faker laughing centered (x=720) + both hands!
]
build_block("s2_b1", 1109.80, 1137.90, s2_b1_shots, STACK_DIR / "s2_b1_izakaya.mp4")

s2_b2_shots = [
    (612.50, 616.25, "stack", (435, 0, 1280, 860), CAM_ONER_BL),         # Kitchen ballroom (right of Oner BL)
    (616.25, 623.83, "stack", (240, 0, 1185, 795), CAM_UNT_MID),         # Untara searching (above Untara mid-BR cam!)
    (623.83, 625.27, "stack", (435, 0, 1280, 860), CAM_ONER_BL),         # Oner POV (right of Oner BL)
    (625.27, 627.43, "stack", (570, 0, 1290, 865), CAM_ONER_ZOOM),       # Steak shelf reveal (right of Oner zoom BL)
    (627.43, 628.93, "face_full", (460, 80, 1000, 1000, 860), None),     # Oner stunned full face centered
    (628.93, 630.55, "face_full", (340, 80, 1000, 1000, 860), None),     # Faker beaming full face centered (x=840)
]
build_block("s2_b2", 612.50, 630.55, s2_b2_shots, STACK_DIR / "s2_b2_steak.mp4")

# ---------- SHORT #3 ----------
s3_b1_shots = [
    (565.17, 570.25, "stack", (0, 0, 1360, 910), CAM_KERIA_Z),           # Zoomed dining table watermelon (left of Keria zoom)
    (570.25, 573.88, "wide_tall", (160, 0, 1600, 1080), None),           # Oner + Keria side-by-side laughing
    (573.88, 577.02, "wide_tall", (0, 140, 1320, 740), None),            # Scoreboard close-up
    (577.02, 579.77, "stack", (240, 0, 1185, 795), CAM_UNT_MID),         # Untara shocked 1000 pts (above Untara mid-BR!)
    (579.77, 583.68, "stack", (200, 0, 1120, 748), CAM_FAKER_BR),        # Faker POV dining room (above Faker cam!)
    (583.68, 597.18, "stack", (180, 0, 1280, 860), CAM_KERIA_BR),        # Keria hiding -> caught (left of Keria BR)
    (597.18, 600.80, "stack", (435, 0, 1280, 860), CAM_ONER_BL),         # Oner POV ballroom (right of Oner BL)
    (600.80, 605.45, "stack", (200, 0, 1280, 860), CAM_KERIA_BR),        # Keria looking up at curtain (left of Keria BR)
    (605.45, 611.33, "stack", (560, 0, 1290, 865), CAM_ONER_ZOOM),       # Oner yellow/blue curtain (right of Oner zoom BL)
]
build_block("s3_b1", 565.17, 611.33, s3_b1_shots, STACK_DIR / "s3_b1_kitchen1k.mp4")

# Update 2026-12-06_t1-chameleon-short.json to EXACT gartic_v2 1-line title + geometry!
plan_path = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-short.json"
plans = json.loads(plan_path.read_text(encoding="utf-8"))

file_map = [
    ("data/work/2026-12-06_chameleon/short_stack_v4/s1_b1_robot.mp4", "data/work/2026-12-06_chameleon/short_stack_v4/s1_b2_farm.mp4"),
    ("data/work/2026-12-06_chameleon/short_stack_v4/s2_b1_izakaya.mp4", "data/work/2026-12-06_chameleon/short_stack_v4/s2_b2_steak.mp4"),
    ("data/work/2026-12-06_chameleon/short_stack_v4/s3_b1_kitchen1k.mp4",),
]
# Crisp 1-line titles (<=10 full-width chars, matching gartic_v2 so top bar ends at y=164 above GAME_Y=170!)
titles_1line = [
    "Faker繪畫教室笑瘋",
    "Faker神級偽裝掉漆",
    "Keria破千分Oner窗簾",
]

for idx, (item, files, t1) in enumerate(zip(plans, file_map, titles_1line)):
    item["url"] = files[0]
    item["title"] = t1
    item["title_y"] = 0.020
    item["sub_margin"] = 830    # Exact gartic_v2: sits cleanly in y=896..1106 middle gap with air under callout!
    item["sub_size"] = 62
    item["credit_y"] = 0.875    # y=1680 right under cam bottom y=1668 (bottom void only 13%!)
    for s_i, fpath in enumerate(files):
        item["segments"][s_i]["url"] = fpath
        if "callout" in item["segments"][s_i]:
            item["segments"][s_i]["callout"]["y"] = 0.488

plan_path.write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")
print("UPDATED ALL 3 SHORTS TO EXACT GARTIC_V2 V4 LAYOUT")
