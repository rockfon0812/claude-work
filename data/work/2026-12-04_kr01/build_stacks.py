"""2026-12-04 kr01（Oner & Peyz 買兩台車＋單排撞車「你還好嗎」）v2 精調裁切：
呼叫 tools/stream_stack.py 製作統一 1080x1920 直式片段（上遊戲 y=175..850、下放大視訊框 y=815..1360），
全螢幕臉居中（y=380..1090）並裁除左側殘字與底字幕、保留 T1 官方浮水印，字幕安全帶統一在 y=1400..1500（sub_margin=420）。
不鏡像、不變速、不變調。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import stream_stack as ss  # noqa: E402
from common import FFMPEG  # noqa: E402

SRC = ROOT / "data/work/2026-12-04_kr01/src/YHHzLYWUFTA.mp4"
OUT = ROOT / "data/work/2026-12-04_kr01/stack"
OUT.mkdir(parents=True, exist_ok=True)

SPLIT   = dict(game=(0, 140, 960, 600),   cam=(980, 100, 940, 700),  game_y=175, cam_w=620, gap=24)
PEYZ_C1 = dict(game=(480, 95, 1180, 620), cam=(1242, 766, 404, 314), game_y=175, cam_w=680, gap=24)
ONER_G  = dict(game=(400, 35, 1280, 730), cam=(0, 750, 412, 330),    game_y=175, cam_w=680, gap=24)
PEYZ_G  = dict(game=(420, 35, 1280, 675), cam=(1242, 766, 404, 314), game_y=175, cam_w=680, gap=24)

FACE_R = (550, 0, 1340, 880, 380)   # (x,y,w,h,fy) 避開左側 (?)여서 與底字幕、保留右上 T1 標
FACE_L = (70,  0, 1440, 880, 400)   # 429.55–430.55s Oner 震驚（保留左上 HIGHLIGHTS、避右側數值與底字幕）

CLIPS = [
    ("s01_intro",      44.00,  47.50, SPLIT),
    ("s02_star",       48.00,  50.85, PEYZ_C1),
    ("s03_carpoor",    50.90,  54.50, ("face", FACE_R)),
    ("s04_twocars",    54.55,  59.50, ("face", FACE_R)),
    ("s05_homedorm",   59.60,  64.15, ("face", FACE_R)),
    ("s06_bridge",    384.20, 386.60, ONER_G),
    ("s07_slowfast",  387.70, 390.50, ("face", FACE_R)),
    ("s08_ugood1",    390.60, 392.60, ONER_G),
    ("s09_urfine",    401.50, 403.10, ONER_G),
    ("s10_peyzbanter",403.20, 411.80, PEYZ_G),
    ("s11_imhere",    421.80, 423.30, ONER_G),
    ("s12_bush",      423.40, 429.50, PEYZ_G),
    ("s13_howuknow",  429.55, 430.55, ("face", FACE_L)),
    ("s14_dive",      491.30, 496.65, ONER_G),
    ("s15_outro",      44.40,  47.20, SPLIT),
]


def build_face(a: float, b: float, out: Path, spec: tuple[int, int, int, int, int]) -> None:
    x0, y0, cw, ch, fy = spec
    oh = int(round(1080 * ch / cw / 2)) * 2
    fc = (
        f"[0:v]fps=30,split=2[a][b];"
        f"[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
        f"boxblur=28:3,eq=brightness=-0.18[bg];"
        f"[b]crop={cw}:{ch}:{x0}:{y0},scale=1080:{oh}:flags=lanczos,unsharp=5:5:0.5[fg];"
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


index = {}
for name, a, b, lay in CLIPS:
    out = OUT / f"{name}.mp4"
    if isinstance(lay, tuple) and lay[0] == "face":
        build_face(a, b, out, lay[1])
        desc = f"face={lay[1]}"
    else:
        ss.build(str(SRC), a, b, out, lay["game"], lay["cam"],
                 game_y=lay["game_y"], cam_w=lay["cam_w"], gap=lay["gap"])
        desc = f"game={lay['game']} cam={lay['cam']}"
    index[name] = {
        "orig_start": a, "orig_end": b, "dur": round(b - a, 3),
        "file": str(out.relative_to(ROOT)).replace("\\", "/"), "crop": desc,
    }
    print(f"{name:15s} {a:6.2f}-{b:6.2f} ({b-a:.2f}s)")

(ROOT / "data/work/2026-12-04_kr01/stack_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
)
print("ALL STACKS REBUILT!")
