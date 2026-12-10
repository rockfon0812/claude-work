"""繪圖基礎：超取樣畫布、形狀遮罩、描邊＋柔和陰影上色、文字貼圖、緩動函數。"""
from __future__ import annotations

import math
import re
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from common import load_config

# ---------- 緩動 ----------


def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else b if x > b else x


def ease_out(x: float) -> float:
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x: float) -> float:
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out_back(x: float, s: float = 1.6) -> float:
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


# ---------- 字型與文字 ----------

_CFG = load_config()
FONT_BOLD = _CFG.get("font_bold", "C:/Windows/Fonts/msjhbd.ttc")
FONT_REG = FONT_BOLD.replace("msjhbd", "msjh") if "msjhbd" in FONT_BOLD else FONT_BOLD


@lru_cache(maxsize=64)
def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size))


@lru_cache(maxsize=4096)
def text_sprite(text: str, size: int, fill=(255, 255, 255), stroke: int = 0, stroke_fill=(0, 0, 0),
                bold: bool = True) -> Image.Image:
    """一行文字的 RGBA 貼圖（裁到字的範圍，左上角對齊字的基準框）。快取：同樣的字只畫一次。"""
    f = font(size, bold)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    asc, desc = f.getmetrics()
    w = max(1, r - min(l, 0) + 2)
    h = max(1, asc + desc + stroke * 2 + 2)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-min(l, 0) + 1, stroke + 1), text, font=f, fill=tuple(fill),
                            stroke_width=stroke, stroke_fill=tuple(stroke_fill))
    return im


def text_width(text: str, size: int, bold: bool = True) -> int:
    return int(font(size, bold).getlength(text))


BREAK_AFTER = set("，、：；。！？）」』,.;:!?) ")
NO_LINE_START = set("，。、！？；：」』）,.!?;:)%％")
UNITS = set("年月日點%％億萬兆元倍次")


NUM_RUN = re.compile(r"\d[\d.,]*\s*[年月日點%％億萬兆元倍次](?:\s*\d[\d.,]*\s*[年月日點%％億萬兆元倍次])*")


def _tokens(text: str) -> list[str]:
    """切成不可拆的單位：英數字整串（含小數點、斜線）一起；日期與「數字＋單位」整串
    （例「1992 年 9 月 16 日」「10 億」「15%」）一起。"""
    toks: list[str] = []
    pos = 0
    for m in NUM_RUN.finditer(text):
        toks += _tokens_plain(text[pos:m.start()])
        toks.append(m.group(0))
        pos = m.end()
    toks += _tokens_plain(text[pos:])
    # 行首禁則：標點黏在前一個單位後面
    out: list[str] = []
    for t in toks:
        if out and t in NO_LINE_START:
            out[-1] += t
        else:
            out.append(t)
    return out


def _tokens_plain(text: str) -> list[str]:
    toks: list[str] = []
    buf = ""
    for ch in text:
        if ch.isascii() and (ch.isalnum() or ch in ".,%$-/'&+"):
            buf += ch
            continue
        if buf:
            toks.append(buf)
            buf = ""
        toks.append(ch)
    if buf:
        toks.append(buf)
    return toks


def _dp_lines(tokens: list[str], size: int, max_w: int, bold: bool) -> list[list[str]]:
    """一段（不含換行）用動態規劃找最好的斷點：每行不超寬；在標點／空白後斷最便宜；
    中文字中間斷要加罰；行太短（≤2 字）重罰；各行長度越平均越好。"""
    n = len(tokens)
    if n == 0:
        return [[]]
    widths = [text_width(t, size, bold) for t in tokens]
    pre = [0.0]
    for w in widths:
        pre.append(pre[-1] + w)
    INF = float("inf")
    best = [INF] * (n + 1)
    back = [0] * (n + 1)
    best[0] = 0.0
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            seg = tokens[i:j]
            # 行首行尾空白不算寬
            w = pre[j] - pre[i]
            if seg and seg[-1] == " ":
                w -= widths[j - 1]
            if seg and seg[0] == " ":
                w -= widths[i]
            if w > max_w and j - i > 1:
                break
            if best[i] == INF:
                continue
            nchar = len("".join(seg).strip(" ，。、！？；："))
            last = j == n
            slack = (max_w - w) / max_w
            cost = (slack ** 2) * (0.3 if last else 1.0) * 4
            if not last:
                prev = tokens[j - 1]
                cost += 0.0 if prev[-1] in BREAK_AFTER else 6.0
                if tokens[j][-1] in BREAK_AFTER and len(tokens[j]) == 2:   # 下一行開頭只剩「受，」這種孤字
                    cost += 5.0
            if nchar <= 2 and n > 2:
                cost += 50.0
            c = best[i] + cost + 1.0   # 每多一行加一點，避免無謂地多斷
            if c < best[j]:
                best[j], back[j] = c, i
    out, j = [], n
    while j > 0:
        i = back[j]
        out.append(tokens[i:j])
        j = i
    return out[::-1]


def wrap(text: str, size: int, max_w: int, bold: bool = True) -> list[str]:
    """依像素寬度換行（中文）：優先在標點或空白後斷；英數字串、數字＋單位不拆；
    不留只有 1–2 個字的行；各行長度盡量平均。文字裡的 \n 是強制換行。"""
    lines: list[str] = []
    for para in text.split("\n"):
        toks = _tokens(para)
        for ln in _dp_lines(toks, size, max_w, bold):
            lines.append("".join(ln).strip())
    return lines


def text_block(lines: list[str], size: int, fill=(255, 255, 255), align: str = "left", spacing: float = 1.35,
               stroke: int = 0, stroke_fill=(0, 0, 0), bold: bool = True) -> Image.Image:
    sprites = [text_sprite(s, size, tuple(fill), stroke, tuple(stroke_fill), bold) for s in lines]
    lh = int(size * spacing)
    w = max((s.width for s in sprites), default=1)
    h = lh * (len(sprites) - 1) + (sprites[-1].height if sprites else 1)
    im = Image.new("RGBA", (w, max(h, 1)), (0, 0, 0, 0))
    for i, s in enumerate(sprites):
        x = 0 if align == "left" else (w - s.width) // 2 if align == "center" else w - s.width
        im.alpha_composite(s, (x, i * lh))
    return im


# ---------- 影像小工具 ----------


def with_alpha(img: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return img
    im = img.copy()
    if a <= 0.001:
        im.putalpha(0)
        return im
    arr = np.asarray(im).copy()
    arr[..., 3] = (arr[..., 3].astype(np.uint16) * int(a * 256) >> 8).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def paste(dst: Image.Image, src: Image.Image, x: float, y: float) -> None:
    """把 RGBA 貼到 dst（RGB 或 RGBA），自動處理超出邊界。"""
    x, y = int(round(x)), int(round(y))
    if x >= dst.width or y >= dst.height or x + src.width <= 0 or y + src.height <= 0:
        return
    if x < 0 or y < 0 or x + src.width > dst.width or y + src.height > dst.height:
        cx0, cy0 = max(0, -x), max(0, -y)
        cx1, cy1 = min(src.width, dst.width - x), min(src.height, dst.height - y)
        src = src.crop((cx0, cy0, cx1, cy1))
        x, y = x + cx0, y + cy0
    if dst.mode == "RGBA":
        dst.alpha_composite(src, (x, y))
    else:
        dst.paste(src, (x, y), src)


def rounded_rect(size: tuple[int, int], radius: int, fill, outline=None, width: int = 0, ss: int = 3) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius * ss, fill=tuple(fill),
                                         outline=tuple(outline) if outline else None, width=width * ss)
    return im.resize((w, h), Image.LANCZOS)


def drop_shadow(img: Image.Image, offset=(0, 10), blur: int = 18, opacity: float = 0.35) -> Image.Image:
    """回傳加了陰影的新貼圖（四周留白 blur*2）。"""
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1]))
    out = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: int(v * opacity))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255))
    sh.putalpha(a)
    out.alpha_composite(sh, (pad + offset[0], pad + offset[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(img, (pad, pad))
    return out


def vgradient(size, top, bottom) -> Image.Image:
    w, h = size
    t = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - t) + np.array(bottom)[None, None, :] * t)
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB" if len(top) == 3 else "RGBA")


# ---------- 角色用：超取樣形狀畫布 ----------


class Sketch:
    """以「單位座標」作畫的超取樣畫布。k＝每單位幾個像素（已含超取樣倍率）。"""

    def __init__(self, w_units: float, h_units: float, px_per_unit: float, ss: int = 3):
        self.ss = ss
        self.k = px_per_unit * ss
        self.size = (int(round(w_units * self.k)), int(round(h_units * self.k)))

    def mask(self) -> Image.Image:
        return Image.new("L", self.size, 0)

    def pt(self, x: float, y: float) -> tuple[float, float]:
        return (x * self.k, y * self.k)

    # 形狀：都畫在 L 遮罩上（255＝填滿）
    def ellipse(self, m: Image.Image, cx, cy, rx, ry, angle: float = 0.0, fill: int = 255) -> Image.Image:
        d = ImageDraw.Draw(m)
        if angle == 0:
            k = self.k
            d.ellipse(((cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k), fill=fill)
        else:
            a = math.radians(angle)
            pts = []
            for i in range(120):
                th = 2 * math.pi * i / 120
                x, y = rx * math.cos(th), ry * math.sin(th)
                pts.append(self.pt(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
            d.polygon(pts, fill=fill)
        return m

    def poly(self, m: Image.Image, pts, fill: int = 255) -> Image.Image:
        ImageDraw.Draw(m).polygon([self.pt(*p) for p in pts], fill=fill)
        return m

    def stroke(self, m: Image.Image, pts, width: float, fill: int = 255) -> Image.Image:
        """圓頭圓角的粗線（手臂、眉毛、嘴線）。"""
        d = ImageDraw.Draw(m)
        P = [self.pt(*p) for p in pts]
        w = width * self.k
        if len(P) > 1:
            d.line(P, fill=fill, width=max(1, int(round(w))), joint="curve")
        r = w / 2
        for x, y in P:
            d.ellipse((x - r, y - r, x + r, y + r), fill=fill)
        return m

    def curve(self, m: Image.Image, ctrl, width: float, n: int = 40, fill: int = 255) -> Image.Image:
        return self.stroke(m, bezier(ctrl, n), width, fill)

    def blob(self, m: Image.Image, ctrl_loop, n: int = 30, fill: int = 255) -> Image.Image:
        """封閉的平滑形狀：ctrl_loop 是一串點，用 Catmull-Rom 連成曲線。"""
        return self.poly(m, catmull_closed(ctrl_loop, n), fill)


def bezier(ctrl, n: int = 40):
    ctrl = [tuple(p) for p in ctrl]
    out = []
    for i in range(n + 1):
        t = i / n
        pts = ctrl
        while len(pts) > 1:
            pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pts, pts[1:])]
        out.append(pts[0])
    return out


def catmull_closed(pts, n: int = 20):
    out = []
    L = len(pts)
    for i in range(L):
        p0, p1, p2, p3 = pts[(i - 1) % L], pts[i], pts[(i + 1) % L], pts[(i + 2) % L]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    return out


def _shift(m: Image.Image, dx: int, dy: int) -> Image.Image:
    out = Image.new("L", m.size, 0)
    out.paste(m, (dx, dy))
    return out


def dilate(m: Image.Image, r: float) -> Image.Image:
    """把遮罩往外長 r 像素（用模糊＋門檻近似，速度快、邊緣圓順）。"""
    if r <= 0:
        return m
    b = m.filter(ImageFilter.GaussianBlur(r / 2.0))
    lut = [0 if v < 3 else 255 if v > 9 else int((v - 3) * 255 / 6) for v in range(256)]
    return b.point(lut)


def render_part(sk: Sketch, mask: Image.Image, fill, outline=None, ow: float = 0.0, shade=None, light=None,
                shade_amt: float = 0.55, light_amt: float = 0.45, depth: float = 26.0, soft: float = 14.0,
                layer: Image.Image | None = None) -> Image.Image:
    """把一個形狀上色：外描邊（ow 單位）＋底色＋右下陰影＋左上亮面，疊到 layer（同尺寸 RGBA）上並回傳。"""
    if layer is None:
        layer = Image.new("RGBA", sk.size, (0, 0, 0, 0))
    bb = mask.getbbox()
    if not bb:
        return layer
    pad = int((ow + depth + soft) * sk.k) + 4
    x0, y0 = max(0, bb[0] - pad), max(0, bb[1] - pad)
    x1, y1 = min(sk.size[0], bb[2] + pad), min(sk.size[1], bb[3] + pad)
    m = mask.crop((x0, y0, x1, y1))
    part = Image.new("RGBA", m.size, (0, 0, 0, 0))
    if outline is not None and ow > 0:
        om = dilate(m, ow * sk.k)
        part.paste(Image.new("RGBA", m.size, tuple(outline) + (255,)), (0, 0), om)
    part.paste(Image.new("RGBA", m.size, tuple(fill) + (255,)), (0, 0), m)
    d = int(depth * sk.k)
    s = soft * sk.k
    if shade is not None and shade_amt > 0:
        # 右下緣：形狀減去往左上平移的自己 → 模糊 → 夾在形狀內
        rim = Image.eval(_shift(m, -d, -int(d * 1.2)), lambda v: 255 - v)
        rim = np.minimum(np.asarray(rim), np.asarray(m))
        rim = Image.fromarray(rim).filter(ImageFilter.GaussianBlur(s))
        rim = np.minimum(np.asarray(rim, dtype=np.float32) * shade_amt, np.asarray(m, dtype=np.float32))
        part.paste(Image.new("RGBA", m.size, tuple(shade) + (255,)), (0, 0), Image.fromarray(rim.astype(np.uint8)))
    if light is not None and light_amt > 0:
        rim = Image.eval(_shift(m, int(d * 0.8), int(d * 1.1)), lambda v: 255 - v)
        rim = np.minimum(np.asarray(rim), np.asarray(m))
        rim = Image.fromarray(rim).filter(ImageFilter.GaussianBlur(s))
        rim = np.minimum(np.asarray(rim, dtype=np.float32) * light_amt, np.asarray(m, dtype=np.float32))
        part.paste(Image.new("RGBA", m.size, tuple(light) + (255,)), (0, 0), Image.fromarray(rim.astype(np.uint8)))
    layer.alpha_composite(part, (x0, y0))
    return layer


def ink(sk: Sketch, mask: Image.Image, color, alpha: float = 1.0, layer: Image.Image | None = None) -> Image.Image:
    """單色填滿（沒有描邊與陰影），用於線條、高光、細節。"""
    if layer is None:
        layer = Image.new("RGBA", sk.size, (0, 0, 0, 0))
    bb = mask.getbbox()
    if not bb:
        return layer
    m = mask.crop(bb)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    part = Image.new("RGBA", m.size, tuple(color) + (255,))
    part.putalpha(m)
    layer.alpha_composite(part, bb[:2])
    return layer
