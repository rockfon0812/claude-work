"""動態字卡（2026-12-13，學習對標頻道峽谷韓流的畫面語言）：產出 1920x1080 的 MP4，plan 直接當片段用。

風格（全部固定，換內容不換樣式）：
- 底：深藍黑漸層＋右上金色光暈（bg "glow"）；或素材畫面霧化壓暗（bg {"video":…}／{"image":…}）；
  或素材原畫面＋左側壓暗漸層，文字疊在暗處（bg {"video":…, "plain": true}）。
- 字：金色小標（kicker）→ 白色大標（headline）→ 金色副標（sub），左對齊、大量留白。
- 動態：每個元素依 at 秒「淡入＋上移 14px」，最後 0.3 秒全部淡出；畫面本身不推不晃。

用法： python tools/mograph.py <清單.json> [--only 名稱]
清單每一項：
  out      輸出檔（例 data/mograph/2026-12-13_t1week/m01_hook.mp4）
  seconds  長度（秒）
  bg       "glow"（預設）
           {"video": 本機影片, "start": 秒, "blur": 22, "dim": 0.5}       霧化壓暗的動態背景
           {"image": 圖檔, "blur": 22, "dim": 0.5}                        霧化壓暗的靜態背景
           {"video": 本機影片, "start": 秒, "plain": true, "shade": 0.75, "audio": true}
               原畫面＋左側壓暗（shade 0–1），文字疊在左邊；audio true 會保留這段原音
  elements 依序畫上去的元素（at＝出現秒數；x、y 可覆寫位置，單位像素）：
    {"type": "kicker",   "text": "12.12 · INTEX 大阪"}                    金色小字
    {"type": "headline", "text": "新 T1|首次同台"}                         白色粗大標，| 換行
    {"type": "sub",      "text": "五人全員到齊"}                            金色副標（自動排在大標下面）
    {"type": "chips",    "label": "這次見面會", "items": ["大阪", "五人", "首秀"], "gap": 0.35}
                                                                           金底關鍵詞方塊，一個一個跳出
    {"type": "chapter",  "num": 1, "title": "大阪首秀"}                    CHAPTER 章節卡（置中）
    {"type": "doc",      "meta": "OSAKA · 12.12", "text": "原文……", "w": 820}
                                                                           白色紙卡（原文引言），放左邊；搭配 x=1010 的 kicker／headline
    {"type": "flow",     "title": "48 小時時間線", "items": [["12/11", "船長 Faker"], ["12/12", "大阪 Day1"]], "hot": 1, "gap": 0.3}
                                                                           流程框＋箭頭，hot 那格金框
    {"type": "photo",    "image": 圖檔 或 {"video": 影片, "t": 秒}, "box": [x, y, w, h]}
                                                                           圓角照片（裁滿）
    {"type": "text",     "text": "…", "x": 96, "y": 900, "size": 40, "color": "white|gold|red|RRGGBB", "weight": "Bold", "align": "left|center"}
  layout   "left"（預設，文字從 x=96 起）／"right"（文字從 x=1010 起，左邊留給 doc／photo）
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
W, H = 1920, 1080
NAVY_TOP, NAVY_BOT = (17, 19, 27), (12, 13, 19)
GOLD = (226, 176, 74)
WHITE = (242, 242, 242)
RED = (215, 38, 61)
INK = (22, 19, 12)
COLORS = {"white": WHITE, "gold": GOLD, "red": RED, "ink": INK}
FADE = 0.35      # 元素淡入秒數
RISE = 14        # 淡入時上移的像素
OUT = 0.3        # 結尾淡出秒數


def font(size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def has_hangul(text: str) -> bool:
    return any("\uac00" <= ch <= "\ud7af" or "\u1100" <= ch <= "\u11ff" for ch in str(text))


def fontx(text: str, size: int, weight: str = "Bold") -> ImageFont.FreeTypeFont:
    """有韓文就換 Malgun Gothic（Noto Sans TC 沒有韓文字形，會變方塊）。"""
    if has_hangul(text):
        bold = weight in ("Bold", "Black", "ExtraBold", "SemiBold")
        return ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf" if bold else "C:/Windows/Fonts/malgun.ttf", size)
    return font(size, weight)


def color(c) -> tuple:
    if isinstance(c, (list, tuple)):
        return tuple(c)
    c = str(c or "white")
    if c in COLORS:
        return COLORS[c]
    c = c.lstrip("#").removeprefix("0x")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def ffmpeg_exe() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def path(p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else ROOT / q


def canvas() -> Image.Image:
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def shadow_text(img: Image.Image, xy, text: str, f, fill, anchor="la", spacing=0, blur=6, alpha=150):
    """柔和陰影的字（疊在畫面上也讀得清楚）。spacing＝字距（像素），用於 CHAPTER 這類英文小標。"""
    layer = canvas()
    d = ImageDraw.Draw(layer)
    if spacing:
        draw_spaced(d, xy, text, f, (0, 0, 0, alpha), anchor, spacing)
    else:
        d.text(xy, text, font=f, fill=(0, 0, 0, alpha), anchor=anchor)
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer, (0, 3))
    d = ImageDraw.Draw(img)
    if spacing:
        draw_spaced(d, xy, text, f, fill, anchor, spacing)
    else:
        d.text(xy, text, font=f, fill=fill, anchor=anchor)


def draw_spaced(d, xy, text, f, fill, anchor, spacing):
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x, y = xy
    if anchor.startswith("m"):
        x -= total / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor="l" + anchor[1])
        x += w + spacing


def wrap(d, text: str, f, width: int) -> list[str]:
    out = []
    for para in str(text).split("|"):
        # 有空格（韓文、英文）就以詞為單位換行；中文以字為單位
        units = [u + " " for u in para.split(" ")] if (" " in para and not any("\u4e00" <= c <= "\u9fff" for c in para)) else list(para)
        line = ""
        for u in units:
            if d.textlength((line + u).rstrip(), font=f) > width and line:
                out.append(line.rstrip())
                line = u
            else:
                line += u
        out.append(line.rstrip())
    return out


def rounded(img: Image.Image, box, r, fill, outline=None, width=0):
    ImageDraw.Draw(img).rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def frame_from(spec, tmp: Path) -> Image.Image:
    if isinstance(spec, dict) and spec.get("video"):
        out = tmp / f"f{abs(hash(json.dumps(spec)))}.png"
        subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-ss", str(spec.get("t", 0)), "-i", str(path(spec["video"])),
                        "-frames:v", "1", str(out)], check=True)
        return Image.open(out).convert("RGB")
    return Image.open(path(spec)).convert("RGB")


def cover_fit(im: Image.Image, w: int, h: int, focus: float = 0.5) -> Image.Image:
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = int((im.width - w) * focus)
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


# ---------- 背景 ----------

def glow_png(out: Path):
    """深藍黑漸層＋金色光暈（對標頻道的固定底）。"""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * k) for a, b in zip(NAVY_TOP, NAVY_BOT)))
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((int(W * 0.30), int(H * 0.02), int(W * 0.86), int(H * 0.72)), fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(170))
    gold = Image.new("RGB", (W, H), (150, 110, 30))
    img = Image.composite(gold, img, glow.point(lambda v: int(v * 0.55)))
    noise = Image.effect_noise((W, H), 10).convert("RGB")      # 加細微雜訊，消除光暈的一圈圈色階
    img = Image.blend(img, noise, 0.035)
    img.save(out)


def shade_png(out: Path, strength: float):
    """左側壓暗漸層：文字疊在素材畫面上時用。"""
    a = Image.new("L", (W, 1))
    for x in range(W):
        k = max(0.0, 1 - x / (W * 0.62))
        a.putpixel((x, 0), int(255 * strength * (k ** 1.4)))
    a = a.resize((W, H))
    img = Image.new("RGBA", (W, H), (8, 9, 14, 0))
    img.putalpha(a)
    img.save(out)


# ---------- 元素 ----------

def render_elements(clip: dict, tmp: Path) -> list[tuple[Path, float]]:
    """每個元素畫成一張全畫面透明 PNG，回傳 [(png, 出現秒數)]。"""
    left = 1010 if clip.get("layout") == "right" else 96
    out, cursor_y, t_auto = [], None, 0.0
    probe = ImageDraw.Draw(canvas())
    for i, el in enumerate(clip.get("elements", [])):
        typ = el["type"]
        at = float(el.get("at", t_auto))
        x = int(el.get("x", left))

        def save(img, when=at, tag=""):
            p = tmp / f"e{i:02d}{tag}.png"
            img.save(p)
            out.append((p, when))

        if typ == "kicker":
            img = canvas()
            y = int(el.get("y", 170))
            shadow_text(img, (x, y), el["text"], font(32, "Bold"), GOLD + (255,))
            save(img)
            cursor_y = y + 54
        elif typ == "headline":
            img = canvas()
            size = int(el.get("size", 96))
            f = fontx(el["text"], size, "Black")
            y = int(el.get("y", cursor_y if cursor_y else 220))
            lines = str(el["text"]).split("|")
            for k, line in enumerate(lines):
                shadow_text(img, (x, y + k * int(size * 1.18)), line, f, color(el.get("color", "white")) + (255,))
            save(img)
            cursor_y = y + len(lines) * int(size * 1.18) + 10
        elif typ == "sub":
            img = canvas()
            size = int(el.get("size", 50))
            y = int(el.get("y", cursor_y if cursor_y else 460))
            for k, line in enumerate(str(el["text"]).split("|")):
                shadow_text(img, (x, y + k * int(size * 1.3)), line, font(size, "Bold"), color(el.get("color", "gold")) + (255,))
            save(img)
            cursor_y = y + int(size * 1.4)
        elif typ == "chips":
            gap = float(el.get("gap", 0.35))
            cy = int(el.get("y", 470))
            f = font(int(el.get("size", 84)), "Black")
            pad, sp, ch_h = 34, 26, int(el.get("size", 84)) + 52
            widths = [probe.textlength(s, font=f) + pad * 2 for s in el["items"]]
            total = sum(widths) + sp * (len(widths) - 1)
            cx = int(el.get("x", (W - total) / 2)) if el.get("align") != "left" else left
            if el.get("label"):
                img = canvas()
                lf = font(30, "Bold")
                lw = probe.textlength(el["label"], font=lf)
                lx, ly = int(W / 2 - lw / 2) if el.get("align") != "left" else left, cy - 110
                rounded(img, (lx - 18, ly - 8, lx + lw + 16, ly + 46), 4, (20, 22, 30, 230))
                ImageDraw.Draw(img).rectangle((lx - 18, ly - 14, lx - 12, ly + 52), fill=RED + (255,))
                ImageDraw.Draw(img).text((lx, ly + 19), el["label"], font=lf, fill=WHITE + (255,), anchor="lm")
                save(img, at, "L")
            xx = cx
            for k, (s, w) in enumerate(zip(el["items"], widths)):
                img = canvas()
                sh = canvas()
                rounded(sh, (xx, cy + 6, xx + w, cy + ch_h + 6), 10, (0, 0, 0, 140))
                img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
                hot = el.get("hot")
                fill = GOLD if hot is None or k in (hot if isinstance(hot, list) else [hot]) else (150, 122, 62)
                rounded(img, (xx, cy, xx + w, cy + ch_h), 10, fill + (255,))
                ImageDraw.Draw(img).text((xx + w / 2, cy + ch_h / 2 + 2), s, font=f, fill=INK + (255,), anchor="mm")
                save(img, at + k * gap, f"c{k}")
                xx += w + sp
            t_auto = at + len(el["items"]) * gap
            continue
        elif typ == "chapter":
            img = canvas()
            y = int(el.get("y", 470))
            shadow_text(img, (W / 2, y), f"CHAPTER {el.get('num', 1)}", font(32, "Bold"), GOLD + (255,), anchor="mm", spacing=6)
            save(img, at, "a")
            img = canvas()
            shadow_text(img, (W / 2, y + 90), el["title"], font(int(el.get("size", 100)), "Black"), WHITE + (255,), anchor="mm")
            save(img, at + 0.3, "b")
            t_auto = at + 0.6
            continue
        elif typ == "doc":
            img = canvas()
            w = int(el.get("w", 820))
            y = int(el.get("y", 210))
            bf = fontx(el["text"], int(el.get("size", 34)), "Medium")
            lines = wrap(probe, el["text"], bf, w - 96)
            lh = int(int(el.get("size", 34)) * 1.55)
            h = 120 + lh * len(lines) + 40
            sh = canvas()
            rounded(sh, (x, y + 10, x + w, y + h + 10), 18, (0, 0, 0, 170))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
            rounded(img, (x, y, x + w, y + h), 18, (246, 245, 241, 255))
            d = ImageDraw.Draw(img)
            d.text((x + 48, y + 52), el.get("meta", ""), font=fontx(el.get("meta", ""), 24, "Bold"), fill=(120, 120, 128, 255), anchor="lm")
            for k, line in enumerate(lines):
                d.text((x + 48, y + 110 + k * lh), line, font=bf, fill=(32, 32, 36, 255))
            save(img)
        elif typ == "flow":
            gap = float(el.get("gap", 0.3))
            items = el["items"]
            bw, bh, sp = int(el.get("w", 330)), int(el.get("h", 230)), 74
            total = bw * len(items) + sp * (len(items) - 1)
            x0, y0 = int((W - total) / 2), int(el.get("y", 400))
            if el.get("title"):
                img = canvas()
                shadow_text(img, (W / 2, y0 - 90), el["title"], font(46, "Bold"), GOLD + (255,), anchor="mm")
                save(img, at, "T")
            hot = el.get("hot", -1)
            hot = hot if isinstance(hot, list) else [hot]
            for k, it in enumerate(items):
                img = canvas()
                bx = x0 + k * (bw + sp)
                is_hot = k in hot
                rounded(img, (bx, y0, bx + bw, y0 + bh), 14, (16, 18, 26, 205),
                        outline=(GOLD + (255,)) if is_hot else (255, 255, 255, 70), width=3 if is_hot else 2)
                d = ImageDraw.Draw(img)
                d.text((bx + bw / 2, y0 + 50), str(it[0]), font=font(28, "Bold"), fill=(200, 200, 206, 255), anchor="mm")
                mf = font(int(el.get("size", 60)), "Black")
                main = str(it[1])
                while probe.textlength(main, font=mf) > bw - 30 and mf.size > 34:
                    mf = font(mf.size - 4, "Black")
                d.text((bx + bw / 2, y0 + bh / 2 + 18), main, font=mf, fill=(GOLD if is_hot else WHITE) + (255,), anchor="mm")
                if len(it) > 2:
                    d.text((bx + bw / 2, y0 + bh - 36), str(it[2]), font=font(26, "Bold"), fill=(200, 200, 206, 255), anchor="mm")
                if k:
                    d.text((bx - sp / 2, y0 + bh / 2), "›", font=font(64, "Bold"), fill=(255, 255, 255, 150), anchor="mm")
                save(img, at + k * gap, f"b{k}")
            t_auto = at + len(items) * gap
            continue
        elif typ == "photo":
            img = canvas()
            bx, by, bw, bh = (int(v) for v in el["box"])
            ph = cover_fit(frame_from(el["image"], tmp), bw, bh, float(el.get("focus", 0.5))).convert("RGBA")
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw, bh), 16, fill=255)
            sh = canvas()
            rounded(sh, (bx, by + 10, bx + bw, by + bh + 10), 16, (0, 0, 0, 170))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
            img.paste(ph, (bx, by), mask)
            save(img)
        elif typ == "text":
            img = canvas()
            anchor = "ma" if el.get("align") == "center" else "la"
            shadow_text(img, (int(el.get("x", W / 2 if anchor == "ma" else left)), int(el.get("y", 900))), el["text"],
                        fontx(el["text"], int(el.get("size", 40)), el.get("weight", "Bold")), color(el.get("color", "white")) + (255,), anchor=anchor)
            save(img)
        else:
            raise SystemExit(f"未知的元素 type：{typ}")
        t_auto = at + 0.35
    return out


# ---------- 合成 ----------

def build(clip: dict) -> Path:
    sec = float(clip["seconds"])
    out = path(clip["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    bg = clip.get("bg", "glow")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        args = [ffmpeg_exe(), "-v", "error", "-y"]
        chain, has_audio = [], False
        if bg == "glow":
            glow_png(tmp / "bg.png")
            args += ["-loop", "1", "-t", f"{sec}", "-i", str(tmp / "bg.png")]
            chain.append("[0:v]scale=1920:1080,format=rgba[v0]")
        elif isinstance(bg, dict) and bg.get("image"):
            args += ["-loop", "1", "-t", f"{sec}", "-i", str(path(bg["image"]))]
            chain.append(f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                         f"boxblur={int(bg.get('blur', 22))}:3,eq=brightness={-float(bg.get('dim', 0.5)) * 0.5:.3f},format=rgba[v0]")
        else:
            args += ["-ss", f"{float(bg.get('start', 0))}", "-t", f"{sec}", "-i", str(path(bg["video"]))]
            base = "[0:v]fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080"
            if bg.get("plain"):
                shade_png(tmp / "shade.png", float(bg.get("shade", 0.75)))
                args += ["-loop", "1", "-t", f"{sec}", "-i", str(tmp / "shade.png")]
                chain.append(f"{base},format=rgba[raw];[raw][1:v]overlay=0:0[v0]")
                has_audio = bool(bg.get("audio"))
            else:
                chain.append(f"{base},boxblur={int(bg.get('blur', 22))}:3,"
                             f"eq=brightness={-float(bg.get('dim', 0.5)) * 0.5:.3f},format=rgba[v0]")
        first = len([a for a in args if a == "-i"])
        els = render_elements(clip, tmp)
        last = "v0"
        for k, (png, at) in enumerate(els):
            idx = first + k
            args += ["-loop", "1", "-t", f"{sec}", "-i", str(png)]
            at = max(0.0, min(at, sec - 0.4))
            chain.append(f"[{idx}:v]format=rgba,fade=t=in:st={at:.2f}:d={FADE}:alpha=1,"
                         f"fade=t=out:st={sec - OUT:.2f}:d={OUT}:alpha=1[e{k}]")
            y = f"if(lt(t,{at:.2f}),{RISE},if(lt(t,{at + FADE:.2f}),{RISE}*(1-(t-{at:.2f})/{FADE}),0))"
            chain.append(f"[{last}][e{k}]overlay=x=0:y='{y}':eval=frame[o{k}]")
            last = f"o{k}"
        chain.append(f"[{last}]format=yuv420p,fps=30[vout]")
        if not has_audio:
            args += ["-f", "lavfi", "-t", f"{sec}", "-i", "anullsrc=r=48000:cl=stereo"]
            silent = len([a for a in args if a == "-i"]) - 1
        args += ["-filter_complex", ";".join(chain), "-map", "[vout]"]
        if has_audio:
            args += ["-map", "0:a?", "-c:a", "aac", "-b:a", "192k"]
        else:
            args += ["-map", f"{silent}:a", "-c:a", "aac", "-b:a", "128k"]
        args += ["-t", f"{sec}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "30", str(out)]
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise SystemExit(f"ffmpeg 失敗（{out.name}）：\n{r.stderr[-1500:]}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--only", help="只做 out 檔名包含這段文字的項目")
    ap.add_argument("--still", type=float, help="不出影片，只輸出某一秒的預覽 PNG（檢查排版用）")
    a = ap.parse_args()
    clips = json.loads(path(a.spec).read_text(encoding="utf-8"))
    clips = clips if isinstance(clips, list) else clips.get("clips", [])
    for c in clips:
        if a.only and a.only not in c["out"]:
            continue
        p = build(c)
        if a.still is not None:
            png = p.with_suffix(f".t{a.still:g}.png")
            subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-ss", str(a.still), "-i", str(p), "-frames:v", "1", str(png)], check=True)
            print(f"[預覽] {png}")
        print(f"[完成] {p}")


if __name__ == "__main__":
    main()
