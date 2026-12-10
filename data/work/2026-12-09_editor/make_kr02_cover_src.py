"""kr02 封面底圖（v2）：原片 508.6 秒 Oner 側臉笑著問「괜찮아?」（眼睛張開）。
裁切 x 40–1240、y 0–880：左上 T1 STREAM HIGHLIGHTS 完整入鏡（不靠裁切去浮水印）、原片燒錄字幕（y≥905）不入鏡，所以不需要 cover_subs。
放在 1080x1920 底圖 y=270（下巴約在 y≈1012，cover.py 大字從 y≈1105 開始，不壓臉；左上標籤 y 211–311 在浮水印 y≈335 之上）。"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance
ROOT = Path(r"D:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG
RAW = ROOT / "data" / "work" / "2026-12-09_editor" / "raw"
tmp = ROOT / "data" / "work" / "2026-12-09_editor" / "inspect" / "kr02_cover_frame_508.6.png"
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "18.60", "-i", str(RAW / "kr02_s4.mp4"), "-frames:v", "1", str(tmp)], check=True)
fr = Image.open(tmp).convert("RGB")
fg = fr.crop((40, 0, 1240, 880)).resize((1080, 792), Image.LANCZOS)
bg = fr.resize((int(1920 * 1920 / 1080), 1920)).filter(ImageFilter.GaussianBlur(40))
x0 = (bg.width - 1080) // 2
canvas = ImageEnhance.Brightness(bg.crop((x0, 0, x0 + 1080, 1920))).enhance(0.5)
canvas.paste(fg, (0, 270))
out = ROOT / "data" / "cards" / "2026-12-09_kr-lol" / "kr02_cover_src.png"
canvas.save(out)
print(out)
