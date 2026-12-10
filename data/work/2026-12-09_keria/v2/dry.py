"""乾跑：不合成，只算每列每段長度、影片出點是否超出本機檔案。"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build as B
from make_short import probe
B.vcomp = lambda name, src, a, b, ovl, keep_audio=False: (B.CLIP / f"{name}.mp4")
B.render_bears = lambda *a, **k: None
B.NC.render_scene = lambda spec: "skip"
B.draw_cards = lambda *a, **k: None
B.PLAN = Path(__file__).resolve().parent / "dry_plan.json"
B.build("plan")
p = json.loads(B.PLAN.read_text(encoding="utf-8"))[0]
tot = real = 0
dur = {}
for s in p["segments"]:
    d = s["end"] - s["start"]; tot += d
    if "熊博士自製" not in s["credit"]:
        real += d
        src = s.get("source_ref", "")
    if "/src/" in s["url"]:
        f = B.ROOT / s["url"]
        D = dur.setdefault(f, probe(f)["duration"])
        if s["end"] > D + 0.01:
            print("超出檔尾", s["_row"], s["url"], s["end"], D)
print(f"總長 {tot:.1f}s  真實畫面 {real:.1f}s = {real / tot * 100:.1f}%")
