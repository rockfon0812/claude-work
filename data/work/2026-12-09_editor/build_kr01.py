"""Build 2026-12-09 Short #1 (kr01: Oner x Bumjin singing lesson) clean single-frame vertical 1080x1920 clips & cover source.
Preserves top-left Comehere_ONER watermark (and bottom-right T1 credit in s2) with clean blurred fill,
zero duplicated dual-window clutter, and clean subtitle zone directly below the video frame!
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG

RAW = ROOT / "data" / "work" / "2026-12-09_editor" / "raw"
OUT = ROOT / "data" / "work" / "2026-12-09_editor" / "kr01_clips"
CARD = ROOT / "data" / "cards" / "2026-12-09_kr-lol"
OUT.mkdir(parents=True, exist_ok=True)
CARD.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920


def build_frame(src_name: str, t0: float, t1: float, crop_box: tuple, out_name: str,
                fg_y: int = 330):
    """Single crisp wide-portrait stage on blurred bg: preserves watermark + both speakers cleanly.
    Video occupies y=fg_y .. fg_y+fg_h (~330..1080); clean subtitle zone sits below at y=1110..1380!
    """
    src = RAW / f"{src_name}.mp4"
    out = OUT / f"{out_name}.mp4"
    dur = t1 - t0
    cx, cy, cw, ch = crop_box
    fg_h = int(round(W * ch / cw / 2)) * 2
    fc = (
        f"[0:v]fps=30,split=2[bg0][fg0];"
        f"[bg0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"boxblur=32:4,eq=brightness=-0.26:saturation=0.9[bg];"
        f"[fg0]crop={cw}:{ch}:{cx}:{cy},scale={W}:{fg_h}:flags=lanczos,"
        f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.45[fg];"
        f"[bg]drawbox=x=0:y={fg_y - 4}:w={W}:h={fg_h + 8}:color=black@0.55:t=fill[bg2];"
        f"[bg2][fg]overlay=0:{fg_y},format=yuv420p[v]"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out),
    ], check=True)
    print(f"BUILT {out_name}: {dur:.2f}s (fg {W}x{fg_h} at y={fg_y}..{fg_y + fg_h})")


# 1. Hook (orig 183.0-186.4s = 3.4s, muted in plan for intro VO -> 0s song audio!)
#    Full 1920x1080 preserves top-left Comehere_ONER logo & bottom-right T1 credit (fg_h=608, y=380..988)
#    Wait: use 1760x1080 or 1920x1080? In s2 bottom-right T1 credit reaches x=1890, so keep 1920x1080 -> 1080x608,
#    or slight vertical emphasis: 1920x1080 at y=360..968 is super clean and preserves both marks 100%!
build_frame("kr01_s2", 1.0, 4.4, (0, 0, 1920, 1080), "k1_01_hook", fg_y=360)

# 2. Max volume (orig 168.0-172.2s = 4.2s): crop x=0..1640 preserves top-left logo + both faces (1080x712, y=310..1022)
build_frame("kr01_s1", 2.0, 6.2, (0, 0, 1640, 1080), "k1_02_maxvol", fg_y=310)

# 3. Imitate question (orig 189.95-193.55s = 3.6s, starts AFTER song stops -> 0s song risk!)
build_frame("kr01_s2", 7.95, 11.55, (0, 0, 1920, 1080), "k1_03_imitate", fg_y=360)

# 4. Shy red ears (orig 197.8-201.4s = 3.6s): Oner alone talking "So embarrassing, so this is how it feels"
build_frame("kr01_s2", 15.8, 19.4, (0, 0, 1920, 1080), "k1_04_shy", fg_y=360)

# 5. Can't make a sound (orig 349.3-352.7s = 3.4s): crop x=0..1680 preserves top-left logo + both faces (1080x694, y=320..1014)
build_frame("kr01_s3", 2.3, 5.7, (0, 0, 1680, 1080), "k1_05_nervous", fg_y=320)

# 6. Half-beat off -> Baron Smite fight metaphor (orig 555.1-568.5s = 13.4s, ends on full-volume "just like a smite fight")
#    crop x=0..1760 preserves top-left logo + Oner + Bumjin (1080x662, y=335..997)
build_frame("kr01_s4", 1.1, 14.5, (0, 0, 1760, 1080), "k1_06_smite", fg_y=335)

# Crisp 1080p cover source: orig 184.5s (Oner covering ears face-down, Bumjin smiling beside him)
subprocess.run([
    FFMPEG, "-y", "-v", "error", "-ss", "2.50", "-i", str(RAW / "kr01_s2.mp4"),
    "-frames:v", "1", str(CARD / "kr01_cover_src.png"),
], check=True)
print("DONE kr01 clean single-frame clips")
