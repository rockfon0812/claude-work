"""v6.1 交件：抽 Q5 揭曉格、Q5 第二特寫、破功格、Q3 揭曉格；更新 user_check.jpg 第 5 題右圖。
用法： python data/work/2026-12-06_chameleon/post_v61.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402

WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
VER = WORK / "v6_verify"
LONG = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋" / "long.mp4"
plan = json.loads((ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json").read_text(encoding="utf-8"))[0]
timing = json.loads((WORK / "v6_freeze" / "challenge_timing.json").read_text(encoding="utf-8"))

offs, t = {}, 0.0
for s in plan["segments"]:
    d = float(s.get("seconds") or (s["end"] - s["start"]))
    u = str(s.get("url") or s.get("image"))
    offs.setdefault(Path(u).stem, t)
    t += d


def grab(tt, name):
    p = VER / name
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", str(LONG), "-frames:v", "1", str(p)], check=True)
    print(f"{name}：成品 {tt:.2f}s")
    return p


r5 = offs["fz05_meat_sign"] + timing["fz05"]["timing"]["reveal"]
r3 = offs["fz01_beef"] + timing["fz01"]["timing"]["reveal"]
q5a = grab(r5 + 1.2, "v61_q5_reveal.png")
grab(r5 + 2.3 + 1.2, "v61_q5_closeup2.png")
grab(offs["fz06_paint_peel"] + 1.5, "v61_peel.png")
grab(offs["fz06_paint_peel"] + 3.3 + 1.2, "v61_peel_closeup2.png")
grab(r3 + 1.2, "v61_q3_reveal.png")

# user_check.jpg：第 5 題那一列右圖（x 1210–2380、y 3241–3900）換成新成品格
uc = VER / "user_check.jpg"
bak = VER / "user_check_v6.0.jpg"
if not bak.exists():
    shutil.copy2(uc, bak)
im = Image.open(bak).convert("RGB")
new = Image.open(q5a).convert("RGB").resize((1171, 660), Image.Resampling.LANCZOS)
im.paste(new, (1210, 3241))
d = ImageDraw.Draw(im)
d.rectangle([0, 3902, 2400, 3956], fill=(18, 17, 22))
font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 30)
d.text((24, 3910), f"v6.1 已改（右圖＝新成品 {r5 + 1.2:.2f}s）：框 (852,218)-(1080,678) 含上方貓臉（頭）＋「肉」字（身體）一整條；"
       "字卡「貓臉＋『肉』字，一整條都是他」", font=font, fill=(255, 224, 0))
im.save(uc, quality=90)
print("user_check.jpg 已更新（舊版 user_check_v6.0.jpg）")
