"""為審核 Agent 抽取長片 long.mp4 每一條字幕中點的實拍驗證格（含編號、成品時間、原片時間、字幕文字），
讓審核 Agent 能 100% 逐條比對 T1 原片頭像／鏡頭與我方字幕的說話者是否一致。
"""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
PLAN = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
LONG_MP4 = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋" / "long.mp4"
OUT = ROOT / "data" / "work" / "2026-12-06_chameleon" / "review_audit"
OUT.mkdir(parents=True, exist_ok=True)

item = json.loads(PLAN.read_text(encoding="utf-8"))[0]
rows = []
off = 0.0
idx = 1
for seg_i, seg in enumerate(item["segments"]):
    s0, s1 = float(seg["start"]), float(seg["end"])
    for a, b, txt in seg.get("subs") or []:
        mid_src = (float(a) + float(b)) / 2.0
        mid_out = off + (mid_src - s0)
        rows.append({
            "idx": idx,
            "seg": seg_i,
            "src_a": float(a),
            "src_b": float(b),
            "out_t": round(mid_out, 2),
            "text": txt,
        })
        idx += 1
    off += (s1 - s0)

(OUT / "sub_index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
lines = [f"#{r['idx']:03d} | seg{r['seg']} | src {r['src_a']:6.2f}-{r['src_b']:6.2f} | out {int(r['out_t'])//60:02d}:{r['out_t']%60:05.2f} | {r['text']}" for r in rows]
(OUT / "sub_index.txt").write_text("\n".join(lines), encoding="utf-8")
print(f"TOTAL SUBS: {len(rows)}")

# Batch extract into sheets of 24 frames (4 cols x 6 rows, 480x270 each = 1920x1620, crystal clear readable avatars & KR/EN/ZH text!)
PER_SHEET = 24
COLS, TW, TH = 4, 480, 270
for sh_idx in range(0, len(rows), PER_SHEET):
    chunk = rows[sh_idx:sh_idx + PER_SHEET]
    nrows = (len(chunk) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * TW, nrows * TH), (0, 0, 0))
    draw = ImageDraw.Draw(sheet)
    for k, r in enumerate(chunk):
        tmp = OUT / f"_f{r['idx']}.jpg"
        subprocess.run([
            FFMPEG, "-y", "-v", "error", "-ss", f"{r['out_t']:.2f}", "-i", str(LONG_MP4),
            "-frames:v", "1", "-vf", f"scale={TW}:{TH}", str(tmp),
        ], check=True)
        im = Image.open(tmp)
        x, y = (k % COLS) * TW, (k // COLS) * TH
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + 170, y + 24], fill=(0, 0, 0))
        draw.text((x + 4, y + 4), f"#{r['idx']:03d} ({int(r['out_t'])//60:02d}:{int(r['out_t'])%60:02d})", fill=(255, 255, 0))
        tmp.unlink(missing_ok=True)
    sh_path = OUT / f"audit_sheet_{sh_idx // PER_SHEET + 1:02d}.jpg"
    sheet.save(sh_path, quality=88)
    print("SAVED:", sh_path.name)
