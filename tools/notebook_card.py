"""熊博士研究筆記：研究手帳風格的卡片（PNG）與動態合成片段（mp4）。2026-12-09 新增（Keria No.01 起用）。

規格照 docs/longform_style.md 第四節：
  底色深墨藍 #15171d／紙張米白 #efe6d2／紅筆紅 #d7263d（一張卡只標一個詞）／觀點金 #f2b134（只用在熊博士觀點）
  大標 GenSenRounded2TW-H（源泉圓體）、手寫 LXGWWenKaiTC（霞鶩文楷）。畫面上一律不寫來源。

用法（專案根目錄）：
  python tools/notebook_card.py cards <卡片清單.json> [--only 名稱,名稱]    畫 PNG
  python tools/notebook_card.py scene <合成清單.json> [--only 名稱] [--workers 4]   合成動態片段 mp4（30fps、無聲音軌）
  python tools/notebook_card.py demo                                         每種版型各畫一張到 data/cards/notebook_demo/

────────── cards：清單每一項 ──────────
  name   名稱（--only 用）；out 輸出 PNG（1920x1080）
  bg     背景："desk"（墨藍桌面）／圖檔路徑（AI 場景圖：放大裁滿、模糊、壓暗）／null 或 "none"（透明，疊在別的畫面上用）
         bg_blur 模糊半徑（預設 14）、bg_dim 壓暗 0–1（預設 0.55）
  type   版型（欄位見下）；文字裡用 *字* 標紅筆紅、~字~ 標觀點金，\n 換行
    cover     片頭扉頁：title（預設「熊博士研究筆記」）、no（「No.01」）、subject（「Keria」）、stamp（紅章字；false＝不畫章）
              parts ["page","stamp"] 只畫其中幾層（動畫分層用）
    closed    闔上的筆記本封面：title、no、subject（例 No.02 Peyz）、stamp
    chapter   章節卡：num（「Chapter 1」）、text（問題）
    data      數據卡：kicker（上方小字）、big（大字，可多行）、sub（下方說明）、big_size（預設 150）
    quote     引言紙條：text、who（說話者）、tag（「英譯」「轉述」等小字）、box [x,y,w] 0–1（預設置中）、angle
    polaroid  拍立得：photos [{path, focus:[x,y], caption, angle, box:[cx,cy,w]}]，可放 1–3 張；notes [{text, xy:[x,y], size, color, angle}]
    lineup    陣容便條：names [...]、hi（米白底強調）、red（紅字）、title（上方手寫）、y（便條列高度 0–1，預設 0.55）、
              style "paper"／"strip"（實景下緣資訊條）、only（只畫第幾個，逐一彈出時分層用；位置不變）
    tactic    戰術板（小地圖重畫）：dot {xy, label}、arrow {from, to, bend, label}、note（手寫註記）；parts ["base","dot","arrow"]
    vs        對照卡：left {who, text}、right {who, text}、tag（「英譯」）、title
    pins      時間軸圖釘卡：pins [{date, text}]、gap（中間的「2 天」）
    opinion1  熊博士觀點 1（兩條時間軸＋三個紅章）：parts ["frame","faker","keria","s1","s2","s3"]、box [x,y,w,h]
    opinion2  熊博士觀點 2（兩張剪報＋紅箭頭＋勾選框）：parts ["frame","clip1","clip2","arrow","check"]、box
    summary   一句話總結：text、box [x,y,w,h]；parts ["frame","text"]
    comment   留言提問：question、options ["補得上","補不上"]、box
    overlay   疊加小物件（透明底）：items [{kind: sticky／hand／anchor／tag／pin／circle／line／check／strip, ...}]
              sticky {text, xy, w, angle, color}；hand {text, xy, size, color, angle, anchor}；anchor {text, xy, size}（紅字錨點：米白底紙片＋紅大字）
              tag {text, xy}；pin {xy}；circle {box:[x0,y0,x1,y1], color, width}；line {pts:[[x,y]..], color, width, arrow}
              strip {year, years}（下緣時間軸條，亮紅點）
  所有座標都是畫面比例 0–1。

────────── scene：清單每一項 ──────────
  name, out（mp4）, seconds
  bg     {"image": 圖檔, "move": "in"/"out"/"left"/"right"/"up"/"down"/"none", "amount": 0.08, "focus": [0.5,0.5],
          "blur": 0, "dim": 0, "paper": 0（0–1，往米白紙色褪）, "paper_at": [起, 訖]（褪色的時間）}
         或 {"card": 卡片 PNG}（等同 image、預設 move in 0.05）
  layers [{"png": 透明 PNG（1920x1080 全畫面）, "at": 秒, "in": fade／pop／stamp／up／left／right／wipe／none, "dur": 0.35,
           "until": 秒（之後淡出）, "kf": [[t, scale, cx, cy, rot, alpha], ...]（自訂變形關鍵格；cx,cy＝畫面比例）}]
  vhs    [起, 訖]：倒帶雜訊條（自製，不倒放原片）
  grain  true（預設）細顆粒
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FFMPEG, ROOT  # noqa: E402

W, H = 1920, 1080
INK = (21, 23, 29)
PAPER = (239, 230, 210)
PAPER_D = (226, 214, 188)
RED = (215, 38, 61)
GOLD = (242, 177, 52)
TEXT = (38, 36, 40)
GRID = (205, 196, 172)
TAPE = (233, 222, 186)
STICKY = (246, 228, 160)
FONT_H = ROOT / "assets" / "fonts" / "GenSenRounded2TW-H.otf"
FONT_W = ROOT / "assets" / "fonts" / "LXGWWenKaiTC-Medium.ttf"
_FONTS: dict = {}


def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    key = (kind, int(size))
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(str(FONT_H if kind == "h" else FONT_W), int(size))
    return _FONTS[key]


def P(path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


# ───────────────────────── 文字（*紅* ~金~ 標記）

def parse_rich(s: str, base) -> list[tuple[str, tuple]]:
    out, cur, color = [], "", base
    for ch in s:
        if ch in "*~":
            if cur:
                out.append((cur, color))
            cur = ""
            target = RED if ch == "*" else GOLD
            color = base if color == target else target
        else:
            cur += ch
    if cur:
        out.append((cur, color))
    return out


def rich_width(s: str, f) -> float:
    return sum(f.getlength(t) for t, _ in parse_rich(s, TEXT))


def draw_rich(d: ImageDraw.ImageDraw, xy, s: str, f, base=TEXT, anchor="l", stroke=0, stroke_fill=None):
    """畫一行（可含 *紅* ~金~）。anchor：l 左、m 置中、r 右（x 的對齊）；y 是這一行的上緣。"""
    x, y = xy
    wd = rich_width(s, f)
    if anchor == "m":
        x -= wd / 2
    elif anchor == "r":
        x -= wd
    for t, c in parse_rich(s, base):
        d.text((x, y), t, font=f, fill=c, stroke_width=stroke, stroke_fill=stroke_fill)
        x += f.getlength(t)
    return wd


def wrap_text(s: str, f, max_w: float) -> list[str]:
    """依寬度斷行：手動 \n 優先；英數字串不拆；同一段不留 1–2 個字的最後一行。"""
    out = []
    for para in s.split("\n"):
        tokens, buf = [], ""
        for ch in para:   # 英數連續當一個 token
            if ch.isascii() and ch not in " ":
                buf += ch
            else:
                if buf:
                    tokens.append(buf)
                    buf = ""
                tokens.append(ch)
        if buf:
            tokens.append(buf)
        lines, cur = [], ""
        for tk in tokens:
            if rich_width(cur + tk, f) > max_w and cur.strip("*~ "):
                lines.append(cur)
                cur = tk.lstrip()
            else:
                cur += tk
        lines.append(cur)
        for i in range(1, len(lines)):   # 標點不放行首
            while lines[i][:1] in "，。、！？：；」』）" and lines[i]:
                lines[i - 1] += lines[i][0]
                lines[i] = lines[i][1:]
        lines = [x for x in lines if x != ""]

        def core(x):
            return len(x.strip("*~「」，。！？ "))
        while len(lines) >= 2 and core(lines[-1]) <= 2 and core(lines[-2]) > 4:
            prev = lines[-2]
            k = len(prev) - 1
            while k > 0 and prev[k] in "*~":
                k -= 1
            lines[-2], lines[-1] = prev[:k], prev[k:] + lines[-1]
        out += lines or [""]
    return out or [""]


# ───────────────────────── 材質與小物件

def canvas() -> Image.Image:
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def desk(bg: str | None = None, blur: float = 14, dim: float = 0.55) -> Image.Image:
    """背景：墨藍桌面，或 AI 場景圖模糊壓暗（再往墨藍偏一點，畫面才統一）。"""
    if bg and bg not in ("desk",):
        im = Image.open(P(bg)).convert("RGB")
        s = max(W / im.width, H / im.height)
        im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        a = np.asarray(im).astype(np.float32)
        ink = np.array(INK, np.float32)
        a = a * (1 - dim) + ink * dim
        return vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.45)
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array((30, 33, 42), np.float32), np.array(INK, np.float32)
    a = np.broadcast_to(top * (1 - y) + bot * y, (H, W, 3)).copy()
    rng = np.random.default_rng(3)
    a += rng.normal(0, 3.0, (H, W, 1))
    # 木紋般的細橫紋
    a += (np.sin(np.linspace(0, 90, H))[:, None, None] * 2.0)
    return vignette(Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"), 0.5)


def vignette(im: Image.Image, k: float) -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    m = 1 - k * np.clip(r - 0.35, 0, 1) ** 1.6
    a = np.asarray(im).astype(np.float32)
    a[..., :3] *= m[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def paper(w: int, h: int, grid: bool = True, seed: int = 1, color=PAPER, margin_line: bool = False) -> Image.Image:
    """米白格線紙（RGBA），邊緣有一點不規則、紙纖維雜訊。"""
    rng = np.random.default_rng(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(color, np.float32)
    a += rng.normal(0, 4.0, (h, w, 1))
    # 大範圍的明暗不均（紙的老化感）
    lo = rng.normal(0, 1, (h // 60 + 2, w // 60 + 2)).astype(np.float32)
    lo = np.asarray(Image.fromarray(((lo - lo.min()) / (np.ptp(lo) + 1e-6) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                    np.float32) / 255
    a -= (lo[..., None] - 0.5) * 10
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    if grid:
        step = 44
        for x in range(step, w, step):
            d.line([(x, 0), (x, h)], fill=GRID + (120,), width=1)
        for y in range(step, h, step):
            d.line([(0, y), (w, y)], fill=GRID + (120,), width=1)
    if margin_line:
        d.line([(int(w * 0.08), 0), (int(w * 0.08), h)], fill=(214, 120, 120, 150), width=2)
    # 邊緣略為不規則
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    pts = []
    for i in range(41):
        pts.append((w * i / 40, rng.uniform(0, 2.5)))
    for i in range(41):
        pts.append((w - rng.uniform(0, 2.5), h * i / 40))
    for i in range(41):
        pts.append((w * (40 - i) / 40, h - rng.uniform(0, 2.5)))
    for i in range(41):
        pts.append((rng.uniform(0, 2.5), h * (40 - i) / 40))
    md.polygon(pts, fill=255)
    im.putalpha(mask)
    return im


def shadowed(im: Image.Image, off=(10, 14), blur=16, alpha=150) -> tuple[Image.Image, tuple[int, int]]:
    """加投影，回傳 (新圖, 原圖在新圖裡的位移)。"""
    pad = blur * 2 + max(abs(off[0]), abs(off[1]))
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, alpha))
    sh.putalpha(ImageChops.multiply(im.getchannel("A"), Image.new("L", im.size, alpha)))
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out, (pad, pad)


def place(base: Image.Image, im: Image.Image, cx: float, cy: float, angle: float = 0, shadow: bool = True):
    """把 im 旋轉後以中心 (cx, cy)（像素）貼到 base。"""
    if shadow:
        im, _ = shadowed(im)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def tape(w: int, h: int, seed: int = 0) -> Image.Image:
    rng = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(9):   # 鋸齒邊
        pts.append((rng.uniform(0, 5) if i % 2 else rng.uniform(4, 9), h * i / 8))
    right = [(w - (rng.uniform(0, 5) if i % 2 else rng.uniform(4, 9)), h * (8 - i) / 8) for i in range(9)]
    d.polygon(pts + right, fill=TAPE + (200,))
    a = np.asarray(im).astype(np.float32)
    a[..., 3] *= 0.85 + 0.15 * np.random.default_rng(seed).random((h, w))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def grunge(im: Image.Image, seed: int = 0, amount: float = 0.35) -> Image.Image:
    """印章的斑駁：用雜訊挖掉部分墨。"""
    rng = np.random.default_rng(seed)
    n = rng.random((im.height // 3 + 1, im.width // 3 + 1)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR), np.float32) / 255
    a = np.asarray(im).astype(np.float32)
    a[..., 3] *= np.where(n < amount * 0.55, 0.15, np.where(n < amount, 0.7, 1.0))
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def stamp_img(text: str, size: int = 220, shape: str = "round", sub: str = "", seed: int = 0, color=RED) -> Image.Image:
    """紅色研究章（圓章或方章）。"""
    if shape == "round":
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        lw = max(6, size // 28)
        d.ellipse([lw, lw, size - lw, size - lw], outline=color + (255,), width=lw)
        d.ellipse([lw * 3, lw * 3, size - lw * 3, size - lw * 3], outline=color + (255,), width=max(2, lw // 2))
        f = font("h", int(size * (0.30 if len(text) <= 5 else 0.22)))
        d.text((size / 2, size / 2 + (size * 0.05 if sub else 0)), text, font=f, fill=color + (255,), anchor="mm")
        if sub:
            d.text((size / 2, size * 0.30), sub, font=font("h", int(size * 0.11)), fill=color + (255,), anchor="mm")
    else:
        f = font("h", int(size * 0.42))
        tw = int(f.getlength(text))
        im = Image.new("RGBA", (tw + int(size * 0.5), int(size * 0.8)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        lw = max(6, size // 24)
        d.rounded_rectangle([lw, lw, im.width - lw, im.height - lw], radius=int(size * 0.08), outline=color + (255,), width=lw)
        d.text((im.width / 2, im.height / 2), text, font=f, fill=color + (255,), anchor="mm")
    return grunge(im, seed)


def hand_circle(d: ImageDraw.ImageDraw, box, color=RED, width=7, loops=1.8, seed=0):
    """手畫圈：兩圈略錯開的橢圓。"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = []
    n = int(90 * loops)
    a0 = rng.uniform(0, 2 * math.pi)
    for i in range(n + 1):
        t = a0 + 2 * math.pi * loops * i / n
        k = 1 + 0.05 * math.sin(3 * t + seed) + 0.03 * i / n
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    d.line(pts, fill=color + (255,), width=width, joint="curve")


def hand_line(d, pts, color=RED, width=7, arrow=False, seed=0):
    rng = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for i in range(21):
            t = i / 20
            out.append((x0 + (x1 - x0) * t + rng.uniform(-1, 1), y0 + (y1 - y0) * t + rng.uniform(-1, 1)))
    d.line(out, fill=color + (255,), width=width, joint="curve")
    if arrow:
        (xa, ya), (xb, yb) = pts[-2], pts[-1]
        ang = math.atan2(yb - ya, xb - xa)
        L = width * 4.5
        for s in (-1, 1):
            a = ang + math.pi - s * 0.45
            d.line([(xb, yb), (xb + L * math.cos(a), yb + L * math.sin(a))], fill=color + (255,), width=width)


def curve_pts(p0, p1, bend=0.25, n=40):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    cx, cy = mx + nx * bend, my + ny * bend
    return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
            for t in (i / n for i in range(n + 1))]


def text_block(lines: list[str], f, color=TEXT, spacing=1.35, align="m", width: int | None = None) -> Image.Image:
    lh = int(f.size * spacing)
    wd = width or int(max(rich_width(s, f) for s in lines) + 8)
    im = Image.new("RGBA", (wd, lh * len(lines) + int(f.size * 0.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        x = wd / 2 if align == "m" else 4 if align == "l" else wd - 4
        draw_rich(d, (x, i * lh), s, f, color, anchor=align)
    return im


def sticky(text: str, w: int = 300, color=STICKY, size: int = 52, seed: int = 0, red=False) -> Image.Image:
    f = font("w", size)
    lines = wrap_text(text, f, w - 50)
    h = max(int(w * 0.62), int(len(lines) * size * 1.3 + 70))
    im = paper(w, h, grid=False, seed=seed + 10, color=color)
    d = ImageDraw.Draw(im)
    y0 = (h - len(lines) * size * 1.3) / 2
    for i, s in enumerate(lines):
        draw_rich(d, (w / 2, y0 + i * size * 1.3), s, f, RED if red else TEXT, anchor="m")
    tp = tape(int(w * 0.45), 46, seed)
    im2 = Image.new("RGBA", (w, h + 26), (0, 0, 0, 0))
    im2.alpha_composite(im, (0, 26))
    im2.alpha_composite(tp, ((w - tp.width) // 2, 0))
    return im2


def anchor_tag(text: str, size: int = 130, seed: int = 0) -> Image.Image:
    """紅字錨點：一張米白小紙片＋紅色大字（壓在實景上用）。"""
    f = font("h", size)
    tw = rich_width(text, f)
    im = paper(int(tw + size * 0.9), int(size * 1.55), grid=False, seed=seed + 30)
    d = ImageDraw.Draw(im)
    draw_rich(d, (im.width / 2, size * 0.18), text, f, RED, anchor="m")
    return im


def photo_crop(path, w: int, h: int, focus=(0.5, 0.5)) -> Image.Image:
    im = Image.open(P(path)).convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    fx, fy = focus
    x0 = int(min(max(im.width * fx - w / 2, 0), im.width - w))
    y0 = int(min(max(im.height * fy - h / 2, 0), im.height - h))
    return im.crop((x0, y0, x0 + w, y0 + h)).convert("RGBA")


def polaroid_img(path, w: int = 560, ratio: float = 1.0, focus=(0.5, 0.5), caption: str = "", seed: int = 0,
                 img: Image.Image | None = None) -> Image.Image:
    """拍立得：白框（下緣較厚），可寫手寫說明，上緣斜貼膠帶。"""
    pw, ph = int(w * 0.88), int(w * 0.88 * ratio)
    side = (w - pw) // 2
    bottom = int(w * 0.2)
    fr = paper(w, side + ph + bottom, grid=False, seed=seed + 50, color=(246, 243, 235))
    ph_im = photo_crop(path, pw, ph, focus) if img is None else img.convert("RGBA").resize((pw, ph), Image.LANCZOS)
    # 照片輕微褪色、暖調（像沖洗出來的相片）
    a = np.asarray(ph_im).astype(np.float32)
    a[..., :3] = a[..., :3] * 0.93 + np.array((250, 238, 220)) * 0.07
    fr.alpha_composite(Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA"), (side, side))
    if caption:
        d = ImageDraw.Draw(fr)
        f = font("w", int(bottom * 0.42))
        draw_rich(d, (w / 2, side + ph + bottom * 0.22), caption, f, TEXT, anchor="m")
    tp = tape(int(w * 0.38), int(w * 0.09), seed)
    tp = tp.rotate(random.Random(seed).uniform(-12, 12), expand=True, resample=Image.BICUBIC)
    out = Image.new("RGBA", (fr.width, fr.height + tp.height // 2), (0, 0, 0, 0))
    out.alpha_composite(fr, (0, tp.height // 2))
    out.alpha_composite(tp, ((fr.width - tp.width) // 2, 0))
    return out


# ───────────────────────── 版型

def base_for(spec: dict) -> Image.Image:
    bg = spec.get("bg", "desk")
    if bg in (None, "none"):
        return canvas()
    return desk(None if bg == "desk" else bg, float(spec.get("bg_blur", 14)), float(spec.get("bg_dim", 0.55)))


def want(spec, part) -> bool:
    parts = spec.get("parts")
    return not parts or part in parts


def c_cover(spec, im):
    pw, ph = 1180, 820
    cx, cy = W / 2, H / 2
    if want(spec, "page"):
        pg = paper(pw, ph, grid=True, seed=5, margin_line=True)
        d = ImageDraw.Draw(pg)
        # 裝訂線（左邊一排圓孔）
        for k in range(9):
            y = 70 + k * (ph - 140) / 8
            d.ellipse([22, y - 11, 44, y + 11], fill=INK + (255,))
        d.text((pw / 2 + 30, 175), spec.get("title", "熊博士研究筆記"), font=font("h", 104), fill=TEXT, anchor="mm")
        d.line([(pw / 2 - 330, 255), (pw / 2 + 390, 255)], fill=TEXT, width=3)
        d.text((pw / 2 + 30, 330), spec.get("no", "No.01"), font=font("w", 92), fill=RED, anchor="mm")
        d.text((pw / 2 - 250, 540), spec.get("subline", "研究對象："), font=font("w", 64), fill=(110, 100, 90), anchor="mm")
        d.line([(pw / 2 - 110, 590), (pw / 2 + 400, 590)], fill=(150, 140, 125), width=3)
        place(im, pg, cx, cy, spec.get("angle", -1.2))
    if want(spec, "stamp") and spec.get("stamp", "Keria") is not False:
        st = stamp_img(spec.get("stamp", "Keria"), 300, "round", sub=spec.get("stamp_sub", "研究"), seed=2)
        place(im, st, cx + 170, cy + 120, -9, shadow=False)


def c_closed(spec, im):
    cw, ch = 980, 760
    cover = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(cover)
    d.rounded_rectangle([0, 0, cw, ch], radius=26, fill=(48, 44, 52, 255))
    a = np.asarray(cover).astype(np.float32)
    a[..., :3] += np.random.default_rng(4).normal(0, 6, (ch, cw, 1))
    cover = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(cover)
    d.rectangle([0, 0, 60, ch], fill=(30, 28, 34, 255))           # 書背
    d.rectangle([cw - 120, 0, cw - 96, ch], fill=RED + (255,))     # 綁帶
    lab = paper(560, 330, grid=False, seed=9)
    ld = ImageDraw.Draw(lab)
    ld.text((280, 80), spec.get("title", "熊博士研究筆記"), font=font("h", 54), fill=TEXT, anchor="mm")
    ld.text((280, 170), spec.get("no", "No.02"), font=font("w", 66), fill=RED, anchor="mm")
    ld.text((280, 260), spec.get("subject", ""), font=font("w", 76), fill=TEXT, anchor="mm")
    cover.alpha_composite(lab, ((cw - 560) // 2 - 20, 170))
    place(im, cover, W / 2, H / 2, spec.get("angle", 1.5))
    if spec.get("stamp"):
        place(im, stamp_img(spec["stamp"], 200, "round", sub="熊博士", seed=6), W / 2 + 300, H / 2 + 250, -12, shadow=False)


def c_chapter(spec, im):
    pw, ph = 1240, 420
    pg = paper(pw, ph, grid=True, seed=hash(spec.get("num", "")) % 100)
    d = ImageDraw.Draw(pg)
    d.text((80, 70), spec.get("num", "Chapter 1"), font=font("w", 64), fill=RED)
    f = font("h", 96 if len(spec.get("text", "")) <= 11 else 80)
    lines = wrap_text(spec.get("text", ""), f, pw - 160)
    for i, s in enumerate(lines):
        draw_rich(d, (80, 170 + i * f.size * 1.2), s, f, TEXT)
    y = 170 + len(lines) * f.size * 1.2 + 4
    hand_line(d, [(80, y), (80 + min(rich_width(lines[-1], f), pw - 160), y + 4)], RED, 6, seed=3)
    t = tape(220, 56, 1)
    pg2 = Image.new("RGBA", (pw, ph + 30), (0, 0, 0, 0))
    pg2.alpha_composite(pg, (0, 30))
    pg2.alpha_composite(t.rotate(-8, expand=True), (30, 0))
    pg2.alpha_composite(t.rotate(10, expand=True), (pw - 260, 0))
    place(im, pg2, W / 2, H / 2, spec.get("angle", -1.5))


def c_data(spec, im):
    pw, ph = spec.get("w", 1300), spec.get("h", 640)
    pg = paper(pw, ph, grid=True, seed=hash(spec.get("big", "")) % 97)
    d = ImageDraw.Draw(pg)
    y = 70
    if spec.get("kicker"):
        fk = font("w", spec.get("kicker_size", 58))
        for s in wrap_text(spec["kicker"], fk, pw - 160):
            draw_rich(d, (pw / 2, y), s, fk, (90, 82, 74), anchor="m")
            y += fk.size * 1.3
        y += 20
    fb = font("h", spec.get("big_size", 150))
    for s in wrap_text(spec.get("big", ""), fb, pw - 120):
        draw_rich(d, (pw / 2, y), s, fb, TEXT, anchor="m")
        y += fb.size * 1.22
    if spec.get("sub"):
        y += 10
        fs = font("w", spec.get("sub_size", 56))
        for s in wrap_text(spec["sub"], fs, pw - 160):
            draw_rich(d, (pw / 2, y), s, fs, TEXT, anchor="m")
            y += fs.size * 1.3
    t = tape(240, 60, 3)
    pg2 = Image.new("RGBA", (pw, ph + 34), (0, 0, 0, 0))
    pg2.alpha_composite(pg, (0, 34))
    pg2.alpha_composite(t.rotate(4, expand=True), ((pw - 250) // 2, 0))
    cx, cy = spec.get("xy", (0.5, 0.5))
    place(im, pg2, W * cx, H * cy, spec.get("angle", 1.0))
    for k, s in enumerate(spec.get("stamps") or []):   # [{"text","xy","angle","size"}]
        place(im, stamp_img(s["text"], s.get("size", 210), s.get("shape", "rect"), seed=k + 11),
              W * s["xy"][0], H * s["xy"][1], s.get("angle", -10), shadow=False)


def c_quote(spec, im):
    bx = spec.get("box", [0.5, 0.5, 0.62])
    pw = int(W * bx[2])
    f = font("w", spec.get("size", 66))
    lines = wrap_text("「" + spec["text"] + "」", f, pw - 170)
    lh = f.size * 1.4
    ph = int(len(lines) * lh + 120 + (80 if spec.get("who") else 0))
    pg = paper(pw, ph, grid=False, seed=hash(spec["text"]) % 89, color=(243, 236, 219))
    d = ImageDraw.Draw(pg)
    d.line([(46, 40), (46, ph - 40)], fill=RED + (255,), width=5)
    for i, s in enumerate(lines):
        draw_rich(d, (90, 56 + i * lh), s, f, TEXT)
    if spec.get("who"):
        fw = font("h", 42)
        d.text((pw - 60, ph - 84), "—— " + spec["who"], font=fw, fill=(80, 74, 70), anchor="ra")
    if spec.get("tag"):
        ft = font("h", 30)
        tw = ft.getlength(spec["tag"])
        d.rounded_rectangle([pw - tw - 74, 18, pw - 30, 66], radius=8, outline=(110, 100, 90), width=3)
        d.text((pw - 52 - tw / 2, 42), spec["tag"], font=ft, fill=(110, 100, 90), anchor="mm")
    t = tape(200, 52, 5)
    pg2 = Image.new("RGBA", (pw, ph + 28), (0, 0, 0, 0))
    pg2.alpha_composite(pg, (0, 28))
    pg2.alpha_composite(t.rotate(-14, expand=True), (-6, -6))
    place(im, pg2, W * bx[0], H * bx[1], spec.get("angle", -1.2))


def c_polaroid(spec, im):
    for k, ph in enumerate(spec.get("photos") or []):
        cx, cy, w = ph.get("box", [0.5, 0.5, 0.36])
        pol = polaroid_img(ph["path"], int(W * w), ph.get("ratio", 1.0), tuple(ph.get("focus", (0.5, 0.4))),
                           ph.get("caption", ""), seed=k + 21)
        place(im, pol, W * cx, H * cy, ph.get("angle", (-4, 5, -2)[k % 3]))
    overlay_items(im, spec.get("notes") or [])


def c_lineup(spec, im):
    names = spec["names"]
    hi = set(spec.get("hi") or [])
    red = set(spec.get("red") or [])
    n = len(names)
    if spec.get("style") == "strip":   # 實景下緣資訊條
        y = int(H * spec.get("y", 0.80))
        bw = 300
        gap = 26
        x0 = (W - (n * bw + (n - 1) * gap)) / 2
        for k, nm in enumerate(names):
            if spec.get("only") is not None and k != spec["only"]:
                continue
            box = Image.new("RGBA", (bw, 120), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            on = nm in hi
            bd.rounded_rectangle([0, 0, bw, 120], radius=14, fill=(PAPER + (245,)) if on else (40, 43, 52, 215),
                                 outline=(RED + (255,)) if on else (120, 126, 140, 255), width=4 if on else 2)
            bd.text((bw / 2, 60), nm, font=font("h", 58), fill=(RED if nm in red else TEXT) if on else (220, 222, 228),
                    anchor="mm")
            im.alpha_composite(box, (int(x0 + k * (bw + gap)), y))
        return
    if spec.get("title"):
        d = ImageDraw.Draw(im)
        f = font("w", 70)
        draw_rich(d, (W / 2, H * 0.17), spec["title"], f, PAPER, anchor="m")
    w = 300 if n >= 5 else 340
    gap = (W * 0.86 - n * w) / max(n - 1, 1)
    for k, nm in enumerate(names):
        if spec.get("only") is not None and k != spec["only"]:
            continue
        col = PAPER if nm in hi else STICKY
        st = sticky(nm, w, col, 66, seed=k + 40, red=nm in red)
        cx = W * 0.07 + w / 2 + k * (w + gap)
        place(im, st, cx, H * spec.get("y", 0.55) + (k % 2) * 26, (-3, 2.5, -1.5, 3, -2)[k % 5])


def c_tactic(spec, im):
    """小地圖重畫（示意）：深色板子＋三路與河道的粉筆線。"""
    S = 760
    cx, cy = W * spec.get("cx", 0.32), H * spec.get("cy", 0.5)
    x0, y0 = int(cx - S / 2), int(cy - S / 2)
    d = ImageDraw.Draw(im)
    if want(spec, "base"):
        board = paper(S + 70, S + 70, grid=False, seed=77, color=(225, 216, 194))
        bd = ImageDraw.Draw(board)
        bd.rectangle([35, 35, S + 35, S + 35], fill=(34, 46, 44, 255))
        chalk = (225, 230, 220, 190)
        o = 35
        m = 90
        bd.line([(o + m, o + 40), (o + m, o + S - m), (o + S - 40, o + S - m)], fill=chalk, width=10)   # 上路、下路
        bd.line([(o + 40, o + m), (o + S - m, o + m), (o + S - m, o + S - 40)], fill=chalk, width=10)
        bd.line([(o + m + 40, o + S - m - 40), (o + S - m - 40, o + m + 40)], fill=chalk, width=10)     # 中路
        bd.line([(o + 60, o + 60), (o + S - 60, o + S - 60)], fill=(120, 170, 200, 150), width=26)     # 河道
        bd.ellipse([o + 10, o + S - 150, o + 140, o + S - 20], outline=(110, 160, 230, 255), width=8)    # 藍方主堡
        bd.ellipse([o + S - 140, o + 20, o + S - 10, o + 150], outline=RED + (255,), width=8)           # 紅方主堡
        place(im, board, cx, cy, spec.get("angle", -1), shadow=True)
        if spec.get("note"):
            draw_rich(d, (x0 + S + 80, y0 + 40), spec["note"], font("w", 62), PAPER)
        if spec.get("legend"):
            draw_rich(d, (x0 + S + 80, y0 + 140), spec["legend"], font("w", 44), (200, 196, 186))
    if want(spec, "dot") and spec.get("dot"):
        dx, dy = spec["dot"]["xy"]
        px, py = x0 + dx * S, y0 + dy * S
        d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=(70, 140, 255, 255), outline=(255, 255, 255, 255), width=5)
        lx, ly = x0 + S + 80, y0 + S * 0.42
        d.ellipse([lx, ly - 22, lx + 44, ly + 22], fill=(70, 140, 255, 255), outline=(255, 255, 255, 255), width=4)
        d.text((lx + 70, ly), spec["dot"].get("label", ""), font=font("h", 60), fill=(170, 205, 255), anchor="lm")
    if want(spec, "arrow") and spec.get("arrow"):
        a = spec["arrow"]
        p0 = (x0 + a["from"][0] * S, y0 + a["from"][1] * S)
        p1 = (x0 + a["to"][0] * S, y0 + a["to"][1] * S)
        pts = curve_pts(p0, p1, a.get("bend", 0.15))
        ov = canvas()
        od = ImageDraw.Draw(ov)
        od.line(pts, fill=RED + (255,), width=14, joint="curve")
        hand_line(od, pts[-3:], RED, 14, arrow=True)
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(0.6)))
        if a.get("label"):
            lx, ly = x0 + S + 80, y0 + S * 0.62
            hand_line(d, [(lx, ly), (lx + 50, ly)], RED, 10, arrow=True)
            d.text((lx + 70, ly), a["label"], font=font("h", 60), fill=(255, 120, 130), anchor="lm")


def c_vs(spec, im):
    if spec.get("title"):
        draw_rich(ImageDraw.Draw(im), (W / 2, 90), spec["title"], font("w", 60), PAPER, anchor="m")
    for k, side in enumerate(("left", "right")):
        s = spec[side]
        pw = 820
        f = font("w", 56)
        lines = wrap_text("「" + s["text"] + "」", f, pw - 120)
        ph = int(len(lines) * f.size * 1.4 + 210)
        pg = paper(pw, ph, grid=False, seed=60 + k)
        d = ImageDraw.Draw(pg)
        d.text((60, 46), s["who"], font=font("h", 64), fill=TEXT)
        for i, line in enumerate(lines):
            draw_rich(d, (60, 140 + i * f.size * 1.4), line, f, TEXT)
        if spec.get("tag"):
            d.text((pw - 50, ph - 60), spec["tag"], font=font("h", 30), fill=(120, 110, 100), anchor="ra")
        place(im, pg, W * (0.27 if k == 0 else 0.73), H * 0.52, (-2.5, 2.5)[k])
    if spec.get("bolt", True):
        d = ImageDraw.Draw(im)
        pts = [(W / 2 + 20, H * 0.26), (W / 2 - 30, H * 0.47), (W / 2 + 25, H * 0.50), (W / 2 - 20, H * 0.76)]
        hand_line(d, pts, RED, 12, seed=8)


def c_pins(spec, im):
    pins = spec["pins"]
    d = ImageDraw.Draw(im)
    y = H * 0.50
    xs = [W * 0.24, W * 0.76][: len(pins)]
    hand_line(d, [(xs[0], y), (xs[-1], y)], PAPER, 6, seed=2)
    for k, (x, p) in enumerate(zip(xs, pins)):
        card = paper(470, 300, grid=True, seed=70 + k)
        cd = ImageDraw.Draw(card)
        cd.text((235, 92), p["date"], font=font("h", 96), fill=RED if p.get("red") else TEXT, anchor="mm")
        f = font("w", 56)
        for i, s in enumerate(wrap_text(p["text"], f, 420)):
            draw_rich(cd, (235, 170 + i * 66), s, f, TEXT, anchor="m")
        place(im, card, x, y + 30, (-3, 3)[k % 2])
        pin_draw(im, x, y - 112)
    if spec.get("gap"):
        f = font("h", 110)
        draw_rich(d, (W / 2, y - 190), spec["gap"], f, PAPER, anchor="m")


def pin_draw(im, x, y, color=RED):
    d = ImageDraw.Draw(im)
    d.ellipse([x - 8, y + 26, x + 8, y + 34], fill=(0, 0, 0, 90))
    d.line([(x, y), (x + 4, y + 30)], fill=(170, 170, 175, 255), width=4)
    d.ellipse([x - 22, y - 26, x + 22, y + 14], fill=color + (255,), outline=(120, 15, 30, 255), width=3)
    d.ellipse([x - 10, y - 18, x - 2, y - 10], fill=(255, 180, 190, 220))


def frame_box(spec, default):
    bx = spec.get("box", default)
    return int(W * bx[0]), int(H * bx[1]), int(W * bx[2]), int(H * bx[3])


def gold_frame(im, x, y, w, h, label="熊博士觀點"):
    pg = paper(w, h, grid=True, seed=91)
    d = ImageDraw.Draw(pg)
    d.rectangle([6, 6, w - 7, h - 7], outline=GOLD + (255,), width=10)
    d.rectangle([22, 22, w - 23, h - 23], outline=GOLD + (200,), width=3)
    sh, off = shadowed(pg)
    im.alpha_composite(sh, (x - off[0], y - off[1]))
    f = font("h", 46)
    tw = f.getlength(label)
    tab = Image.new("RGBA", (int(tw + 70), 80), (0, 0, 0, 0))
    td = ImageDraw.Draw(tab)
    td.rounded_rectangle([0, 0, tab.width, 80], radius=14, fill=GOLD + (255,))
    td.text((tab.width / 2, 40), label, font=f, fill=INK, anchor="mm")
    im.alpha_composite(tab, (x + 40, y - 40))


def c_opinion1(spec, im):
    x, y, w, h = frame_box(spec, [0.40, 0.12, 0.56, 0.76])
    d = ImageDraw.Draw(im)
    if want(spec, "frame"):
        gold_frame(im, x, y, w, h)
        d.text((x + 60, y + 70), spec.get("head", "兩條時間軸"), font=font("w", 50), fill=(110, 100, 90))
    L = w - 220

    def track(row_y, who, years, gap_txt, frac, seed):
        d.text((x + 60, row_y + 30), who, font=font("h", 54), fill=TEXT, anchor="lm")
        sx = x + 330
        ex = sx + (w - 450) * frac
        hand_line(d, [(sx, row_y + 30), (ex, row_y + 30)], TEXT, 6, seed=seed)
        d.line([(sx - 22, row_y + 8), (sx + 22, row_y + 52)], fill=RED + (255,), width=9)
        d.line([(sx + 22, row_y + 8), (sx - 22, row_y + 52)], fill=RED + (255,), width=9)
        d.line([(ex - 22, row_y + 30), (ex - 4, row_y + 50), (ex + 28, row_y + 4)], fill=GOLD + (255,), width=10)
        fy = font("w", 42)
        d.text((sx, row_y + 70), years[0], font=fy, fill=TEXT, anchor="ma")
        d.text((ex + 10, row_y + 70), years[1], font=fy, fill=TEXT, anchor="la" if frac < 0.5 else "ma")
        fg = font("h", 62)
        if frac >= 0.5:
            d.text(((sx + ex) / 2, row_y - 4), gap_txt, font=fg, fill=RED, anchor="ms")
        else:
            d.text((ex + 60, row_y + 30), gap_txt, font=fg, fill=RED, anchor="lm")

    if want(spec, "faker"):
        track(y + 230, "Faker", ("2017 決賽", "2023"), "6 年", 1.0, 1)
    if want(spec, "keria"):
        track(y + 450, "Keria", ("2022 決賽", "2023"), "1 年", 1 / 6, 2)
    for k, (yr, part) in enumerate(zip(("2023", "2024", "2025"), ("s1", "s2", "s3"))):
        if want(spec, part):
            st = stamp_img(yr, 170, "round", sub="世界賽", seed=30 + k)
            place(im, st, x + w * 0.30 + k * 210, y + h - 125, (-12, 6, -4)[k], shadow=False)


def c_opinion2(spec, im):
    x, y, w, h = frame_box(spec, [0.04, 0.12, 0.56, 0.76])
    d = ImageDraw.Draw(im)
    if want(spec, "frame"):
        gold_frame(im, x, y, w, h)

    def clip(cy, year, who, text, seed, ang):
        cw, chh = int(w * 0.80), 170
        pg = paper(cw, chh, grid=False, seed=seed, color=(236, 230, 214))
        pd = ImageDraw.Draw(pg)
        pd.text((36, 26), year, font=font("h", 54), fill=RED)
        pd.text((36 + 170, 30), who, font=font("h", 48), fill=TEXT)
        draw_rich(pd, (36, 100), text, font("w", 46), TEXT)
        pd.text((cw - 24, chh - 16), spec.get("tag", "英譯"), font=font("h", 24), fill=(120, 110, 100), anchor="rd")
        place(im, pg, x + w / 2, cy, ang)

    if want(spec, "clip1"):
        clip(y + 200, "2022", "Deft", "「Keria 答應過要幫我拿世界冠軍」", 81, -1.5)
    if want(spec, "clip2"):
        clip(y + 520, "2026", "Keria", "「沒能和他一起贏，我很抱歉」", 82, 1.2)
    if want(spec, "arrow"):
        hand_line(d, [(x + w / 2, y + 300), (x + w / 2 + 10, y + 410)], RED, 10, arrow=True, seed=4)
    if want(spec, "check"):
        bx, by = x + w * 0.30, y + h - 120
        d.rectangle([bx, by - 34, bx + 68, by + 34], outline=TEXT, width=7)
        d.text((bx + 100, by), "MSI", font=font("h", 74), fill=TEXT, anchor="lm")
        d.text((bx + 270, by), "？", font=font("h", 74), fill=RED, anchor="lm")


def c_summary(spec, im):
    x, y, w, h = frame_box(spec, [0.05, 0.16, 0.56, 0.62])
    d = ImageDraw.Draw(im)
    if want(spec, "frame"):
        pg = paper(w, h, grid=True, seed=95)
        pd = ImageDraw.Draw(pg)
        pd.rectangle([8, 8, w - 9, h - 9], outline=RED + (255,), width=8)
        pd.text((60, 50), "一句話總結", font=font("h", 64), fill=RED)
        hand_line(pd, [(60, 140), (420, 146)], RED, 5)
        sh, off = shadowed(pg)
        im.alpha_composite(sh, (x - off[0], y - off[1]))
    if want(spec, "text"):
        f = font("w", spec.get("size", 72))
        lines = wrap_text(spec["text"], f, w - 140)
        for i, s in enumerate(lines):
            draw_rich(d, (x + 70, y + 210 + i * f.size * 1.45), s, f, TEXT)


def c_comment(spec, im):
    x, y, w, h = frame_box(spec, [0.53, 0.14, 0.43, 0.66])
    d = ImageDraw.Draw(im)
    if want(spec, "frame"):
        pg = paper(w, h, grid=False, seed=97, color=(246, 242, 232))
        pd = ImageDraw.Draw(pg)
        pd.rounded_rectangle([20, 20, w - 20, h - 20], radius=30, outline=TEXT, width=5)
        # 對話框尾巴
        pd.polygon([(70, h - 22), (40, h + 30), (140, h - 22)], fill=(246, 242, 232, 255))
        f = font("h", 60)
        for i, s in enumerate(wrap_text(spec["question"], f, w - 140)):
            draw_rich(pd, (70, 70 + i * 80), s, f, TEXT)
        sh, off = shadowed(pg)
        im.alpha_composite(sh, (x - off[0], y - off[1]))
    for k, opt in enumerate(spec.get("options") or []):
        if want(spec, f"opt{k + 1}"):
            bx, by = x + 70, y + h - 330 + k * 140
            d.rounded_rectangle([bx, by, bx + w - 140, by + 110], radius=20, fill=(RED if k == 0 else INK) + (255,))
            d.text((bx + (w - 140) / 2, by + 55), opt, font=font("h", 62), fill=(255, 255, 255), anchor="mm")


def overlay_items(im, items):
    d = ImageDraw.Draw(im)
    for k, it in enumerate(items):
        kind = it.get("kind", "hand")
        xy = it.get("xy", [0.5, 0.5])
        px, py = W * xy[0], H * xy[1]
        if kind == "sticky":
            st = sticky(it["text"], int(it.get("w", 360)), tuple(it.get("color", STICKY)), it.get("size", 54), seed=k + 3,
                        red=it.get("red", False))
            place(im, st, px, py, it.get("angle", -3))
        elif kind == "hand":
            f = font(it.get("font", "w"), it.get("size", 64))
            col = {"red": RED, "paper": PAPER, "gold": GOLD, "ink": TEXT}.get(it.get("color", "paper"), PAPER)
            lines = it["text"].split("\n")
            blk = text_block(lines, f, col, align=it.get("align", "m"))
            if it.get("stroke", True) and col != TEXT:
                # 深色描邊讓手寫字在實景上也看得清楚
                a = blk.getchannel("A").filter(ImageFilter.MaxFilter(9))
                sh = Image.new("RGBA", blk.size, INK + (0,))
                sh.putalpha(ImageChops.multiply(a, Image.new("L", blk.size, 210)))
                sh.alpha_composite(blk)
                blk = sh
            place(im, blk, px, py, it.get("angle", 0), shadow=False)
        elif kind == "anchor":
            place(im, anchor_tag(it["text"], it.get("size", 130), k), px, py, it.get("angle", -3))
        elif kind == "tag":
            f = font("h", it.get("size", 40))
            tw = f.getlength(it["text"])
            box = Image.new("RGBA", (int(tw + 50), int(f.size * 1.7)), (0, 0, 0, 0))
            bd = ImageDraw.Draw(box)
            bd.rounded_rectangle([0, 0, box.width, box.height], radius=10, fill=INK + (220,), outline=PAPER + (255,), width=3)
            bd.text((box.width / 2, box.height / 2), it["text"], font=f, fill=PAPER, anchor="mm")
            place(im, box, px, py, 0, shadow=False)
        elif kind == "pin":
            pin_draw(im, px, py)
        elif kind == "circle":
            b = it["box"]
            hand_circle(d, (W * b[0], H * b[1], W * b[2], H * b[3]), RED, it.get("width", 9), seed=k)
        elif kind == "line":
            pts = [(W * a, H * b) for a, b in it["pts"]]
            hand_line(d, pts, {"red": RED, "paper": PAPER}.get(it.get("color", "red"), RED), it.get("width", 8),
                      arrow=it.get("arrow", False), seed=k)
        elif kind == "stamp":
            place(im, stamp_img(it["text"], it.get("size", 200), it.get("shape", "rect"), sub=it.get("sub", ""), seed=k),
                  px, py, it.get("angle", -10), shadow=False)
        elif kind == "strip":
            timeline_strip(im, it.get("years") or ["2000s", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027"],
                           str(it["year"]))
        elif kind == "polaroid":
            pol = polaroid_img(it["path"], int(W * it.get("w", 0.3)), it.get("ratio", 1.0), tuple(it.get("focus", (0.5, 0.4))),
                               it.get("caption", ""), seed=k + 60)
            place(im, pol, px, py, it.get("angle", -4))
        elif kind == "icon":
            icon_draw(im, it["icon"], px, py, it.get("size", 200))
        else:
            raise ValueError(f"未知的 overlay 物件：{kind}")


def icon_draw(im, name, x, y, s):
    """手繪小圖（不是照片）：crt 螢幕、envelope 信封、trophy 空獎盃輪廓、question 問號便條。"""
    card = paper(int(s * 1.3), int(s * 1.3), grid=False, seed=hash(name) % 50, color=(244, 238, 224))
    d = ImageDraw.Draw(card)
    c = card.width / 2
    if name == "crt":
        d.rounded_rectangle([c - s * 0.42, c - s * 0.36, c + s * 0.42, c + s * 0.24], radius=18, outline=TEXT, width=7)
        d.rounded_rectangle([c - s * 0.32, c - s * 0.27, c + s * 0.32, c + s * 0.14], radius=10, fill=(120, 170, 210, 255))
        d.line([(c - s * 0.15, c + s * 0.24), (c - s * 0.22, c + s * 0.40), (c + s * 0.22, c + s * 0.40), (c + s * 0.15, c + s * 0.24)],
               fill=TEXT, width=7)
    elif name == "envelope":
        d.rectangle([c - s * 0.42, c - s * 0.26, c + s * 0.42, c + s * 0.30], outline=TEXT, width=7)
        d.line([(c - s * 0.42, c - s * 0.26), (c, c + s * 0.06), (c + s * 0.42, c - s * 0.26)], fill=TEXT, width=7)
        d.ellipse([c - 18, c + s * 0.02, c + 18, c + s * 0.02 + 36], fill=RED + (255,))
    elif name == "trophy":
        def dashed(pts, wdt=6):
            for p, q in zip(pts, pts[1:]):
                L = math.dist(p, q)
                n = max(1, int(L / 16))
                for j in range(0, n, 2):
                    a0, a1 = j / n, min((j + 1) / n, 1)
                    d.line([(p[0] + (q[0] - p[0]) * a0, p[1] + (q[1] - p[1]) * a0),
                            (p[0] + (q[0] - p[0]) * a1, p[1] + (q[1] - p[1]) * a1)], fill=TEXT, width=wdt)
        cup = [(c - s * 0.30, c - s * 0.36), (c + s * 0.30, c - s * 0.36)]
        bowl = [(c + s * 0.30 * math.cos(math.radians(a)), c - s * 0.36 + s * 0.38 * math.sin(math.radians(a))) for a in range(0, 181, 15)]
        dashed(cup + bowl)
        dashed([(c - s * 0.30, c - s * 0.30), (c - s * 0.44, c - s * 0.30), (c - s * 0.44, c - s * 0.16), (c - s * 0.26, c - s * 0.08)])
        dashed([(c + s * 0.30, c - s * 0.30), (c + s * 0.44, c - s * 0.30), (c + s * 0.44, c - s * 0.16), (c + s * 0.26, c - s * 0.08)])
        dashed([(c, c + s * 0.02), (c, c + s * 0.22)])
        dashed([(c - s * 0.22, c + s * 0.22), (c + s * 0.22, c + s * 0.22), (c + s * 0.22, c + s * 0.32), (c - s * 0.22, c + s * 0.32), (c - s * 0.22, c + s * 0.22)])
    elif name == "question":
        d.text((c, c), "2017？", font=font("h", int(s * 0.32)), fill=TEXT, anchor="mm")
    place(im, card, x, y, random.Random(name).uniform(-6, 6))


def timeline_strip(im, years, year):
    """時間軸條：講到哪一年哪格亮紅點。放在畫面最上緣（0–58px）——下緣是字幕區，不可放（12-09 審片退回：字幕壓到年份字）。"""
    d = ImageDraw.Draw(im)
    bh = 58
    y = 42
    x0, x1 = W * 0.12, W * 0.88
    band = Image.new("RGBA", (W, bh), INK + (170,))
    im.alpha_composite(band, (0, 0))
    d.line([(x0, y), (x1, y)], fill=PAPER + (160,), width=3)
    f = font("w", 24)
    for k, yr in enumerate(years):
        x = x0 + (x1 - x0) * k / (len(years) - 1)
        on = yr == year
        r = 9 if on else 5
        d.ellipse([x - r, y - r, x + r, y + r], fill=(RED if on else PAPER) + (255,))
        d.text((x, y - 13), yr, font=font("h", 27) if on else f, fill=RED if on else (200, 194, 180), anchor="ms")


CARDS = {"cover": c_cover, "closed": c_closed, "chapter": c_chapter, "data": c_data, "quote": c_quote,
         "polaroid": c_polaroid, "lineup": c_lineup, "tactic": c_tactic, "vs": c_vs, "pins": c_pins,
         "opinion1": c_opinion1, "opinion2": c_opinion2, "summary": c_summary, "comment": c_comment,
         "overlay": lambda s, im: overlay_items(im, s.get("items") or [])}


def draw_card(spec: dict) -> Path:
    t = spec.get("type", "overlay")
    if t not in CARDS:
        raise ValueError(f"未知的版型：{t}（可用：{', '.join(CARDS)}）")
    im = base_for(spec)
    if spec.get("paper_page"):   # 整頁筆記本紙鋪底（拍立得、陣容便條用）
        pg = paper(int(W * 0.9), int(H * 0.86), grid=True, seed=13, margin_line=True)
        place(im, pg, W / 2, H / 2, -0.8)
    CARDS[t](spec, im)
    for it in spec.get("extra") or []:
        overlay_items(im, [it])
    if spec.get("strip"):
        timeline_strip(im, spec.get("years") or ["2000s", "2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027"],
                       str(spec["strip"]))
    out = P(spec["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    if spec.get("bg", "desk") in (None, "none"):
        im.save(out)
    else:
        im.convert("RGB").save(out)
    return out


# ───────────────────────── 動態合成（scene）

def _ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _back(x: float) -> float:   # 輕微回彈
    x = min(max(x, 0.0), 1.0)
    c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


class Scene:
    def __init__(self, spec: dict):
        self.spec = spec
        self.n = int(round(float(spec["seconds"]) * 30))
        bg = spec.get("bg") or {}
        src = bg.get("image") or bg.get("card")
        self.bg = bg
        self.move = bg.get("move", "in" if bg.get("card") else "in")
        self.amount = float(bg.get("amount", 0.05 if bg.get("card") else 0.08))
        im = Image.open(P(src)).convert("RGB") if src else desk().convert("RGB")
        s = max(W / im.width, H / im.height)
        # 預先放大到 1.25 倍畫布，推近／平移時有餘裕、不糊
        k = 1.25
        im = im.resize((math.ceil(im.width * s * k), math.ceil(im.height * s * k)), Image.LANCZOS)
        if bg.get("blur"):
            im = im.filter(ImageFilter.GaussianBlur(float(bg["blur"]) * k))
        if bg.get("dim"):
            a = np.asarray(im).astype(np.float32)
            a = a * (1 - float(bg["dim"])) + np.array(INK, np.float32) * float(bg["dim"])
            im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        self.big = im
        self.layers = []
        for L in spec.get("layers") or []:
            self.layers.append({**L, "_im": Image.open(P(L["png"])).convert("RGBA")})
        rng = np.random.default_rng(5)
        self.grain = [rng.normal(0, 5.5, (H // 2, W // 2)).astype(np.float32) for _ in range(6)] if spec.get("grain", True) else None

    def bg_frame(self, i: int) -> Image.Image:
        p = _ease(i / max(self.n - 1, 1)) if self.bg.get("ease", True) else i / max(self.n - 1, 1)
        bw, bh = self.big.size
        fx, fy = self.bg.get("focus", (0.5, 0.5))
        # 卡片是照整個畫面排版的：起始畫面＝整張卡（不能先裁掉 20%）；照片／AI 圖維持 0.8 視野
        base_w = bw if self.bg.get("card") else bw / 1.25
        mv, a = self.move, self.amount
        z = 1.0
        ox = oy = 0.0
        if mv == "in":
            z = 1 + a * p
        elif mv == "out":
            z = 1 + a * (1 - p)
        elif mv in ("left", "right"):
            z = 1 + a
            ox = (p - 0.5) * a * (1 if mv == "right" else -1)
        elif mv in ("up", "down"):
            z = 1 + a
            oy = (p - 0.5) * a * (1 if mv == "down" else -1)
        elif mv == "zoomto":   # 推近到 focus（放大鏡）：z 從 1 到 1+a
            z = 1 + a * p
        cw = base_w / z
        ch = cw * H / W
        if mv == "zoomto":
            cx = bw / 2 + (bw * fx - bw / 2) * p
            cy = bh / 2 + (bh * fy - bh / 2) * p
        else:
            cx, cy = bw * fx + ox * bw, bh * fy + oy * bh
        x0 = min(max(cx - cw / 2, 0), bw - cw)
        y0 = min(max(cy - ch / 2, 0), bh - ch)
        fr = self.big.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        pap = float(self.bg.get("paper", 0))
        if pap:
            a0, a1 = self.bg.get("paper_at", (0, self.n / 30))
            k = _ease((i / 30 - a0) / max(a1 - a0, 1e-3)) * pap
            if k > 0:
                fr = Image.blend(fr, Image.new("RGB", (W, H), PAPER), k)
        return fr.convert("RGBA")

    def layer_at(self, L, t):
        at = float(L.get("at", 0))
        if t < at:
            return None
        im = L["_im"]
        dur = float(L.get("dur", 0.35))
        p = (t - at) / dur
        alpha, scale, dx, dy, rot = 1.0, 1.0, 0.0, 0.0, 0.0
        kind = L.get("in", "fade")
        if kind == "fade":
            alpha = _ease(p)
        elif kind == "pop":
            alpha = _ease(p * 2)
            scale = 0.85 + 0.15 * _back(p)
        elif kind == "stamp":
            alpha = _ease(p * 3)
            scale = 1.6 - 0.6 * _ease(p)
        elif kind in ("up", "left", "right"):
            alpha = _ease(p)
            off = (1 - _ease(p)) * 90
            dy, dx = (off, 0) if kind == "up" else (0, off if kind == "right" else -off)
        if L.get("until") is not None and t > float(L["until"]):
            alpha *= 1 - _ease((t - float(L["until"])) / 0.3)
            if alpha <= 0.01:
                return None
        if L.get("kf"):
            kf = L["kf"]
            if t <= kf[0][0]:
                k0 = k1 = kf[0]
                q = 0
            elif t >= kf[-1][0]:
                k0 = k1 = kf[-1]
                q = 0
            else:
                j = next(j for j in range(len(kf) - 1) if kf[j][0] <= t <= kf[j + 1][0])
                k0, k1 = kf[j], kf[j + 1]
                q = _ease((t - k0[0]) / max(k1[0] - k0[0], 1e-3))
            v = [k0[m] + (k1[m] - k0[m]) * q for m in range(1, 6)]
            sc, cx, cy, rt, al = v
            w2, h2 = max(2, int(im.width * sc)), max(2, int(im.height * sc))
            img = im.resize((w2, h2), Image.BILINEAR)
            if rt:
                img = img.rotate(rt, resample=Image.BICUBIC, expand=True)
            return img, (int(W * cx - img.width / 2), int(H * cy - img.height / 2)), alpha * al
        if kind == "wipe" and p < 1:
            bb = im.getbbox() or (0, 0, W, H)
            cut = int(bb[0] + (bb[2] - bb[0]) * _ease(p))
            img = im.copy()
            ImageDraw.Draw(img).rectangle([cut, 0, W, H], fill=(0, 0, 0, 0))
            return img, (0, 0), 1.0
        if scale != 1.0 or dx or dy:
            bb = im.getbbox() or (0, 0, W, H)
            cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
            part = im.crop(bb)
            w2, h2 = max(2, int(part.width * scale)), max(2, int(part.height * scale))
            part = part.resize((w2, h2), Image.BILINEAR)
            return part, (int(cx - w2 / 2 + dx), int(cy - h2 / 2 + dy)), alpha
        return im, (0, 0), alpha

    def frame(self, i: int) -> np.ndarray:
        t = i / 30
        fr = self.bg_frame(i)
        for L in self.layers:
            r = self.layer_at(L, t)
            if not r:
                continue
            img, pos, alpha = r
            if alpha < 0.999:
                img = img.copy()
                img.putalpha(img.getchannel("A").point(lambda v, a=alpha: int(v * a)))
            fr.alpha_composite(img, (max(pos[0], 0), max(pos[1], 0)),
                               (max(-pos[0], 0), max(-pos[1], 0)))
        a = np.asarray(fr.convert("RGB")).astype(np.float32)
        vhs = self.spec.get("vhs")
        if vhs and vhs[0] <= t <= vhs[1]:
            rng = np.random.default_rng(i)
            a = a * 0.75 + 10
            for _ in range(5):
                y0 = int(rng.uniform(0, H - 40))
                hh = int(rng.uniform(6, 40))
                shift = int(rng.uniform(-60, 60))
                a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], shift, axis=1) * 0.8 + rng.uniform(40, 90)
            a += rng.normal(0, 14, (H, W, 1))
            band = int((t * 900) % H)
            a[band:band + 60] += 35
        if self.grain is not None:
            g = self.grain[i % len(self.grain)]
            g = np.asarray(Image.fromarray(g).resize((W, H), Image.NEAREST))   # mode F 放大
            a += g[..., None]
        return a.clip(0, 255).astype(np.uint8)


def render_scene(spec: dict) -> str:
    out = P(spec["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    sc = Scene(spec)
    dur = sc.n / 30
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", "30", "-i", "-", "-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
           "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-shortest", "-movflags", "+faststart", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(sc.n):
        p.stdin.write(sc.frame(i).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"合成失敗：{out}")
    return f"{spec.get('name', out.stem)} {dur:.2f}s → {out}"


# ───────────────────────── 指令

def _load(path: str) -> list[dict]:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    return d if isinstance(d, list) else d.get("items", [])


def demo():
    out = "data/cards/notebook_demo"
    photo = next((ROOT / "assets/scenes/keria/photos").glob("*.jpg"), None)
    specs = [
        {"type": "cover", "out": f"{out}/cover.png"},
        {"type": "closed", "out": f"{out}/closed.png", "no": "No.02", "subject": "Peyz"},
        {"type": "chapter", "out": f"{out}/chapter.png", "num": "Chapter 1", "text": "他從哪裡來？"},
        {"type": "data", "out": f"{out}/data.png", "kicker": "2020 LCK 春季　季後賽第二輪", "big": "DRX 1–3 *T1*"},
        {"type": "quote", "out": f"{out}/quote.png", "text": "像在看*天上的人*", "who": "Keria", "tag": "轉述"},
        {"type": "lineup", "out": f"{out}/lineup.png", "names": ["Zeus", "Oner", "Faker", "Peyz", "Keria"], "red": ["Zeus"]},
        {"type": "tactic", "out": f"{out}/tactic.png", "dot": {"xy": [0.42, 0.55], "label": "Faker"},
         "arrow": {"from": [0.92, 0.15], "to": [0.44, 0.53], "bend": 0.12, "label": "Ruler 法洛士大招"}, "note": "2017 決賽．第 3 局"},
        {"type": "opinion1", "out": f"{out}/opinion1.png"},
        {"type": "opinion2", "out": f"{out}/opinion2.png"},
        {"type": "summary", "out": f"{out}/summary.png", "text": "他輸掉過最痛的一場決賽，然後用三年，把它寫成了*開頭*。"},
        {"type": "comment", "out": f"{out}/comment.png", "question": "2027 年，T1 補得上那座 MSI 嗎？", "options": ["補得上", "補不上"]},
        {"type": "pins", "out": f"{out}/pins.png", "pins": [{"date": "11/16", "text": "DRX 合意解約"}, {"date": "11/18", "text": "T1 官宣"}], "gap": "*2 天*"},
        {"type": "vs", "out": f"{out}/vs.png", "left": {"who": "Keria", "text": "DRX 進決賽，我一定贏"},
         "right": {"who": "Deft", "text": "是他兌現承諾的時候了"}, "tag": "英譯"},
        {"type": "overlay", "out": f"{out}/overlay.png", "bg": "desk",
         "items": [{"kind": "sticky", "text": "Keria\n本名 Ryu Min-seok", "xy": [0.25, 0.3]},
                   {"kind": "anchor", "text": "18–0", "xy": [0.7, 0.3]}, {"kind": "hand", "text": "4 歲", "color": "red", "size": 120, "xy": [0.3, 0.7]},
                   {"kind": "icon", "icon": "crt", "xy": [0.6, 0.7]}, {"kind": "icon", "icon": "trophy", "xy": [0.8, 0.7]},
                   {"kind": "strip", "year": "2022"}]},
    ]
    if photo:
        specs.append({"type": "polaroid", "out": f"{out}/polaroid.png", "paper_page": True,
                      "photos": [{"path": str(photo), "box": [0.5, 0.5, 0.36], "caption": "2022．釜山"}]})
    for s in specs:
        print(draw_card(s))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["cards", "scene", "demo"])
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--only")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.cmd == "demo":
        demo()
        return
    items = _load(a.spec)
    if a.only:
        keep = set(a.only.split(","))
        items = [x for x in items if x.get("name") in keep]
    if a.cmd == "cards":
        for s in items:
            print(draw_card(s))
    else:
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            for msg in ex.map(render_scene, items):
                print(msg, flush=True)


if __name__ == "__main__":
    main()
