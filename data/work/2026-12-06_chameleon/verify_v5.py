"""v5 交件自查：
1) 實量原片比例：用 ffprobe 量每個片段快取／成品長度，依 plan 順序累加（含靜音 B-roll；定格另列）。
2) 5 題找人題：在成品上抽「揭曉前 0.15s」「揭曉後 0.25s」兩格，並列旁白「一」結束的時間，存 v5_verify/。
用法： python data/work/2026-12-06_chameleon/verify_v5.py
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402
from make_short import probe  # noqa: E402

WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
OUT = WORK / "v5_verify"
OUT.mkdir(exist_ok=True)
LONG = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋" / "long.mp4"
plan = json.loads((ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json").read_text(encoding="utf-8"))[0]
timing = json.loads((WORK / "v5_freeze" / "challenge_timing.json").read_text(encoding="utf-8"))

total = probe(LONG)["duration"]
plan_total = sum(float(s.get("seconds") or (s["end"] - s["start"])) for s in plan["segments"])
scale = total / plan_total
PARTS = ROOT / "data" / "work" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋"
part_d = [probe(PARTS / f"part{i}.mkv")["duration"] for i in range(len(plan["segments"]))] \
    if (PARTS / f"part{len(plan['segments']) - 1}.mkv").exists() else None
lines0 = "片段長度用實際算圖檔（part*.mkv）" if part_d else "片段長度用 plan（找不到 part*.mkv）"
cat, t, offs = {}, 0.0, []
for i, s in enumerate(plan["segments"]):
    d = part_d[i] if part_d else float(s.get("seconds") or (s["end"] - s["start"]))
    u = str(s.get("url", ""))
    k = ("問題卡" if "image" in s else "定格（T1 單格＋疊圖）" if "v5_freeze" in u else "原創動畫" if "v5_anim" in u
         else "片尾" if "bear_outro" in u else "T1 靜音 B-roll" if s.get("mute") else "T1 原聲原畫")
    cat.setdefault(k, [0, 0.0])
    cat[k][0] += 1
    cat[k][1] += d
    offs.append((t, d, u))
    t += d
lines = [f"成品實測 {total:.2f}s；plan 加總 {plan_total:.2f}s；{lines0}（加總 {t:.2f}s）"]
for k, (n, d) in cat.items():
    lines.append(f"  {k}：{n} 段 {d:.2f}s＝{d / total * 100:.1f}%")
t1 = cat.get("T1 原聲原畫", [0, 0])[1] + cat.get("T1 靜音 B-roll", [0, 0])[1]
lines.append(f"  ▶ T1 動態畫面（4b 算法，含靜音 B-roll）：{t1:.2f}s／{total:.2f}s＝{t1 / total * 100:.1f}%")
fz = cat.get("定格（T1 單格＋疊圖）", [0, 0])[1]
lines.append(f"  （若連定格也算原片：{(t1 + fz) / total * 100:.1f}%）")

font = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 30)
keys = [("fz03", "fz03_farm_cow"), ("fz02", "fz02_curtain"), ("fz01", "fz01_steak"), ("fz04", "fz04_robot"), ("fz05", "fz05_cat")]
for n, (k, stem) in enumerate(keys, 1):
    off = next(o for o, d, u in offs if stem in u)
    tm = timing[k]["timing"]
    rv, one = off + tm["reveal"], off + tm["one_end"]
    ims = []
    for label, tt in (("揭曉前 0.15s", rv - 0.15), ("揭曉後 0.25s", rv + 0.25)):
        p = OUT / f"_q{n}_{label[:3]}.png"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{tt:.3f}", "-i", str(LONG), "-frames:v", "1",
                        "-vf", "scale=960:-2", str(p)], check=True)
        im = Image.open(p).convert("RGB")
        p.unlink()
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 960, 44], fill=(0, 0, 0))
        d.text((10, 4), f"第{n}題 {label}｜成品 {tt:.2f}s", font=font, fill=(255, 255, 0))
        ims.append(im)
    sheet = Image.new("RGB", (1920, ims[0].height))
    sheet.paste(ims[0], (0, 0))
    sheet.paste(ims[1], (960, 0))
    sheet.save(OUT / f"q{n}_{stem}_reveal.jpg", quality=88)
    lines.append(f"第 {n} 題 {stem}：片段起點 {off:.2f}s｜旁白「一」念完 {one:.2f}s｜答案開口 {off + tm['ans_start']:.2f}s｜"
                 f"畫面揭曉 {rv:.2f}s（晚 {rv - one:.2f}s）")
(OUT / "verify_v5.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
