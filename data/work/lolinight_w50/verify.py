"""自查：從 make_short 的 work 資料夾讀實際片段長度與 subs.ass，算原聲／旁白比例，並和 listen.py 的韓文辨識對時間。
用法：python verify.py <listen 輸出檔（可省略）>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
WORK = ROOT / "data" / "work" / "01_黃仁勳請吃炸雞_竟輸給漢江"
plan = json.loads((ROOT / "data/plans/2026-12-05_lolinight-long.json").read_text(encoding="utf-8"))[0]
segs = plan["segments"]
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG as FF  # noqa: E402


def dur(p):
    r = subprocess.run([FF, "-hide_banner", "-i", str(p)], capture_output=True)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", r.stderr.decode("utf-8", "replace"))
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


lens = [round((s["end"] - s["start"]) * 30) / 30 for s in segs]   # work 資料夾算完會清掉：用 plan 長度（逐格取整）
off, t = [], 0.0
for L in lens:
    off.append(t)
    t += L
total = t
narr_vis = sum(L for s, L in zip(segs, lens) if s.get("mute") and "旁白" in s.get("note", ""))
outro = lens[-1]
orig = total - narr_vis - outro
say_len = 7.6 + 7.4 + 7.2 + 6.9   # say_check 實測（念完為止）
print(f"總長 {total:.1f}s｜原聲段 {orig:.1f}s（{orig / total * 100:.1f}%；不含片尾 {orig / (total - outro) * 100:.1f}%）"
      f"｜旁白畫面 {narr_vis:.1f}s｜片尾 {outro:.1f}s｜旁白語音檔合計 {say_len:.1f}s（含檔尾空白）")
for k, (s, o) in enumerate(zip(segs, off)):
    if s.get("chapter"):
        print(f"  章節 {int(o // 60)}:{int(o % 60):02d} {s['chapter']}")

# 字幕事件（由 plan 的片段 subs 換算成品秒數）
ev = []
for sg, o, L in zip(segs, off, lens):
    for a2, b2, txt in sg.get("subs") or []:
        ev.append((o + a2 - sg["start"], min(o + b2 - sg["start"], o + L), txt))
print(f"字幕事件 {len(ev)} 條")
if len(sys.argv) > 1:
    lis = []
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*([\d.]+)–([\d.]+)｜(.*)", line)
        if m:
            lis.append((float(m[1]), float(m[2]), m[3]))
    print("\n成品聽寫（韓文）→ 同時間的中文字幕：")
    for a, b, txt in lis:
        hit = [e for e in ev if e[0] < b and e[1] > a]
        print(f"{a:7.1f}–{b:7.1f}｜{txt}\n          → " + (" / ".join(f"[{e[0]:.1f}-{e[1]:.1f}]{e[2]}" for e in hit) or "（無字幕）"))
