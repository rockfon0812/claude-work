"""批次生場景圖：genimg_batch.py <清單.json> <輸出資料夾>（清單是 [[代號, 英文描述], ...]）。
一次載入模型連續生，比逐張叫 genimg.py 快；每張照樣寫進 data/genimg/log.jsonl，描述規則同 genimg.py。"""
import json, sys, datetime as dt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import genimg as g
import numpy as np, openvino_genai as ov_genai
from PIL import Image

items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
outdir = Path(sys.argv[2]); outdir.mkdir(parents=True, exist_ok=True)
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
style = g.STYLES[sys.argv[4]] if len(sys.argv) > 4 else g.STYLE   # photo（預設）／illust
pipe = None
for code, desc in items:
    if g.BANNED.search(desc):
        print("拒絕", code); continue
    out = outdir / f"{code}.png"
    if out.exists():
        print("已有", out); continue
    if pipe is None:
        pipe = ov_genai.Text2ImagePipeline(str(g.LOCAL_MODEL), "GPU")
    t0 = dt.datetime.now()
    w, h = g.LOCAL_SIZE["16:9"]
    t = pipe.generate(desc + style, width=w, height=h, num_inference_steps=4, rng_seed=seed)
    Image.fromarray(np.asarray(t.data)[0]).resize(g.FINAL_SIZE["16:9"], Image.LANCZOS).save(out)
    g.LOG.parent.mkdir(parents=True, exist_ok=True)
    with g.LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"date": dt.date.today().isoformat(), "time": dt.datetime.now().strftime("%H:%M"), "engine": "local",
                            "model": "FLUX.1-schnell-int4-ov", "seed": seed, "aspect": "16:9", "desc": desc,
                            "file": str(out.resolve().relative_to(g.ROOT)).replace("\\", "/")}, ensure_ascii=False) + "\n")
    print(f"OK {code} {(dt.datetime.now()-t0).total_seconds():.0f}s", flush=True)
