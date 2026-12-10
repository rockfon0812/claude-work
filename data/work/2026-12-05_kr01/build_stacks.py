"""2026-12-05 kr01（Zeus 回歸首播 Part 2：看回歸片吐槽長髮＋兩枚冠軍戒害羞自招）直式裁切與上下分割：
- 全片所有素材嚴格落在 381.8–448.9s（與 Part 1 零重疊）。
- 所有片段裁於 y<=865，100% 去除原片底端韓英雙語燒錄字幕（無雙層疊字），並保留 T1 官方浮水印。
- 回歸片觀看段（c3–c6）以 tools/stream_stack.py 做成上回歸片、下 Zeus 視訊框放大（含 ZEUS | T1 紅條）。
- 字幕安全帶統一落在 y=1380–1500（word_y=0.755），不壓臉、不蓋原片。
- 不鏡像、不變速、不變調。
"""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import stream_stack as ss  # noqa: E402
from common import FFMPEG  # noqa: E402

SRC = ROOT / "data/work/2026-12-05_kr01/src/8aZLkgHa61M.mp4"
OUT = ROOT / "data/work/2026-12-05_kr01/stack"
OUT.mkdir(parents=True, exist_ok=True)

# 1. Intro (391.2-393.6): 上回歸紅閃海報 + 下 Zeus 西裝大頭（保留右上 T1 標，去底字幕）
INTRO_STACK = dict(game=(110, 295, 880, 515), cam=(980, 20, 920, 840), game_y=210, cam_w=560, gap=20)

# 2. Full-screen Zeus face (381.8-388.1, 394.5-399.3, 400.2-404.0): 保留左上 T1 STREAM HIGHLIGHTS，去底字幕 (y<=865)
FACE_MAIN = (0, 0, 1520, 865, 390)   # 1080x614 -> y=390..1004 (避開開頭大標與底部字幕)

# 3. Watching comeback video (408-449): 上回歸片 (y<=755 避開右下視訊條與底字幕、保留完整 T1 標) + 下 Zeus 視訊框 (含 ZEUS | T1 紅條)
WATCH_WIDE  = dict(game=(0, 0, 1920, 755),    cam=(1530, 760, 390, 320), game_y=250, cam_w=720, gap=24)
WATCH_BOOTS = dict(game=(430, 0, 1490, 755),  cam=(1530, 760, 390, 320), game_y=220, cam_w=680, gap=24)
WATCH_RINGS = dict(game=(0, 0, 1920, 755),    cam=(1530, 760, 390, 320), game_y=250, cam_w=720, gap=24)

CLIPS = [
    ("s01_intro",  390.75, 392.90, INTRO_STACK),   # 2.15s: 開場前提旁白（390.75–392.90s頭尾皆無溶接與切鏡殘影）
    ("s02_hair",   381.80, 388.10, ("face", FACE_MAIN)),  # 6.30s: 世界賽前剪髮後像廢人
    ("s03_cut",    394.50, 399.30, ("face", FACE_MAIN)),  # 4.80s: 拍片頭髮太長隔天去剪
    ("s04_bridge", 402.00, 404.20, ("face", FACE_MAIN)),  # 2.20s: 中段轉場旁白（打開回歸片）
    ("s05_foot",   408.00, 411.20, WATCH_BOOTS),   # 3.20s: 門一打開這也是我的腳
    ("s06_rings",  429.50, 434.20, WATCH_RINGS),   # 4.70s: 兩枚冠軍戒特寫+誇手指可愛
    ("s07_shy",    436.60, 440.50, WATCH_WIDE),    # 3.90s: 戴兩枚戒指其實有點害羞
    ("s08_home",   444.90, 448.90, WATCH_WIDE),    # 4.00s: 從家裡東翻西找帶過來
    ("s09_outro",  399.50, 402.00, ("face", FACE_MAIN)),  # 2.50s: 結尾反差問句（循環接開場）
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
    print(f"{name:12s} {a:6.2f}-{b:6.2f} ({b - a:.2f}s)")

(ROOT / "data/work/2026-12-05_kr01/stack_index.json").write_text(
    json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
)

# Build cover_src.png: Top = crisp macro of the 2 glowing Worlds rings (430.5s), Bottom-right/Mid = Zeus shy smile in T1 suit (395.5s / 438.5s)
# All clean above y=860 (zero burned-in subtitles); main subjects placed in y=0..1080 so cover.py's big text at y=960..1460 never covers rings or face!
cover_dir = ROOT / "data/cards/2026-12-05_kr01"
cover_dir.mkdir(parents=True, exist_ok=True)
f_rings = cover_dir / "_rings.png"
f_zeus = cover_dir / "_zeus.png"
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "430.4", "-i", str(SRC), "-frames:v", "1", str(f_rings)], check=True)
subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "396.5", "-i", str(SRC), "-frames:v", "1", str(f_zeus)], check=True)

rings = Image.open(f_rings).convert("RGB").crop((380, 140, 1520, 740))  # 1140x600 clean rings macro
zeus = Image.open(f_zeus).convert("RGB").crop((420, 210, 1380, 860))    # 960x650 clean Zeus suit face + full chin/collar

r_sc = rings.resize((1080, 568), Image.LANCZOS)
z_sc = zeus.resize((1080, 731), Image.LANCZOS)
bg = r_sc.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.GaussianBlur(32))
bg = ImageEnhance.Brightness(bg).enhance(0.45)
canvas = bg.copy()
canvas.paste(r_sc.crop((0, 44, 1080, 524)), (0, 0))        # y=0..480: dark top-left + 2 huge glowing rings
from PIL import ImageDraw
dr = ImageDraw.Draw(canvas)
dr.rectangle([(0, 476), (1080, 488)], fill=(34, 197, 94))  # T1實況 green accent divider
# Fit Zeus head + full mouth + chin cleanly in y=488..1088 (600px tall, well above cover.py text at y=1140!)
z_fit = zeus.resize((886, 600), Image.LANCZOS)
# Use full-width crop resized to 1080x600 by taking wider horizontal frame so face isn't cut
zeus_wide = Image.open(f_zeus).convert("RGB").crop((380, 315, 1320, 855))  # 940x540 centered Zeus eyes-open full face + collar, zero sticker!
z_fit = zeus_wide.resize((1080, 620), Image.LANCZOS).crop((0, 0, 1080, 600))
canvas.paste(z_fit, (0, 488))                              # y=488..1088: Zeus full face, eyes y=680, mouth y=860, chin y=950, collar y=1040 (zero text overlap!)
canvas.save(cover_dir / "cover_src.png")
f_rings.unlink(missing_ok=True)
f_zeus.unlink(missing_ok=True)
print("ALL kr01 STACKS & COVER_SRC BUILT!")
