"""下載 360p 掃描用片段並出時間戳縮圖表：python scan.py <name> ...（不給＝全部）"""
import sys, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import ytdlp, FFMPEG
from PIL import Image, ImageDraw
D = Path(__file__).resolve().parent / "scan"
S = {  # name: (id, a, b, step)
 "G17": ("REFARlys_6A", 2650, 3493, 6), "W22T": ("TzsCRtzIhDE", 3668, 4300, 6), "S22": ("fZlupZFIEIw", 0, 2169, 15),
 "M22": ("Ptk_SEOqjps", 2950, 3548, 6), "U22": ("OAJGhI1cftw", 1450, 1780, 5), "W23": ("g3NcF5Uv-w4", 430, 713, 4),
 "W25": ("AXp6hL8MuDE", 2000, 2628, 6), "W24": ("jWjrdz-lLdU", 24700, 25736, 8), "M25": ("TQiYG-tKakY", 3150, 3825, 6),
 "M26": ("8y6Stw9O8J8", 2950, 3564, 6), "S26": ("LgiefI3GNbw", 0, 1362, 10), "D20": ("6VoIo9SKIpM", 0, 340, 5),
 "Q20": ("CTxK2tDyWkU", 3300, 3804, 8), "T21": ("58TxMcsjs8w", 0, 653, 8), "KI": ("-dyK1IYdbMo", 0, 900, 8),
 "Z27": ("gfVF1LRvluY", 0, 85, 3),
}
def one(name):
    vid, a, b, step = S[name]
    mp4 = D / f"{name}.mp4"
    if not mp4.exists():
        r = ytdlp(["-f", "bv*[height<=360]+ba/b[height<=360]/b", "--merge-output-format", "mp4", "--no-playlist",
                   "--download-sections", f"*{a}-{b}", "-o", str(D / f"{name}.%(ext)s"), f"https://www.youtube.com/watch?v={vid}"], timeout=1800)
        if not mp4.exists():
            return f"{name} FAIL {r.stderr[-200:]}"
    # 縮圖表：每 step 秒一格，5 欄
    tmpdir = D / f"_{name}"; tmpdir.mkdir(exist_ok=True)
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(mp4), "-vf", f"fps=1/{step},scale=320:-2", str(tmpdir / "%04d.jpg")])
    fs = sorted(tmpdir.glob("*.jpg"))
    per = 40
    for p in range(0, len(fs), per):
        sub = fs[p:p + per]; w, h = Image.open(sub[0]).size
        sheet = Image.new("RGB", (w * 5, h * ((len(sub) + 4) // 5)))
        dr = ImageDraw.Draw(sheet)
        for i, f in enumerate(sub):
            t = a + (p + i) * step
            sheet.paste(Image.open(f), ((i % 5) * w, (i // 5) * h)); dr.text(((i % 5) * w + 4, (i // 5) * h + 2), f"{t:.0f}", fill="yellow")
        sheet.save(D / f"{name}_{p // per}.jpg")
        for f in sub: f.unlink()
    return f"{name} ok {len(fs)} frames"
names = sys.argv[1:] or list(S)
with ThreadPoolExecutor(5) as ex:
    for m in ex.map(one, names):
        print(m, flush=True)
