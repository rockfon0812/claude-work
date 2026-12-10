"""可重複使用的背景場景（靜態，一個場景只畫一次）：

- study    溫暖書房：書櫃、黑板、檯燈、盆栽、木地板（黑板區給圖表用）
- board    黑板特寫（整面黑板，適合放大型圖表或時間軸）
- trading  交易大廳：一排排行情螢幕、紅綠K線、跑馬燈底座
- gradient 純色漸層＋淡網點（資訊圖表用），可自訂 colors

每個背景都依畫布寬高（16:9 或 9:16）自動排版。`board_box(name, W, H)` 回傳黑板／主要內容區（正規化座標），
場景 JSON 可以用 "box": "board" 把圖表放在黑板上。
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .gfx import vgradient

SS = 2


def _canvas(W, H, top, bottom):
    return vgradient((W * SS, H * SS), top, bottom).convert("RGB")


def _down(img: Image.Image, W: int, H: int) -> Image.Image:
    return img.resize((W, H), Image.LANCZOS)


def _vignette(img: Image.Image, strength: float = 0.35, warm=(0, 0, 0)) -> Image.Image:
    W, H = img.size
    y, x = np.ogrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    a = np.clip((d - 0.35) / 0.65, 0, 1) ** 1.6 * strength
    arr = np.asarray(img).astype(np.float32)
    arr = arr * (1 - a[..., None]) + np.array(warm, dtype=np.float32) * a[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


def _glow(img: Image.Image, cx, cy, r, color, alpha=0.35) -> Image.Image:
    W, H = img.size
    y, x = np.ogrid[0:H, 0:W]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 2 * alpha
    arr = np.asarray(img).astype(np.float32)
    arr = arr * (1 - a[..., None]) + np.array(color, dtype=np.float32) * a[..., None]
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))


# ---------------------------------------------------------------- 版面


def layout(name: str, W: int, H: int) -> dict:
    """各背景的主要區塊（正規化座標 x0,y0,x1,y1）。"""
    port = H > W
    if name == "study":
        if port:
            return {"board": (0.07, 0.10, 0.93, 0.47), "shelf": (0.0, 0.50, 0.30, 0.86), "floor": 0.86}
        return {"board": (0.40, 0.09, 0.95, 0.66), "shelf": (0.02, 0.10, 0.24, 0.82), "floor": 0.82}
    if name == "board":
        return {"board": (0.04, 0.06, 0.96, 0.84) if not port else (0.05, 0.05, 0.95, 0.80), "floor": 1.0}
    if name == "trading":
        return {"board": (0.38, 0.10, 0.96, 0.70) if not port else (0.06, 0.10, 0.94, 0.48), "floor": 0.80}
    return {"board": (0.38, 0.10, 0.95, 0.75) if not port else (0.06, 0.10, 0.94, 0.50), "floor": 1.0}


def board_box(name: str, W: int, H: int) -> tuple[float, float, float, float]:
    x0, y0, x1, y1 = layout(name, W, H)["board"]
    return (x0, y0, x1 - x0, y1 - y0)


# ---------------------------------------------------------------- 書房


def _bookshelf(d: ImageDraw.ImageDraw, x0, y0, x1, y1, rnd: random.Random) -> None:
    wood, dark = (120, 78, 46), (78, 48, 28)
    d.rectangle((x0, y0, x1, y1), fill=dark)
    t = (x1 - x0) * 0.06
    d.rectangle((x0, y0, x0 + t, y1), fill=wood)
    d.rectangle((x1 - t, y0, x1, y1), fill=wood)
    d.rectangle((x0, y0, x1, y0 + t), fill=wood)
    n = 4
    inner_h = (y1 - y0 - t) / n
    palette = [(150, 40, 40), (40, 70, 120), (60, 110, 70), (190, 150, 70), (110, 60, 110), (200, 110, 60),
               (70, 80, 90), (160, 130, 100), (30, 90, 100)]
    for i in range(n):
        sy = y0 + t + inner_h * (i + 1)
        d.rectangle((x0, sy - t * 0.7, x1, sy), fill=wood)
        d.line((x0 + t, sy - t * 0.7, x1 - t, sy - t * 0.7), fill=(150, 104, 66), width=SS * 2)
        x = x0 + t + 4 * SS
        while x < x1 - t - 30 * SS:
            bw = rnd.uniform(0.045, 0.09) * (x1 - x0)
            bh = rnd.uniform(0.62, 0.92) * (inner_h - t)
            if rnd.random() < 0.08:   # 一本斜靠
                d.polygon([(x, sy - t * 0.7), (x + bw, sy - t * 0.7), (x + bw + bh * 0.35, sy - t * 0.7 - bh * 0.94),
                           (x + bh * 0.35, sy - t * 0.7 - bh * 0.94)], fill=rnd.choice(palette))
                x += bw + bh * 0.4
                continue
            c = rnd.choice(palette)
            d.rectangle((x, sy - t * 0.7 - bh, x + bw, sy - t * 0.7), fill=c)
            hl = tuple(min(255, v + 50) for v in c)
            d.rectangle((x + bw * 0.15, sy - t * 0.7 - bh * 0.85, x + bw * 0.85, sy - t * 0.7 - bh * 0.8), fill=hl)
            d.rectangle((x + bw * 0.15, sy - t * 0.7 - bh * 0.25, x + bw * 0.85, sy - t * 0.7 - bh * 0.2), fill=hl)
            x += bw + rnd.uniform(1, 4) * SS
            if rnd.random() < 0.1:
                x += bw * 1.5


def _blackboard(img: Image.Image, x0, y0, x1, y1, rnd: random.Random, chalk=True) -> None:
    d = ImageDraw.Draw(img)
    fw = max(10 * SS, (x1 - x0) * 0.025)
    d.rounded_rectangle((x0 - fw, y0 - fw, x1 + fw, y1 + fw), radius=fw * 0.6, fill=(112, 74, 42))
    d.rounded_rectangle((x0 - fw * 0.45, y0 - fw * 0.45, x1 + fw * 0.45, y1 + fw * 0.45), radius=fw * 0.4,
                        fill=(140, 96, 58))
    board = vgradient((int(x1 - x0), int(y1 - y0)), (46, 78, 64), (34, 60, 50))
    # 粉筆灰：淡淡的擦拭痕跡
    if chalk:
        smudge = Image.new("L", board.size, 0)
        sd = ImageDraw.Draw(smudge)
        for _ in range(14):
            cx, cy = rnd.uniform(0, board.width), rnd.uniform(0, board.height)
            rw, rh = rnd.uniform(0.1, 0.35) * board.width, rnd.uniform(0.04, 0.12) * board.height
            sd.ellipse((cx - rw, cy - rh, cx + rw, cy + rh), fill=rnd.randint(10, 26))
        smudge = smudge.filter(ImageFilter.GaussianBlur(28 * SS))
        board.paste(Image.new("RGB", board.size, (200, 210, 205)), (0, 0), smudge)
    img.paste(board, (int(x0), int(y0)))
    # 粉筆槽
    d.rectangle((x0 - fw * 0.2, y1 + fw * 0.45, x1 + fw * 0.2, y1 + fw * 1.1), fill=(96, 62, 36))
    for i in range(3):
        cx = x0 + (x1 - x0) * (0.12 + 0.05 * i)
        d.rounded_rectangle((cx, y1 + fw * 0.2, cx + fw * 1.6, y1 + fw * 0.55), radius=fw * 0.15,
                            fill=[(245, 245, 240), (250, 220, 120), (240, 160, 160)][i])


def study(W: int, H: int, seed: int = 3) -> Image.Image:
    rnd = random.Random(seed)
    L = layout("study", W, H)
    img = _canvas(W, H, (238, 222, 194), (222, 200, 166))
    w, h = img.size
    d = ImageDraw.Draw(img)
    # 壁紙直條紋
    for x in range(0, w, 46 * SS):
        d.rectangle((x, 0, x + 18 * SS, h), fill=(232, 214, 184))
    # 護牆板
    fy = L["floor"] * h
    wy = fy - h * (0.16 if W > H else 0.10)
    d.rectangle((0, wy, w, fy), fill=(150, 100, 62))
    d.rectangle((0, wy, w, wy + 10 * SS), fill=(120, 78, 46))
    pw = 260 * SS
    for x in range(int(20 * SS), w, pw):
        d.rounded_rectangle((x, wy + 26 * SS, x + pw - 40 * SS, fy - 18 * SS), radius=8 * SS, outline=(126, 82, 50),
                            width=4 * SS)
    # 木地板
    d.rectangle((0, fy, w, h), fill=(124, 82, 50))
    for i, y in enumerate(np.linspace(fy, h, 6)):
        d.line((0, y, w, y), fill=(104, 66, 38), width=2 * SS)
        off = (i * 173 * SS) % (300 * SS)
        for x in range(-off, w, 300 * SS):
            d.line((x, y, x, y + (h - fy) / 5), fill=(104, 66, 38), width=2 * SS)
    d.rectangle((0, fy, w, fy + 8 * SS), fill=(90, 56, 32))
    # 書櫃
    sx0, sy0, sx1, sy1 = L["shelf"]
    _bookshelf(d, sx0 * w, sy0 * h, sx1 * w, min(sy1 * h, fy + 4 * SS), rnd)
    # 黑板
    bx0, by0, bx1, by1 = L["board"]
    _blackboard(img, bx0 * w, by0 * h, bx1 * w, by1 * h, rnd)
    d = ImageDraw.Draw(img)
    # 牆上的時鐘（橫式）／盆栽
    if W > H:
        cx, cy, r = 0.32 * w, 0.17 * h, 0.045 * h
        d.ellipse((cx - r * 1.12, cy - r * 1.12, cx + r * 1.12, cy + r * 1.12), fill=(120, 78, 46))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 244, 230))
        for k in range(12):
            a = k * math.pi / 6
            d.line((cx + math.cos(a) * r * 0.78, cy + math.sin(a) * r * 0.78, cx + math.cos(a) * r * 0.9,
                    cy + math.sin(a) * r * 0.9), fill=(80, 60, 40), width=3 * SS)
        d.line((cx, cy, cx + r * 0.45, cy - r * 0.35), fill=(60, 40, 30), width=5 * SS)
        d.line((cx, cy, cx - r * 0.1, cy - r * 0.7), fill=(60, 40, 30), width=4 * SS)
        px, py = 0.975 * w, fy
    else:
        px, py = 0.88 * w, fy
    # 盆栽
    pot_w = 0.05 * max(w, h) * (0.9 if W > H else 1.1)
    d.polygon([(px - pot_w * 0.5, py - pot_w * 0.9), (px + pot_w * 0.5, py - pot_w * 0.9),
               (px + pot_w * 0.38, py), (px - pot_w * 0.38, py)], fill=(176, 92, 60))
    d.rectangle((px - pot_w * 0.55, py - pot_w * 1.0, px + pot_w * 0.55, py - pot_w * 0.86), fill=(150, 74, 46))
    for k in range(9):
        a = math.radians(-160 + k * 17)
        ln = pot_w * rnd.uniform(1.0, 1.7)
        lx, ly = px + math.cos(a) * ln, py - pot_w * 1.0 + math.sin(a) * ln
        d.line((px, py - pot_w, lx, ly), fill=(60, 110, 60), width=3 * SS)
        d.ellipse((lx - pot_w * 0.22, ly - pot_w * 0.12, lx + pot_w * 0.22, ly + pot_w * 0.12),
                  fill=(70, 130, 70) if k % 2 else (90, 150, 80))
    # 暖色燈光
    img = _glow(img, 0.15 * w, 0.0, 0.9 * max(w, h), (255, 236, 200), 0.25)
    img = _vignette(img, 0.32, (60, 36, 20))
    return _down(img, W, H)


def board(W: int, H: int, seed: int = 5) -> Image.Image:
    rnd = random.Random(seed)
    img = _canvas(W, H, (150, 104, 66), (120, 80, 48))
    w, h = img.size
    x0, y0, x1, y1 = layout("board", W, H)["board"]
    _blackboard(img, x0 * w, y0 * h, x1 * w, y1 * h, rnd)
    img = _vignette(img, 0.3, (40, 24, 12))
    return _down(img, W, H)


# ---------------------------------------------------------------- 交易大廳


def _mini_chart(d, x0, y0, x1, y1, rnd, up: bool) -> None:
    n = 26
    vals = [0.5]
    for _ in range(n - 1):
        vals.append(min(0.95, max(0.05, vals[-1] + rnd.uniform(-0.09, 0.09) + (0.012 if up else -0.012))))
    col = (60, 220, 120) if up else (240, 80, 80)
    # 蠟燭
    cw = (x1 - x0) / n
    for i, v in enumerate(vals):
        x = x0 + i * cw + cw * 0.2
        o = vals[i - 1] if i else v
        hi, lo = max(o, v), min(o, v)
        c = (60, 200, 110) if v >= o else (230, 80, 80)
        ya, yb = y1 - hi * (y1 - y0), y1 - lo * (y1 - y0)
        d.line((x + cw * 0.3, ya - 6 * SS, x + cw * 0.3, yb + 6 * SS), fill=c, width=SS)
        d.rectangle((x, ya, x + cw * 0.6, max(yb, ya + 2 * SS)), fill=c)
    pts = [(x0 + i * cw + cw * 0.5, y1 - v * (y1 - y0)) for i, v in enumerate(vals)]
    d.line(pts, fill=col + (255,), width=2 * SS)


def trading(W: int, H: int, seed: int = 11) -> Image.Image:
    rnd = random.Random(seed)
    img = _canvas(W, H, (14, 22, 44), (8, 12, 26))
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    # 背景光點
    for _ in range(60):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * 0.7), rnd.uniform(4, 18) * SS
        d.ellipse((x - r, y - r, x + r, y + r), fill=(80, 140, 255, rnd.randint(10, 30)))
    port = H > W
    cols, rows = (5, 3) if not port else (3, 5)
    top, bot = 0.06 * h, (0.64 if not port else 0.70) * h
    gap = 0.012 * w
    sw = (w - gap * (cols + 1)) / cols
    sh = (bot - top - gap * (rows - 1)) / rows
    for r in range(rows):
        for c in range(cols):
            x0 = gap + c * (sw + gap)
            y0 = top + r * (sh + gap)
            d.rounded_rectangle((x0, y0, x0 + sw, y0 + sh), radius=8 * SS, fill=(24, 30, 40), outline=(60, 70, 90),
                                width=2 * SS)
            ix0, iy0, ix1, iy1 = x0 + 10 * SS, y0 + 10 * SS, x0 + sw - 10 * SS, y0 + sh - 10 * SS
            d.rectangle((ix0, iy0, ix1, iy1), fill=(10, 16, 28))
            for k in range(1, 4):   # 格線
                yy = iy0 + (iy1 - iy0) * k / 4
                d.line((ix0, yy, ix1, yy), fill=(40, 52, 70), width=SS)
            _mini_chart(d, ix0 + 6 * SS, iy0 + 22 * SS, ix1 - 6 * SS, iy1 - 8 * SS, rnd, rnd.random() < 0.45)
            for k in range(3):   # 假的數字列（色塊）
                d.rectangle((ix0 + 6 * SS + k * 40 * SS, iy0 + 6 * SS, ix0 + 36 * SS + k * 40 * SS, iy0 + 14 * SS),
                            fill=(90, 110, 140) if k else (230, 200, 90))
    img = img.filter(ImageFilter.GaussianBlur(1.6 * SS))   # 景深：背景略糊，前景字卡才清楚
    d = ImageDraw.Draw(img, "RGBA")
    # 跑馬燈底座（字由 ticker 元件動態畫）
    ty = (0.70 if not port else 0.745) * h
    d.rectangle((0, ty, w, ty + 0.055 * h), fill=(4, 6, 12))
    d.line((0, ty, w, ty), fill=(255, 190, 60), width=2 * SS)
    d.line((0, ty + 0.055 * h, w, ty + 0.055 * h), fill=(255, 190, 60), width=2 * SS)
    # 前景桌面
    fy = L_floor = (0.80 if not port else 0.84) * h
    d.rectangle((0, fy, w, h), fill=(20, 24, 34))
    d.polygon([(0, fy), (w, fy), (w, fy + 10 * SS), (0, fy + 10 * SS)], fill=(60, 70, 96))
    for k in range(3 if not port else 2):   # 桌上螢幕背影
        cx = w * (0.2 + 0.32 * k) if not port else w * (0.25 + 0.5 * k)
        d.rounded_rectangle((cx - 0.09 * w, fy - 0.035 * h, cx + 0.09 * w, fy - 0.003 * h), radius=6 * SS,
                            fill=(16, 18, 26), outline=(50, 56, 72), width=2 * SS)
    del L_floor
    img = _vignette(img, 0.45, (0, 0, 0))
    return _down(img, W, H)


# ---------------------------------------------------------------- 漸層


def gradient(W: int, H: int, colors=None, dots: bool = True) -> Image.Image:
    c0, c1 = (colors or [(28, 44, 86), (12, 18, 38)])[:2]
    img = Image.new("RGB", (W, H))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = np.clip((x / W) * 0.45 + (y / H) * 0.55, 0, 1)[..., None]
    arr = np.array(c0, dtype=np.float32) * (1 - t) + np.array(c1, dtype=np.float32) * t
    img = Image.fromarray(arr.astype(np.uint8))
    img = _glow(img, W * 0.75, H * 0.25, max(W, H) * 0.7, tuple(min(255, v + 60) for v in c0), 0.3)
    if dots:
        d = ImageDraw.Draw(img, "RGBA")
        step = max(W, H) // 48
        for yy in range(step // 2, H, step):
            for xx in range(step // 2, W, step):
                d.ellipse((xx - 1.5, yy - 1.5, xx + 1.5, yy + 1.5), fill=(255, 255, 255, 18))
    return img


BACKGROUNDS = {"study": study, "board": board, "trading": trading, "gradient": gradient}


def _realistic(img: Image.Image, name: str, seed: int = 1) -> Image.Image:
    """讓平面背景「落地」：柔和窗光、牆面細紋理、底片顆粒、輕微景深模糊（照片熊在前面才不突兀）。"""
    W, H = img.size
    rng = np.random.default_rng(seed)
    arr = np.asarray(img).astype(np.float32)
    lo = rng.normal(0, 1, (max(4, H // 90), max(4, W // 90))).astype(np.float32)
    lo = np.asarray(Image.fromarray(lo).resize((W, H), Image.BICUBIC))
    arr *= (1 + lo[..., None] * 0.035)          # 低頻斑駁（牆面、木頭的不均勻）
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if name == "trading":
        light = 1.0 - 0.10 * (yy / H)
        tint = np.array([0.98, 1.0, 1.04], np.float32)
    else:                                        # 左上暖光、右下稍暗
        light = 1.06 - 0.16 * ((xx / W) * 0.55 + (yy / H) * 0.45)
        tint = np.array([1.03, 1.0, 0.95], np.float32)
    arr *= light[..., None] * tint
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    out = out.filter(ImageFilter.GaussianBlur(max(1.6, min(W, H) / 330)))   # 景深：背景柔焦（熊在前景，清楚）
    grain = rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(np.asarray(out).astype(np.float32) + grain, 0, 255).astype(np.uint8))


def make(spec, W: int, H: int, realistic: bool = False) -> tuple[str, Image.Image]:
    """spec："study" 或 {"type": "gradient", "colors": [[r,g,b],[r,g,b]]}。回傳 (名稱, RGB 圖)。
    realistic=True：加上柔光、紋理、顆粒與景深（真實絨毛熊用；spec 寫 "realistic": false 可關）。"""
    if isinstance(spec, str):
        spec = {"type": spec}
    name = spec.get("type", "gradient")
    if name not in BACKGROUNDS:
        raise ValueError(f"未知的背景：{name}（可用：{', '.join(BACKGROUNDS)}）")
    if name == "gradient":
        cols = spec.get("colors")
        img = gradient(W, H, [tuple(c) for c in cols] if cols else None, spec.get("dots", True))
    else:
        img = BACKGROUNDS[name](W, H, spec.get("seed", 3))
    if realistic and spec.get("realistic", True):
        img = _realistic(img, name)
    return name, img
