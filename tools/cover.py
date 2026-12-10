"""Shorts 封面（cover.jpg，同時覆蓋 preview.jpg）：認真設計，不是隨手截圖。

使用者 2026-12-01：「以後SHORTS的Preview也要認真做 不要隨便截圖」。
make_short.py 每剪完一支直式影片會自動呼叫；也可單獨重做（不必重算影片）：
  python tools/cover.py data/plans/<日期>_<代號>.json [--only 1,2]

plan 項目可寫 "cover"（強烈建議每支都寫，挑最有張力的一格）：
  "cover": {
    "url": 原片網址（預設：seg 指定那段、否則第一個影片片段的網址）,
    "t":   原片秒數（表情最誇張、舉盃、關鍵物件清楚的那一格；先用 peek.py 親眼挑）,
    "seg": 第幾段（1 起算；沒寫 t 時就在這段裡自動挑最清楚的一格）,
    "image": 本機圖檔（取代 url／t，例如自製卡或官方圖）,
    "text": "大字|第二行"（預設用 title；每行 ≤7 個全形字最好，第二行用強調色）,
    "tag":  "左上小標（例：官方／獨家／下集）", "tag_color": official／report／rumor／RRGGBB,
    "focus": 0–1 水平取景中心（人物在右就 0.65）, "focus_y": 0–1, "zoom": ≥1 再放大,
    "fit": true（廣角／有字的畫面：整張橫圖放中間、上下霧化，不裁左右）,
    "lift": 0–0.35（臉佔滿畫面、大字壓到嘴巴時，整張往上推這個比例，下方霧化補滿）,
    "cover_subs": 0–0.35（把原片底部這個比例霧化，遮原片字幕）
  }
沒寫 cover 時：在前兩個影片片段各取 6 格，挑最清楚、亮度適中、色彩飽和的一格；文字用 title。

設計規格（固定，所有部門照用）：
  1. 9:16 取景（人物／主體放在上半到中段），銳化＋對比＋飽和微調；
  2. 暗角＋下方漸層，讓大字壓得住；
  3. 大字：Noto Sans TC Black，白字＋強調色第二行，黑粗描邊＋陰影，放在畫面 0.50–0.76 高度、左右留 8%
     （避開 Shorts 底部標題列與右側按鈕）；字級依最長一行自動放到最大（上限 200px）；
  4. 左上標籤（消息等級／上下集）；
  5. 不放原片字幕、不放我們的字幕條、不放出處小字（出處在說明欄）。
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageStat

from common import DATA, ROOT, ffmpeg, load_config, read_json

W, H = 1080, 1920
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
LEVEL = {"official": (0, 200, 83), "report": (255, 214, 0), "rumor": (255, 77, 77), "none": (138, 148, 166)}


def _font(size: int, weight: str = "Black") -> ImageFont.FreeTypeFont:
    path = FONT if FONT.exists() else Path(load_config()["font_bold"])
    f = ImageFont.truetype(str(path), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def _color(c, default=(255, 224, 0)) -> tuple:
    if not c:
        return default
    c = str(c)
    if c in LEVEL:
        return LEVEL[c]
    c = c.replace("0x", "").lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) if re.fullmatch(r"[0-9A-Fa-f]{6}", c) else default


def _frames(url: str, t0: float, t1: float, work: Path, n: int) -> list[tuple[float, Image.Image]]:
    """下載原片 [t0, t1]，平均取 n 格（原解析度，乾淨、沒有我們的字）。"""
    from make_short import download
    src = download(url, work, (max(0.0, t0), t1), name=f"cov{abs(hash((url, t0))) % 10**6}")
    out = []
    span = max(0.2, t1 - max(0.0, t0))
    for k in range(n):
        off = span * (k + 0.5) / n
        png = work / f"cf_{k}.png"
        ffmpeg(["-ss", f"{off:.2f}", "-i", str(src), "-frames:v", "1", str(png)])
        if png.exists():
            out.append((max(0.0, t0) + off, Image.open(png).convert("RGB")))
    return out


def _score(img: Image.Image) -> float:
    small = img.resize((320, int(320 * img.height / img.width)))
    gray = small.convert("L")
    sharp = ImageStat.Stat(gray.filter(ImageFilter.FIND_EDGES)).var[0] ** 0.5
    bright = ImageStat.Stat(gray).mean[0]
    sat = ImageStat.Stat(small.convert("HSV").split()[1]).mean[0]
    return sharp * max(0.1, 1 - abs(bright - 125) / 160) * (0.6 + sat / 255)


def _pick(item: dict, segs: list[dict], work: Path) -> tuple[Image.Image, dict]:
    cv = dict(item.get("cover") or {})
    if cv.get("image"):
        p = Path(cv["image"]) if Path(cv["image"]).is_absolute() else ROOT / cv["image"]
        return Image.open(p).convert("RGB"), cv
    vids = [s for s in segs if not s.get("image")]
    if cv.get("seg"):
        k = int(cv["seg"]) - 1
        if 0 <= k < len(segs) and not segs[k].get("image"):
            vids = [segs[k]]
    if cv.get("t") is not None:
        seg = vids[0] if vids else {}
        url = cv.get("url") or seg.get("url") or item["url"]
        t = float(cv["t"])
        fr = _frames(url, t - 0.3, t + 0.9, work, 3)
        if not fr:
            raise RuntimeError(f"抓不到封面畫面：{url} @ {t}")
        img = max(fr, key=lambda x: _score(x[1]))[1]
        for f in ("focus", "focus_y", "cover_subs"):
            if cv.get(f) is None and seg.get(f) is not None:
                cv[f] = seg[f]
        return img, cv
    best = None
    for seg in vids[:2]:
        url = seg.get("url") or item["url"]
        s0, s1 = float(seg["start"]), float(seg["end"])
        if s1 - s0 > 8:   # 長片段只看中間 8 秒，下載快
            mid = (s0 + s1) / 2
            s0, s1 = mid - 4, mid + 4
        for t, img in _frames(url, s0, s1, work, 6):
            sc = _score(img)
            if best is None or sc > best[0]:
                best = (sc, img, seg)
    if not best:
        raise RuntimeError("沒有可用的影片片段可挑封面")
    for f in ("focus", "focus_y", "cover_subs"):
        if cv.get(f) is None and best[2].get(f) is not None:
            cv[f] = best[2][f]
    return best[1], cv


def _compose(img: Image.Image, cv: dict, text: str, accent: tuple) -> Image.Image:
    cs = float(cv.get("cover_subs") or 0)
    if cs > 0:   # 遮原片底部字幕
        band = img.crop((0, int(img.height * (1 - cs)), img.width, img.height)).filter(ImageFilter.GaussianBlur(28))
        img.paste(band, (0, int(img.height * (1 - cs))))
    if cv.get("fit"):
        bg = img.resize((int(H * img.width / img.height), H)).filter(ImageFilter.GaussianBlur(40))
        x0 = (bg.width - W) // 2
        canvas = ImageEnhance.Brightness(bg.crop((x0, 0, x0 + W, H))).enhance(0.55)
        fg = img.resize((W, int(W * img.height / img.width)), Image.LANCZOS)
        canvas.paste(fg, (0, int(H * 0.30 - fg.height / 2)))
    else:
        zoom = max(1.0, float(cv.get("zoom") or 1.0))
        ch = img.height / zoom
        cw = ch * W / H
        if cw > img.width:   # 原圖比 9:16 還窄（直式原片）
            cw = img.width / zoom
            ch = cw * H / W
        fx, fy = float(cv.get("focus", 0.5)), float(cv.get("focus_y", 0.5))
        x0 = min(max(0, fx * img.width - cw / 2), img.width - cw)
        y0 = min(max(0, fy * img.height - ch / 2), img.height - ch)
        canvas = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
        lift = min(0.35, max(0.0, float(cv.get("lift") or 0)))
        if lift:   # 臉太大／被大字壓到：整張往上推，下方用同一張霧化補滿
            fill = ImageEnhance.Brightness(canvas.filter(ImageFilter.GaussianBlur(45))).enhance(0.5)
            dy = int(H * lift)
            mask = Image.new("L", (W, H), 255)
            md = ImageDraw.Draw(mask)
            fade = int(H * 0.16)   # 接縫淡出，不留硬邊
            for y in range(H - fade, H):
                md.line([(0, y), (W, y)], fill=int(255 * (H - y) / fade))
            fill.paste(canvas, (0, -dy), mask)
            canvas = fill
    canvas = canvas.filter(ImageFilter.UnsharpMask(radius=2, percent=110, threshold=2))
    canvas = ImageEnhance.Contrast(canvas).enhance(1.12)
    canvas = ImageEnhance.Color(canvas).enhance(1.12)

    # 暗角＋下方漸層
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    for y in range(H):
        t = max(0.0, (y / H - 0.42) / 0.58)
        sd.line([(0, y), (W, y)], fill=int(225 * t ** 1.4))
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-260, -200, W + 260, H + 160], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(170))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    canvas = Image.composite(black, canvas, shade)
    canvas = Image.composite(canvas, black, vig)

    # 大字
    lines = [s.strip() for s in text.replace("｜", "|").split("|") if s.strip()][:3]
    maxw = W * 0.84
    size = 200
    while size > 70:
        f = _font(size)
        if all(f.getlength(s) <= maxw for s in lines):
            break
        size -= 6
    f = _font(size)
    lh = int(size * 1.18)
    bottom = int(H * 0.76)
    top = bottom - lh * len(lines)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    for k, s in enumerate(lines):
        x = (W - f.getlength(s)) / 2
        sdraw.text((x + 10, top + k * lh + 14), s, font=f, fill=(0, 0, 0, 220))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(12))).convert("RGB")
    d = ImageDraw.Draw(canvas)
    stroke = max(6, size // 14)
    for k, s in enumerate(lines):
        x = (W - f.getlength(s)) / 2
        col = accent if (k == len(lines) - 1 and len(lines) > 1) else (255, 255, 255)
        d.text((x, top + k * lh), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))

    # 左上標籤
    if cv.get("tag"):
        tf = _font(64)
        tag = str(cv["tag"])
        tc = _color(cv.get("tag_color"), LEVEL["report"])
        tw = tf.getlength(tag)
        x, y = 64, int(H * 0.11)
        d.rounded_rectangle([x, y, x + tw + 56, y + 100], radius=18, fill=tc)
        dark = sum(tc) > 400
        d.text((x + 28, y + 12), tag, font=tf, fill=(0, 0, 0) if dark else (255, 255, 255))
    return canvas


def build_cover(item: dict, segs: list[dict], out_dir: Path, look: dict | None, work: Path) -> Path:
    work.mkdir(parents=True, exist_ok=True)
    img, cv = _pick(item, segs, work)
    text = cv.get("text") or item.get("title") or ""
    accent = _color((look or {}).get("title_accent"), (255, 224, 0))
    if accent == (255, 255, 255):
        accent = (255, 224, 0)
    out = _compose(img, cv, text, accent)
    cover = out_dir / "cover.jpg"
    out.save(cover, quality=95)
    shutil.copyfile(cover, out_dir / "preview.jpg")   # 舊的「第 2 秒截圖」一律被設計封面取代
    return cover


def main() -> None:
    from make_short import OUTPUT as OUT, TODAY, segments_of, settings, slug
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--only")
    args = ap.parse_args()
    items = read_json(Path(args.plan), None)
    cfg = load_config()
    only = {int(x) for x in args.only.split(",")} if args.only else None
    m = re.match(r"(\d{4}-\d{2}-\d{2})", Path(args.plan).name)
    day_dir = OUT / (m[1] if m else TODAY)
    for i, item in enumerate(items, 1):
        if only and i not in only:
            continue
        name = f"{i:02d}_{slug(item['title'])}"
        out_dir = (day_dir / item["style"] / name) if item.get("style") else (day_dir / name)
        if not out_dir.exists():
            print(f"[略過] 找不到成品資料夾：{out_dir}")
            continue
        work = DATA / "work" / f"cover_{name}"
        try:
            st = settings(item, cfg)
            p = build_cover(item, segments_of(item), out_dir, st["look"], work)
            print(f"[封面] {p}")
        except Exception as e:
            print(f"[封面失敗] {name}：{e}", file=sys.stderr)
        finally:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
