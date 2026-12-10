"""v2 真實畫面 1080p 下載：整支（短片）或指定秒段。"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import ytdlp
OUT = Path(__file__).resolve().parents[1] / "src"
J = {  # name: (id, a, b)  a=None → 整支
    "KI_full": ("-dyK1IYdbMo", None, None),
    "S26_full": ("LgiefI3GNbw", None, None),
    "Z27_full": ("gfVF1LRvluY", None, None),
    "G17_2748_2758": ("REFARlys_6A", 2748, 2758),
    "G17_3156_3162": ("REFARlys_6A", 3156, 3162),
    "Q20_3378_3388": ("CTxK2tDyWkU", 3378, 3388),
    "Q20_3514_3520": ("CTxK2tDyWkU", 3514, 3520),
    "W24_25166_25178": ("jWjrdz-lLdU", 25166, 25178),
    "M25_3798_3822": ("TQiYG-tKakY", 3798, 3822),
}
def one(name):
    vid, a, b = J[name]
    if (OUT / f"{name}.mp4").exists():
        return name + " exists"
    args = ["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4", "--no-playlist", "-o", str(OUT / f"{name}.%(ext)s")]
    if a is not None:
        args += ["--download-sections", f"*{a}-{b}", "--force-keyframes-at-cuts"]
    for k in range(2):
        r = ytdlp(args + [f"https://www.youtube.com/watch?v={vid}"], timeout=900)
        if (OUT / f"{name}.mp4").exists():
            return name + " ok"
    return name + " FAIL " + r.stderr[-200:]
names = sys.argv[1:] or list(J)
with ThreadPoolExecutor(4) as ex:
    for m in ex.map(one, names):
        print(m, flush=True)
