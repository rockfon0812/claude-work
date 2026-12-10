"""下載本片用到的原片片段（只下載用到的秒數，存本機給定格／放大鏡用）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from common import ytdlp
OUT = Path(__file__).resolve().parent / "src"
CLIPS = {
    "T_3538_3582": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3538, 3582),
    "T_3610_3668": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3610, 3668),
    "K_17648_17664": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17648, 17664),
    "K_17732_17748": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17732, 17748),
    "K_17822_17836": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17822, 17836),
    "Q_1472_1482": ("https://www.youtube.com/watch?v=QsHEsYUYa6E", 1472, 1482),
    "V_8_62": ("https://www.youtube.com/watch?v=V3RGFtD2DFQ", 8, 62),
    # v2（使用者 12-09：真實畫面 40–50%）
    "W22T_3668_3702": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3668, 3702),
    "M22_2948_2962": ("https://www.youtube.com/watch?v=Ptk_SEOqjps", 2948, 2962),
    "M22_3014_3026": ("https://www.youtube.com/watch?v=Ptk_SEOqjps", 3014, 3026),
    "U22_1628_1652": ("https://www.youtube.com/watch?v=OAJGhI1cftw", 1628, 1652),
    "W23_642_688": ("https://www.youtube.com/watch?v=g3NcF5Uv-w4", 642, 688),
    "W25_2606_2630": ("https://www.youtube.com/watch?v=AXp6hL8MuDE", 2606, 2630),
    "M25_3798_3822": ("https://www.youtube.com/watch?v=TQiYG-tKakY", 3798, 3822),
    "M26_3480_3542": ("https://www.youtube.com/watch?v=8y6Stw9O8J8", 3480, 3542),
}
for name, (url, a, b) in CLIPS.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    if list(OUT.glob(name + ".mp4")):
        print(name, "exists"); continue
    for k in range(3):
        r = ytdlp(["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4", "--no-playlist",
                   "--download-sections", f"*{a}-{b}", "--force-keyframes-at-cuts", "-o", str(OUT / f"{name}.%(ext)s"), url], timeout=1500)
        if r.returncode == 0 and (OUT / f"{name}.mp4").exists():
            print(name, "ok", flush=True); break
        print(name, "fail", r.stderr[-300:], flush=True)
