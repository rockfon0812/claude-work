"""長片縮圖（16:9，1280x720）：熊博士自己的固定模板（2026-12-13 長片主力改版）。

用法： python tools/thumb.py <縮圖清單.json>        # 清單是 list，每項一張
      python tools/thumb.py <plan.json>             # plan 項目裡有 "thumb" 欄位時也可以直接吃

每項欄位：
  out     輸出檔（例：output/2026-12-13/longform/01_xxx/thumb_A.jpg）
  image   本機圖檔（官方照、自製卡）；或
  video + t   本機影片＋秒數（取那一格，乾淨、沒有字的畫面）
  focus   0–1 主體水平位置（預設 0.68：人物放右邊，左邊留給大字）
  focus_y 0–1（預設 0.4）、zoom ≥1（預設 1.0）
  title   "第一行|第二行"：大字，最多 2 行、每行 ≤7 個全形字最好
  key     要用「觀點金底黑字」標出的詞（必須出現在 title 裡；一張只標一個）
  sub     左下一行事實小字（≤20 字，例：「前 T1 教練親口說」）
  series  左上系列章（預設「熊博士」；例：事件整理／爭議復盤／研究筆記）
  team    右上隊名文字（例：T1、BLG；不放官方 logo）

設計規格（固定；和對標頻道「峽谷韓流」學結構、不學長相）：
  1. 主體照片放右側 55%，左側深墨藍漸層（#15171d）壓底，讓大字讀得清楚；
  2. 大字：Noto Sans TC Black，白字＋黑粗描邊；key 詞用觀點金 #f2b134 底、黑字（頻道識別色）；
  3. 左上：紅筆紅 #d7263d 圓角章「熊博士｜系列名」；右上：隊名白字；
  4. 左下：sub 事實小字，白字＋半透明黑底；
  5. 不用《》書名號、不放英文副標、不放官方 logo（避免和對標頻道撞臉、避免商標問題）。
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
W, H = 1280, 720
INK = (21, 23, 29)
GOLD = (242, 177, 52)
RED = (215, 38, 61)


def font(size: int, weight: str = "Black") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def load_bg(item: dict) -> Image.Image:
    if item.get("image"):
        p = Path(item["image"]);  p = p if p.is_absolute() else ROOT / p
        return Image.open(p).convert("RGB")
    v = Path(item["video"]);  v = v if v.is_absolute() else ROOT / v
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "f.png"
        subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-ss", str(item.get("t", 0)), "-i", str(v),
                        "-frames:v", "1", str(png)], check=True)
        return Image.open(png).convert("RGB")


def cover_crop(img: Image.Image, fx: float, fy: float, zoom: float) -> Image.Image:
    s = max(W / img.width, H / img.height) * zoom
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x = int(min(max(img.width * fx - W * 0.68, 0), img.width - W))   # 主體落在畫面右側 68% 處
    y = int(min(max(img.height * fy - H * 0.45, 0), img.height - H))
    return img.crop((x, y, x + W, y + H))


def text_w(d: ImageDraw.ImageDraw, s: str, f) -> int:
    b = d.textbbox((0, 0), s, font=f, stroke_width=0)
    return b[2] - b[0]


def draw(item: dict) -> Path:
    img = cover_crop(load_bg(item), float(item.get("focus", 0.68)), float(item.get("focus_y", 0.4)),
                     float(item.get("zoom", 1.0)))
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.12)).enhance(1.08)
    img = img.filter(ImageFilter.UnsharpMask(radius=2, percent=60))
    # 左側漸層壓底
    grad = Image.new("L", (W, H))
    gd = ImageDraw.Draw(grad)
    for x in range(W):
        a = 235 if x < W * 0.30 else max(0, int(235 * (1 - (x - W * 0.30) / (W * 0.32))))
        gd.line([(x, 0), (x, H)], fill=a)
    img = Image.composite(Image.new("RGB", (W, H), INK), img, grad)
    d = ImageDraw.Draw(img)

    # 大字
    lines = [s for s in str(item.get("title", "")).split("|") if s][:2]
    key = item.get("key") or ""
    maxw = int(W * 0.56)
    size = 150
    while size > 60 and any(text_w(d, s, font(size)) > maxw for s in lines):
        size -= 4
    f = font(size)
    lh = int(size * 1.18)
    top = int(H * 0.50 - lh * len(lines) / 2)
    x0 = int(W * 0.05)
    for k, s in enumerate(lines):
        y = top + k * lh
        if key and key in s:
            pre, post = s.split(key, 1)
            x = x0
            if pre:
                d.text((x, y), pre, font=f, fill="white", stroke_width=10, stroke_fill="black");  x += text_w(d, pre, f)
            kw = text_w(d, key, f)
            d.rounded_rectangle([x - 8, y + int(size * 0.10), x + kw + 8, y + int(size * 1.16)], radius=14, fill=GOLD)
            d.text((x, y), key, font=f, fill=INK);  x += kw
            if post:
                d.text((x, y), post, font=f, fill="white", stroke_width=10, stroke_fill="black")
        else:
            d.text((x0, y), s, font=f, fill="white", stroke_width=10, stroke_fill="black")

    # 左上系列章
    series = item.get("series") or ""
    tag = "熊博士" + (f"｜{series}" if series else "")
    tf = font(38)
    tw = text_w(d, tag, tf)
    d.rounded_rectangle([x0, 34, x0 + tw + 36, 34 + 62], radius=16, fill=RED)
    d.text((x0 + 18, 38), tag, font=tf, fill="white")
    # 右上隊名
    if item.get("team"):
        nf = font(54)
        t = str(item["team"])
        d.text((W - 40 - text_w(d, t, nf), 30), t, font=nf, fill="white", stroke_width=6, stroke_fill="black")
    # 左下事實小字
    if item.get("sub"):
        sf = font(40, "Bold")
        s = str(item["sub"])
        sw = text_w(d, s, sf)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([x0 - 6, H - 112, x0 + sw + 24, H - 44], radius=12, fill=(0, 0, 0, 170))
        img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
        ImageDraw.Draw(img).text((x0 + 9, H - 108), s, font=sf, fill="white")

    out = Path(item["out"]);  out = out if out.is_absolute() else ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=92)
    return out


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__);  sys.exit(1)
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    items = []
    for it in (data if isinstance(data, list) else [data]):
        if "thumb" in it:
            th = it["thumb"];  items += th if isinstance(th, list) else [th]
        elif "out" in it:
            items.append(it)
    for it in items:
        print("[完成]", draw(it))


if __name__ == "__main__":
    main()
