"""AI 場景插畫（2026-12-09；長片風格手冊 docs/longform_style.md 第五節第 2 級）

用法：
  .venv\\Scripts\\python.exe tools\\genimg.py "<畫面描述>" <輸出.png> [--aspect 16:9|9:16] [--model 模型] [--dry-run]

規則（寫死在程式裡，不要繞過）：
- 只生成「場景／氛圍」：城市、街景、網咖、場館、訓練室、夜景。不生成真人的臉、不生成假的歷史事件照片。
  描述裡出現選手名或 face/portrait 等字會直接拒絕。
- 一律插畫／電影感風格（使用者 12-09 選定），程式自動加在描述後面。
- 額度有限（使用者 12-09：「額度不多，謹慎使用」）：每天最多 DAILY_CAP 張，超過就停；同一句描述生過就直接沿用舊圖。
- 每張都記進 data/genimg/log.jsonl（描述、模型、日期、檔名），上架包據此在說明欄註明「部分場景為 AI 生成插畫」。
金鑰：.env 的 GEMINI_IMAGE_API_KEY（不印出、不寫進任何報告）。

2026-12-10 使用者：「之後讓 Muse 代替你生圖」→ 預設引擎改成 Muse（Meta Model API 的 muse-image-1.0，
金鑰 .env 的 MUSE_API_KEY）。Muse 失敗（例如帳務未開通 402，使用者說不開通付款）會自動改用本機 FLUX，並在輸出寫明。
  --engine muse（預設）｜local（本機 FLUX）｜gemini（等同舊的 --cloud）
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "genimg" / "log.jsonl"
DAILY_CAP = 12          # 只管雲端（--cloud）；本機生圖不設上限
LOCAL_MODEL = ROOT / "models" / "FLUX.1-schnell-int4-ov"
LOCAL_SIZE = {"16:9": (1344, 768), "9:16": (768, 1344), "1:1": (1024, 1024), "4:3": (1152, 864), "3:4": (864, 1152)}
FINAL_SIZE = {"16:9": (1920, 1080), "9:16": (1080, 1920)}   # 放大到成品畫布，其他比例維持生成尺寸
STYLES = {
    # 2026-12-09 晚使用者：人物介紹用擬真版（「看起來更有畫面感」）→ 預設 photo；擬真要在 Studio 勾合成內容聲明
    "photo": (" Style: cinematic photorealistic film still, natural light, shallow depth of field, subtle film grain, "
              "deep navy and warm gold color grade. Absolutely no text, no letters, no numbers, no writing on any sign, banner or screen, "
              "no logos, no flags, no emblems, no people."),
    "illust": (" Art style: flat 2D digital illustration, graphic novel look, simplified geometric shapes, visible painted brush texture, "
               "clearly hand-drawn artwork and NOT a photograph, not photorealistic, deep navy and warm gold palette with small red accents. "
               "Absolutely no text, no letters, no numbers, no writing on any sign, banner or screen, no logos, no people."),
}
STYLE = STYLES["photo"]
BANNED = re.compile(r"\b(faker|keria|zeus|oner|peyz|gumayusi|deft|ruler|faces?|portraits?|selfies?|photo of (a|the) (man|woman|player))\b", re.I)
MUSE_SIZE = {"16:9": "1792x1024", "9:16": "1024x1792", "1:1": "1024x1024", "4:3": "1792x1024", "3:4": "1024x1792"}


def key() -> str:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("GEMINI_IMAGE_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    sys.exit("找不到 .env 的 GEMINI_IMAGE_API_KEY")


def history() -> list[dict]:
    if not LOG.exists():
        return []
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def call(model: str, prompt: str, aspect: str, k: str) -> bytes:
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    urls = [  # AQ. 開頭的是 Vertex AI 快速模式金鑰；AIza 開頭的是 AI Studio 金鑰
        f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent",
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
    ]
    if not k.startswith("AQ."):
        urls.reverse()
    errs = []
    for url in urls:
        hdr = {"Content-Type": "application/json", "x-goog-api-key": k}
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), hdr), timeout=180))
        except urllib.error.HTTPError as e:
            errs.append(f"{url.split('/')[2]} {e.code} {e.read()[:300].decode(errors='ignore')}")
            if e.code == 429:   # 額度用完就不要再換端點重試，省額度
                break
            continue
        for c in r.get("candidates", []):
            for p in c.get("content", {}).get("parts", []):
                if "inlineData" in p:
                    return base64.b64decode(p["inlineData"]["data"])
        errs.append(f"{url.split('/')[2]} 沒有回傳圖片：{json.dumps(r, ensure_ascii=False)[:300]}")
        break
    sys.exit("生圖失敗：\n" + "\n".join(errs))


def muse_key() -> str | None:
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("MUSE_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    return None


def muse(prompt: str, aspect: str, out: Path) -> str | None:
    """用 Muse 生圖；成功回傳 None，失敗回傳原因（不印金鑰）。"""
    from io import BytesIO
    from PIL import Image
    k = muse_key()
    if not k:
        return "沒有 MUSE_API_KEY"
    body = {"model": "muse-image-1.0", "prompt": prompt, "size": MUSE_SIZE[aspect], "n": 1}
    req = urllib.request.Request("https://api.meta.ai/v1/images/generations", json.dumps(body).encode(),
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {k}"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=240))
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get("error", {})
            return f"HTTP {e.code} {err.get('code', '')}"
        except Exception:
            return f"HTTP {e.code}"
    except Exception as e:
        return f"連線失敗 {type(e).__name__}"
    d = (r.get("data") or [{}])[0]
    if d.get("b64_json"):
        raw = base64.b64decode(d["b64_json"])
    elif d.get("url"):
        raw = urllib.request.urlopen(d["url"], timeout=120).read()
    else:
        return "沒有回傳圖片"
    img = Image.open(BytesIO(raw)).convert("RGB")
    if aspect in FINAL_SIZE:
        fw, fh = FINAL_SIZE[aspect]   # 等比放大後置中裁切到成品畫布
        sc = max(fw / img.width, fh / img.height)
        img = img.resize((round(img.width * sc), round(img.height * sc)), Image.LANCZOS)
        x0, y0 = (img.width - fw) // 2, (img.height - fh) // 2
        img = img.crop((x0, y0, x0 + fw, y0 + fh))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return None


def local(prompt: str, aspect: str, seed: int, out: Path) -> None:
    import numpy as np
    import openvino_genai as ov_genai
    from PIL import Image
    if not (LOCAL_MODEL / "model_index.json").exists():
        sys.exit(f"本機模型不在 {LOCAL_MODEL}（還沒下載完？）")
    w, h = LOCAL_SIZE[aspect]
    pipe = ov_genai.Text2ImagePipeline(str(LOCAL_MODEL), "GPU")
    t = pipe.generate(prompt, width=w, height=h, num_inference_steps=4,
                      rng_seed=seed)
    img = Image.fromarray(np.asarray(t.data)[0])
    if aspect in FINAL_SIZE:
        img = img.resize(FINAL_SIZE[aspect], Image.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("desc")
    ap.add_argument("out")
    ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16", "1:1", "4:3", "3:4"])
    ap.add_argument("--model", default="gemini-2.5-flash-image", help="只有 --cloud 用得到")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--cloud", action="store_true", help="舊參數，等同 --engine gemini")
    ap.add_argument("--engine", default="muse", choices=["muse", "local", "gemini"])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.cloud:
        a.engine = "gemini"
    a.cloud = a.engine == "gemini"
    if BANNED.search(a.desc):
        sys.exit("拒絕：描述裡有選手名或人臉相關字。AI 只生成場景，不生成真人。")
    prompt = a.desc.strip() + STYLE
    out = Path(a.out) if Path(a.out).is_absolute() else ROOT / a.out
    hist = history()
    for h in hist:   # 同描述同比例生過就沿用
        old = ROOT / h["file"]
        if h["desc"] == a.desc.strip() and h["aspect"] == a.aspect and h.get("seed", 7) == a.seed and old.exists():
            out.parent.mkdir(parents=True, exist_ok=True)
            if old.resolve() != out.resolve():
                out.write_bytes(old.read_bytes())
            print(f"沿用舊圖（沒有花額度）：{old}")
            return
    today = dt.date.today().isoformat()
    used = sum(1 for h in hist if h["date"] == today and h.get("engine") == "cloud")
    if a.cloud and used >= DAILY_CAP:
        sys.exit(f"雲端今天已生 {used} 張，到上限 {DAILY_CAP}。要多生請先問使用者。")
    if a.dry_run:
        print(f"[dry-run] 引擎 {a.engine}；會送出：{prompt}")
        return
    t0 = dt.datetime.now()
    if a.cloud:
        img = call(a.model, prompt, a.aspect, key())
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(img)
    else:
        engine, model = "local", "FLUX.1-schnell-int4-ov"
        if a.engine == "muse":
            why = muse(prompt, a.aspect, out)
            if why is None:
                engine, model = "muse", "muse-image-1.0"
            else:
                print(f"Muse 生圖失敗（{why}），改用本機 FLUX")
        if engine == "local":
            local(prompt, a.aspect, a.seed, out)
    if a.cloud:
        engine, model = "cloud", a.model
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"date": today, "time": dt.datetime.now().strftime("%H:%M"),
                            "engine": engine, "model": model, "seed": a.seed,
                            "aspect": a.aspect, "desc": a.desc.strip(), "file": str(out.relative_to(ROOT)).replace("\\", "/")},
                           ensure_ascii=False) + "\n")
    print(f"OK [{model}] {out}（{(dt.datetime.now() - t0).total_seconds():.0f} 秒）")


if __name__ == "__main__":
    main()
