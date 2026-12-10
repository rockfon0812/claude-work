"""2026-12-05 kr02（Faker 花 1.5 小時親手寫《蓋高 T1 總部大樓》＋Wolf／Bang 測試）直式裁切與上下分割：
- 全片所有片段均去除原片底端韓文燒錄字幕（y<=820~870），並保留左上 T1 Everywhere 官方標誌。
- 遊戲對戰雙欄段（413–422s、458–463s、485–488s）採上下分割直式構圖：上遊戲大樓畫面（y=200..760）、下三人實拍放大（y=778..1390）。
- 字幕安全帶統一落在 y=1440..1535（sub_margin=385），不壓臉、不蓋原片。
- 嚴守 leader_fact_gate：不寫「25 樓」，Bang 節拍寫「喲伊！喲伊！」不寫「喔喔」。
- 不鏡像、不變速、不變調。
"""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402

SRC = ROOT / "data/work/2026-12-05_kr02/src/HgwGZ9JClRg.mp4"
OUT = ROOT / "data/work/2026-12-05_kr02/stack"
OUT.mkdir(parents=True, exist_ok=True)

# Full-screen crops: (x, y, w, h, fy) — all keep top-left T1 Everywhere logo (except tight Faker close-ups where logo is also inside x=0) and cut above bottom subs!
WIDE_TRIO   = (0, 0, 1920, 820, 420)     # 1080x462 -> y=420..882 (trio: Wolf, Bang, Faker; cuts yellow subs at y=840+)
FAKER_SOLO  = (0, 0, 1660, 825, 390)     # 1080x536 -> y=390..926 (Faker centered + top-left logo; cuts y>=840 subs)
FAKER_LAUGH = (0, 0, 1660, 790, 400)     # 1080x514 -> y=400..914 (150-157s: cuts 2-line STAFF subs at y>=810!)
WOLF_MAD    = (0, 0, 1720, 845, 390)     # 1080x530 -> y=390..920 (422-425s Wolf & Bang laughing; cuts y>=860 subs)
FAKER_EXCUSE= (0, 0, 1860, 860, 395)     # 1080x500 -> y=395..895 (449-451s Faker & Wolf; cuts bottom subs at y>=875)
UNTARA_SHOT = (0, 0, 1680, 825, 395)     # 1080x530 -> y=395..925 (132-139s Faker + Untara cutout; cuts bottom subs)

# Dual-pane game + 3 players vertical stack (fix1: game_y=264 clears classic title bottom y~225 so 31F/20F/23F is 100% visible!):
# Top: game (0, 0, 768, 1040) -> w=398, h=540 at y=264..804
# Bottom: players (770, 60, 1150, 810) -> w=824, h=580 at y=820..1400 (cleanly above subtitles at y~1475..1555!)
DUAL_GAME = dict(game=(0, 0, 768, 1040), game_w=398, game_h=540, game_y=264,
                 cam=(770, 60, 1150, 810), cam_w=824, cam_h=580, cam_y=820)
# Wolf 413-422s: Wolf sits slightly lower (y=680..880), so crop cam y=55..880 (h=825) -> w=814, h=584 at y=820..1404
DUAL_WOLF = dict(game=(0, 0, 768, 1040), game_w=398, game_h=540, game_y=264,
                 cam=(770, 55, 1150, 825), cam_w=814, cam_h=584, cam_y=820)

CLIPS = [
    ("s01_intro",    29.20,  32.20, ("face", WIDE_TRIO)),     # 3.00s: 開場前提旁白（plan改直讀原片zoom）
    ("s02_qa",       33.60,  39.50, ("face", WIDE_TRIO)),     # 5.90s: 不是我請來的→不會傷心吧→請直說（fix1延到39.5）
    ("s03_time",     41.60,  44.60, ("face", FAKER_SOLO)),    # 3.00s: 只有一個半小時能做
    ("s04_bridge1", 126.00, 128.70, ("face", FAKER_SOLO)),    # 2.70s: 中段旁白1（被問誰會墊底）
    ("s05_untara",  132.00, 139.20, ("face", UNTARA_SHOT)),   # 7.20s: 點名義進 Untara 光榮倒數第一
    ("s06_destroy", 150.80, 157.60, ("face", FAKER_LAUGH)),   # 6.80s: 拆掉 T1 總部→伺服器會炸掉！
    ("s07_wolf_yoi",413.50, 421.80, ("dual", DUAL_WOLF)),     # 8.30s: Bang 狂喊喲伊！Wolf 止步 31 樓
    ("s08_wolf_mad",422.20, 426.80, ("face", WOLF_MAD)),      # 4.60s: 都是你害的我快瘋了→別怪別人（fix1延到426.8）
    ("s09_bridge2", 446.20, 448.40, ("face", WIDE_TRIO)),     # 2.20s: 中段旁白2（逼開發者上陣 + E1=A 鉤子）
    ("s10_excuse",  448.90, 451.40, ("face", FAKER_EXCUSE)),  # 2.50s: 開發和玩遊戲是兩回事
    ("s11_antibeat",456.00, 461.30, ("dual", DUAL_GAME)),     # 5.30s: Faker 停一拍踩反拍看傻老隊友（fix1改456.0-461.3）
    ("s12_cheater", 485.00, 488.40, ("dual", DUAL_GAME)),     # 3.40s: 真的超會偷吃步、取巧招用得真順
    ("s13_outro",    26.50,  29.10, ("face", WIDE_TRIO)),     # 2.60s: 結尾問句（fix1 2.7→2.6）
]


def build_face(a: float, b: float, out: Path, spec: tuple[int, int, int, int, int]) -> None:
    x0, y0, cw, ch, fy = spec
    oh = int(round(1080 * ch / cw / 2)) * 2
    fc = (
        f"[0:v]fps=30,split=2[a][b];"
        f"[a]crop={cw}:{ch}:{x0}:{y0},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=28:3,eq=brightness=-0.18[bg];"
        f"[b]crop={cw}:{ch}:{x0}:{y0},scale=1080:{oh}:flags=lanczos,eq=brightness=0.04:contrast=1.05,"
        f"unsharp=5:5:0.5[fg];"
        f"[bg]drawbox=x=0:y={fy - 6}:w=1080:h={oh + 12}:color=black@0.55:t=fill[bg2];"
        f"[bg2][fg]overlay=0:{fy},format=yuv420p[v]"
    )
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(SRC),
         "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)],
        check=True,
    )


def build_dual(a: float, b: float, out: Path, spec: dict) -> None:
    gx, gy, gw, gh = spec["game"]
    cx, cy, cw, ch = spec["cam"]
    g_w, g_h, g_y = spec["game_w"], spec["game_h"], spec["game_y"]
    c_w, c_h, c_y = spec["cam_w"], spec["cam_h"], spec["cam_y"]
    fc = (
        f"[0:v]fps=30,split=3[a][b][c];"
        f"[a]crop={gw}:{gh}:{gx}:{gy},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=28:3,eq=brightness=-0.22[bg];"
        f"[b]crop={gw}:{gh}:{gx}:{gy},scale={g_w}:{g_h}:flags=lanczos,unsharp=5:5:0.5[game];"
        f"[c]crop={cw}:{ch}:{cx}:{cy},scale={c_w}:{c_h}:flags=lanczos,eq=brightness=0.04:contrast=1.05,unsharp=5:5:0.6[cam];"
        f"[bg]drawbox=x={(1080 - g_w)//2 - 6}:y={g_y - 6}:w={g_w + 12}:h={g_h + 12}:color=black@0.55:t=fill[t1];"
        f"[t1][game]overlay=({1080}-w)/2:{g_y}[t2];"
        f"[t2]drawbox=x={(1080 - c_w)//2 - 6}:y={c_y - 6}:w={c_w + 12}:h={c_h + 12}:color=black@0.55:t=fill[t3];"
        f"[t3][cam]overlay=({1080}-w)/2:{c_y},format=yuv420p[v]"
    )
    subprocess.run(
        [FFMPEG, "-v", "error", "-y", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(SRC),
         "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "17",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)],
        check=True,
    )


index = {}
total = 0.0
for name, a, b, (kind, lay) in CLIPS:
    out = OUT / f"{name}.mp4"
    if kind == "face":
        build_face(a, b, out, lay)
    else:
        build_dual(a, b, out, lay)
    dur = round(b - a, 3)
    total += dur
    index[name] = {
        "orig_start": a, "orig_end": b, "dur": dur,
        "file": str(out.relative_to(ROOT)).replace("\\", "/"), "kind": kind,
    }
    print(f"{name:14s} {a:6.2f}-{b:6.2f} ({dur:.2f}s)")

(ROOT / "data/work/2026-12-05_kr02/stack_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(f"Total kr02 duration: {total:.2f}s")

# Build cover_src.png for kr02:
# Top (y=0..580): Faker bursting out laughing (155.2s, clean above y=780, zero STAFF text)
# Mid (y=586..1180): Left = T1 HQ Tower pixel game (176.0s) + Right = Bang & Wolf stunned behind Faker (456.0s)
cover_dir = ROOT / "data/cards/2026-12-05_kr02"
cover_dir.mkdir(parents=True, exist_ok=True)
f1 = cover_dir / "_faker.png"
f2 = cover_dir / "_shock.png"
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "155.2", "-i", str(SRC), "-frames:v", "1", str(f1)], check=True)
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "456.0", "-i", str(SRC), "-frames:v", "1", str(f2)], check=True)

faker = Image.open(f1).convert("RGB").crop((460, 20, 1520, 770))   # 1060x750 crisp laughing Faker (no logo overlap, no subs)
shock_full = Image.open(f2).convert("RGB")
game_box = shock_full.crop((20, 20, 740, 1020))                     # 720x1000 game tower
trio_box = shock_full.crop((810, 60, 1890, 880))                    # 1080x820 Bang/Wolf shocked + Faker focused

f_sc = faker.resize((1080, 764), Image.LANCZOS)
bg = f_sc.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.GaussianBlur(32))
bg = ImageEnhance.Brightness(bg).enhance(0.4)
canvas = bg.copy()
canvas.paste(f_sc.crop((0, 10, 1080, 600)), (0, 0))                 # y=0..590 Faker laughing
dr = ImageDraw.Draw(canvas)
dr.rectangle([(0, 586), (1080, 598)], fill=(34, 197, 94))
# Lower hero band y=598..1198 (height 600): left game 380px + right trio 700px
g_sc = game_box.resize((380, 600), Image.LANCZOS)
t_sc = trio_box.resize((700, 600), Image.LANCZOS)
canvas.paste(g_sc, (0, 598))
canvas.paste(t_sc, (380, 598))
dr.rectangle([(376, 598), (384, 1198)], fill=(34, 197, 94))
canvas.save(cover_dir / "cover_src.png")
f1.unlink(missing_ok=True)
f2.unlink(missing_ok=True)
print("ALL kr02 STACKS & COVER_SRC BUILT!")
