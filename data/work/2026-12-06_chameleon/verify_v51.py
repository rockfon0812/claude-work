"""v5.1 抽格驗收：名牌揭曉前霧化／揭曉後恢復、揭曉時間不變、霧化以外的像素和 v5 相同（浮水印沒動）、「架上」字樣。
輸出到 data/work/2026-12-06_chameleon/v51_verify/。
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402

WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
OUT = WORK / "v51_verify"
OUTDIR = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋"
V5, V51 = OUTDIR / "long_v5.mp4", OUTDIR / "long.mp4"
plan = json.loads((ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json").read_text(encoding="utf-8"))[0]
timing = json.loads((WORK / "v5_freeze" / "challenge_timing.json").read_text(encoding="utf-8"))
font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 26)

# 片段起點（plan 長度累加）
offs, t = {}, 0.0
for s in plan["segments"]:
    d = float(s.get("seconds") or (s["end"] - s["start"]))
    offs[s.get("url") or s.get("image")] = offs.get(s.get("url") or s.get("image"), t)
    t += d
TOTAL = t

Q = [("Q1", "fz03", "fz03_farm_cow", (948, 334, 1082, 408)), ("Q2", "fz02", "fz02_curtain", (895, 249, 1028, 325)),
     ("Q3", "fz01", "fz01_steak", None), ("Q4", "fz04", "fz04_robot", None), ("Q5", "fz05", "fz05_cat", (895, 266, 1028, 342))]


def grab(video, t, out):
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", str(out)], check=True)
    return Image.open(out).convert("RGB")


lines = [f"plan 合計 {TOTAL:.2f}s"]
tiles = []
for q, key, name, tag in Q:
    url = next(u for u in offs if u and name in u)
    off = offs[url]
    rv = off + timing[key]["timing"]["reveal"]
    lines.append(f"{q} {name}: 片段起點 {off:.2f}s、揭曉 {rv:.2f}s（{int(rv // 60)}:{rv % 60:05.2f}）｜{url}")
    for lab, tt in (("pre_mid", rv - 1.5), ("pre_last", rv - 0.06), ("post", rv + 0.06), ("post_1s", rv + 1.0)):
        a = grab(V51, tt, OUT / f"{q}_{lab}_{tt:.2f}.png")
        if tag:
            b = grab(V5, tt, OUT / f"_v5_{q}_{lab}.png")
            A, B = np.asarray(a, dtype=np.int16), np.asarray(b, dtype=np.int16)
            m = np.zeros(A.shape[:2], bool)
            x1, y1, x2, y2 = tag
            m[y1 - 40:y2 + 40, x1 - 40:x2 + 40] = True
            out_diff = np.abs(A - B)[~m].mean()
            in_diff = np.abs(A - B)[m].mean()
            wm = np.abs(A - B)[60:200, 60:400].mean(), np.abs(A - B)[70:180, 1630:1870].mean()
            lines.append(f"   {lab} t={tt:.2f}: 名牌框內和 v5 差 {in_diff:.1f}｜框外差 {out_diff:.2f}｜"
                         f"T1 STREAM 角標差 {wm[0]:.2f}、T1 logo 差 {wm[1]:.2f}")
            crop = a.crop((x1 - 60, y1 - 40, x2 + 60, y2 + 40))
            crop = crop.resize((crop.width * 2, crop.height * 2))
            tile = Image.new("RGB", (crop.width, crop.height + 40), (20, 20, 20))
            tile.paste(crop, (0, 40))
            ImageDraw.Draw(tile).text((8, 6), f"{q} {lab} {tt:.2f}s", font=font, fill=(255, 224, 0))
            tiles.append(tile)

# 拼一張名牌對照表（每題 4 格）
if tiles:
    tw, th = max(x.width for x in tiles), max(x.height for x in tiles)
    sheet = Image.new("RGB", (tw * 4, th * (len(tiles) // 4)), (0, 0, 0))
    for i, x in enumerate(tiles):
        sheet.paste(x, ((i % 4) * tw, (i // 4) * th))
    sheet.save(OUT / "nametag_sheet.jpg", quality=90)

# 「架上」：Q3 放大框（揭曉後 1 秒）已在上面抽；an04 投票選項
an_url = next(u for u in offs if u and "an04_conclusion_vote" in u)
grab(V51, offs[an_url] + 7.0, OUT / f"an04_vote_{offs[an_url] + 7.0:.2f}.png")
lines.append(f"an04 投票：起點 {offs[an_url]:.2f}s，抽 {offs[an_url] + 7.0:.2f}s")
(OUT / "verify.txt").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
