"""真實絨毛熊（照片人偶）：把去背後的照片拆成頭、身體、左右手臂，用旋轉與小位移演出。

- 不畫卡通嘴、不畫眼皮；說話＝依旁白音量輕輕點頭、歪頭＋身體微晃（像被配音的布偶）。
- 姿勢：rest／point（右手舉起，手掌握細木教鞭指向黑板）／explain（右手微抬）／think（歪頭）／wave（右手舉高揮動）。
- 熊坐在書桌後面（照片下緣是裁切線，用桌子擋住），桌面有接觸陰影。
- 可選金屬細框圓眼鏡（glasses: true），依照片光線（左上逆光）畫反光與投影。

座標：去背圖 bear_full.png（983×1257）的像素座標；所有分件放在加了邊界的同一張「人偶畫布」上。
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import ROOT
from . import plush_cut
from .gfx import ease_in_out, paste

VERSION = "plush-v6"
DIR = ROOT / "assets" / "bear" / "plush"
PAD_L, PAD_T, PAD_R, PAD_B = 260, 420, 520, 0
DESK_CUT = 1035            # 去背圖 y：桌面線（以下被桌子擋住）
HEAD_PIVOT = (400, 470)
ARM_R_PIVOT = (640, 640)
ARM_L_PIVOT = (150, 540)
PAW_R = (712, 805)
# 頭與身體的分界（脖子，緞帶上緣）
NECK = [(0, 478), (140, 488), (250, 512), (330, 498), (410, 466), (470, 447), (560, 424), (640, 414), (983, 414)]
# 右手（畫面右側那隻，垂在身體旁）
ARM_R = [(612, 628), (652, 622), (704, 684), (736, 752), (740, 795), (720, 814), (684, 810), (662, 760),
         (648, 700), (628, 662)]
# 左手（畫面左側大手臂）
ARM_L = [(0, 560), (60, 505), (150, 480), (230, 505), (252, 600), (262, 700), (280, 800), (292, 900), (276, 975),
         (205, 1005), (100, 995), (25, 905), (0, 760)]

POSES = ("rest", "point", "explain", "think", "wave")


def _poly_mask(shape, pts, feather: float = 0.0, off=(0, 0)) -> np.ndarray:
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.array([(x + off[0], y + off[1]) for x, y in pts], np.int32)], 255)
    m = m.astype(np.float32) / 255
    if feather > 0:
        m = cv2.GaussianBlur(m, (0, 0), feather)
    return m


def _below_line(shape, pts, off=(0, 0), feather: float = 0.0, shift: float = 0.0) -> np.ndarray:
    """1＝在折線下方（y 較大）。"""
    H, W = shape
    xs = np.array([p[0] + off[0] for p in pts], np.float32)
    ys = np.array([p[1] + off[1] + shift for p in pts], np.float32)
    line = np.interp(np.arange(W), xs, ys)
    yy = np.arange(H)[:, None].astype(np.float32)
    d = yy - line[None, :]
    if feather <= 0:
        return (d > 0).astype(np.float32)
    return np.clip(0.5 + d / (2 * feather), 0, 1)


def _to_img(rgb: np.ndarray, a: np.ndarray) -> Image.Image:
    return Image.fromarray(np.dstack([rgb, np.clip(a * 255, 0, 255).astype(np.uint8)]), "RGBA")


def _crop(im: Image.Image):
    bb = im.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
    return im.crop(bb), bb[:2]


# ---------------------------------------------------------------- 配件


def draw_glasses(size, ox: int, oy: int, ss: int = 3) -> Image.Image:
    """金色細框圓眼鏡（3/4 側臉）。座標是去背圖座標＋(ox, oy) 位移。回傳同 size 的 RGBA。"""
    W, H = size
    L = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    sh = Image.new("L", (W * ss, H * ss), 0)
    k = ss

    def P(x, y):
        return ((x + ox) * k, (y + oy) * k)

    def ell(cx, cy, rx, ry, ang, n=90):
        a = math.radians(ang)
        out = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append(P(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        return out

    near = (386, 259, 60, 56, 10)
    far = (488, 238, 29, 48, 4)
    d = ImageDraw.Draw(L)
    ds = ImageDraw.Draw(sh)
    wire = 5.0 * k
    # 鏡片：極淡的反光底色＋斜向反光條
    for cx, cy, rx, ry, ang in (near, far):
        d.polygon(ell(cx, cy, rx, ry, ang), fill=(235, 240, 255, 16))
    lens_glint = Image.new("RGBA", L.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(lens_glint)
    gd.line([P(356, 236), P(380, 214)], fill=(255, 255, 255, 150), width=int(7 * k))
    gd.line([P(352, 256), P(360, 247)], fill=(255, 255, 255, 110), width=int(4 * k))
    gd.line([P(477, 216), P(486, 204)], fill=(255, 255, 255, 120), width=int(5 * k))
    lens_glint = lens_glint.filter(ImageFilter.GaussianBlur(2.2 * k))
    clip = Image.new("L", L.size, 0)
    cd = ImageDraw.Draw(clip)
    for cx, cy, rx, ry, ang in (near, far):
        cd.polygon(ell(cx, cy, rx - 4, ry - 4, ang), fill=255)
    lens_glint.putalpha(Image.fromarray(np.minimum(np.asarray(lens_glint.getchannel("A")), np.asarray(clip))))
    L.alpha_composite(lens_glint)
    # 鏡框、鼻橋、鏡腳
    frames = [ell(*near), ell(*far)]
    bridge = [P(444, 248), P(450, 238), P(456, 233), P(461, 235)]
    temple = [P(328, 250), P(290, 236), P(250, 226), P(214, 222)]
    for pts in frames + [bridge, temple]:
        ds.line(pts, fill=255, width=int(wire * 1.3), joint="curve")
    gold_dark, gold, gold_hi = (120, 86, 30, 255), (206, 164, 74, 255), (255, 236, 170, 255)
    for pts in frames + [bridge, temple]:
        d.line(pts, fill=gold_dark, width=int(wire), joint="curve")
    for pts in frames + [bridge, temple]:
        d.line(pts, fill=gold, width=int(wire * 0.55), joint="curve")
    # 上緣受光（光從左上來）
    d.arc([P(near[0] - near[2], near[1] - near[3]), P(near[0] + near[2], near[1] + near[3])], 200, 290,
          fill=gold_hi, width=int(wire * 0.35))
    d.arc([P(far[0] - far[2], far[1] - far[3]), P(far[0] + far[2], far[1] + far[3])], 210, 280,
          fill=gold_hi, width=int(wire * 0.35))
    # 鏡腳伸進毛裡：尾端淡出
    fade = Image.new("L", L.size, 255)
    fdd = ImageDraw.Draw(fade)
    for i in range(30):
        x = (214 + i * 2.6 + ox) * k
        fdd.rectangle((0, 0, x, H * k), fill=int(255 * i / 30))
    a = np.minimum(np.asarray(L.getchannel("A")), np.asarray(fade))
    L.putalpha(Image.fromarray(a))
    # 投影：鏡框形狀往右下偏、模糊，落在毛上
    shadow = Image.new("RGBA", L.size, (40, 22, 8, 0))
    sa = Image.new("L", L.size, 0)
    sa.paste(sh, (int(7 * k), int(10 * k)))
    sa = sa.filter(ImageFilter.GaussianBlur(4 * k)).point(lambda v: int(v * 0.42))
    shadow.putalpha(sa)
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    out.alpha_composite(shadow)
    out.alpha_composite(L)
    return out.resize((W, H), Image.LANCZOS)


def draw_pointer(size, p0, p1, ss: int = 3) -> Image.Image:
    """細木教鞭（寫實：木紋漸層、亮邊、深色握柄端與金屬尖）。"""
    W, H = size
    L = Image.new("RGBA", (W * ss, H * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    k = ss
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    n = 60
    for i in range(n):   # 由粗到細
        t0, t1 = i / n, (i + 1) / n
        w = (9.0 - 5.0 * t0) * k
        c = (int(122 - 30 * t0), int(80 - 22 * t0), int(44 - 14 * t0), 255)
        d.line([((x0 + dx * t0) * k, (y0 + dy * t0) * k), ((x0 + dx * t1) * k, (y0 + dy * t1) * k)], fill=c,
               width=int(w))
    # 亮邊
    d.line([((x0 + nx * -2) * k, (y0 + ny * -2) * k), ((x0 + dx * 0.95 + nx * -1) * k, (y0 + dy * 0.95 + ny * -1) * k)],
           fill=(214, 170, 120, 150), width=int(1.6 * k))
    # 金屬尖
    tip0 = (x1 - ux * 22, y1 - uy * 22)
    d.line([(tip0[0] * k, tip0[1] * k), (x1 * k, y1 * k)], fill=(70, 70, 76, 255), width=int(4.6 * k))
    d.line([((tip0[0] + nx * -1) * k, (tip0[1] + ny * -1) * k), ((x1 + nx * -1) * k, (y1 + ny * -1) * k)],
           fill=(200, 200, 210, 200), width=int(1.4 * k))
    sh = Image.new("RGBA", L.size, (0, 0, 0, 0))
    sa = L.getchannel("A").point(lambda v: int(v * 0.35))
    sh2 = Image.new("L", L.size, 0)
    sh2.paste(sa, (int(5 * k), int(8 * k)))
    sh.putalpha(sh2.filter(ImageFilter.GaussianBlur(3 * k)))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    out.alpha_composite(sh)
    out.alpha_composite(L)
    return out.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- 拆件


def _fur_fill(rgb: np.ndarray, hole: np.ndarray, offset: tuple[int, int]) -> np.ndarray:
    """用附近的毛（位移 offset 取樣）補洞，再把低頻亮度對齊周圍（看起來像毛、明暗連續）。"""
    H, W = hole.shape
    src = np.roll(np.roll(rgb, offset[1], axis=0), offset[0], axis=1).astype(np.float32)
    base = rgb.astype(np.float32)
    lo_src = cv2.GaussianBlur(src, (0, 0), 14)
    known = (hole < 0.5).astype(np.uint8)
    smooth = cv2.inpaint(rgb, (1 - known).astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA).astype(np.float32)
    lo_tgt = cv2.GaussianBlur(smooth, (0, 0), 14)
    tex = np.clip(src - lo_src + lo_tgt, 0, 255)
    h = hole[..., None]
    return (base * (1 - h) + tex * h).astype(np.uint8)


def build(force: bool = False) -> dict[str, Image.Image]:
    meta_p = DIR / "layers_meta.json"
    names = ["head", "body", "arm_r", "arm_l", "pointer", "glasses"]
    if not force and meta_p.exists():
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if meta.get("version") == VERSION and all((DIR / f"{n}.png").exists() for n in names):
            return {n: Image.open(DIR / f"{n}.png").convert("RGBA") for n in names} | {"_meta": meta}
    src = plush_cut.build(force=force)
    full = np.asarray(Image.open(src).convert("RGBA"))
    h0, w0 = full.shape[:2]
    W, H = w0 + PAD_L + PAD_R, h0 + PAD_T + PAD_B
    canvas = np.zeros((H, W, 4), np.uint8)
    canvas[PAD_T:PAD_T + h0, PAD_L:PAD_L + w0] = full
    rgb = np.ascontiguousarray(canvas[..., :3])
    alpha = canvas[..., 3].astype(np.float32) / 255
    off = (PAD_L, PAD_T)
    shape = (H, W)

    # 頭：脖子線以上（羽化 10px）
    below = _below_line(shape, NECK, off, feather=10)
    head_a = alpha * (1 - below)
    # 身體：脖子線以下＋往上 40px 的「脖子底」（只在內部，不會在外輪廓多出鬼影）
    interior = cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((49, 49), np.uint8)).astype(np.float32)
    interior = cv2.GaussianBlur(interior, (0, 0), 8)
    stump = _below_line(shape, NECK, off, feather=10, shift=-46)
    body_a = alpha * below + alpha * stump * (1 - below) * interior
    # 右手：多邊形 ∩ alpha，靠肩膀那端淡出（旋轉時接縫柔和）
    arm_r_m = _poly_mask(shape, ARM_R, 3, off)
    px, py = ARM_R_PIVOT[0] + off[0], ARM_R_PIVOT[1] + off[1]
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.hypot(xx - px, yy - py)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    not_red = 1 - (((hsv[..., 0] < 8) | (hsv[..., 0] > 165)) & (hsv[..., 1] > 110)).astype(np.float32)
    not_red = cv2.GaussianBlur(cv2.erode(not_red, np.ones((7, 7), np.uint8)), (0, 0), 2)
    arm_r_a = alpha * arm_r_m * np.clip((dist - 14) / 36, 0, 1) * not_red
    # 身體保留原本的外輪廓（毛邊自然），只把右手那塊換成附近身體的毛紋理：
    # 手舉起來後，原位置看起來是身體側面的毛，不會出現破洞或切口
    hole = cv2.GaussianBlur(cv2.dilate((arm_r_m > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8))
                            .astype(np.float32), (0, 0), 4)
    rgb_body = _fur_fill(rgb, hole, (110, 40))
    # 左手：只做小幅擺動，身體保留底下原本的毛（不會破洞）
    arm_l_m = _poly_mask(shape, ARM_L, 3, off)
    pxl, pyl = ARM_L_PIVOT[0] + off[0], ARM_L_PIVOT[1] + off[1]
    distl = np.hypot(xx - pxl, yy - pyl)
    arm_l_a = alpha * arm_l_m * np.clip((distl - 30) / 60, 0, 1) * below

    layers = {
        "head": _to_img(rgb, head_a),
        "body": _to_img(rgb_body, body_a),
        "arm_r": _to_img(rgb, arm_r_a),
        "arm_l": _to_img(rgb, arm_l_a),
    }
    # 教鞭：沿手臂方向，從手掌延伸（在手臂未旋轉的座標裡畫）
    ax, ay = PAW_R[0] - ARM_R_PIVOT[0], PAW_R[1] - ARM_R_PIVOT[1]
    al = math.hypot(ax, ay)
    ux, uy = ax / al, ay / al
    p0 = (PAW_R[0] + off[0] - ux * 26 + uy * 6, PAW_R[1] + off[1] - uy * 26 - ux * 6)
    p1 = (p0[0] + ux * 430 + uy * 40, p0[1] + uy * 430 - ux * 40)
    layers["pointer"] = draw_pointer((W, H), p0, p1)
    layers["glasses"] = draw_glasses((W, H), off[0], off[1])
    meta = {"version": VERSION, "canvas": [W, H], "offset": list(off), "src_size": [w0, h0]}
    DIR.mkdir(parents=True, exist_ok=True)
    out = {}
    for n, im in layers.items():
        im.save(DIR / f"{n}.png")
        out[n] = im
    meta_p.write_text(json.dumps(meta), encoding="utf-8")
    out["_meta"] = meta
    return out


# ---------------------------------------------------------------- 書桌


def draw_desk(w: int, h: int, top_depth: int, seed: int = 4) -> Image.Image:
    """寫實胡桃木書桌（正面＋桌面）：雜訊扭曲的木紋、亮漆反光、桌緣倒角、往下漸暗。回傳 RGBA（w × h）。"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    def noise(sy, sx, amp):
        n = rng.normal(0, 1, (max(3, int(h / sy)), max(3, int(w / sx)))).astype(np.float32)
        return cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC) * amp

    warp = noise(40, 260, 9.0) + noise(12, 90, 2.0)
    period = max(6.0, h / 22.0)
    rings = 0.5 + 0.5 * np.sin((yy + warp) / period * 2 * np.pi)
    rings = rings ** 3                                  # 細的深色木紋線
    fibers = noise(1.5, 40, 1.0)                        # 細纖維
    tone = noise(60, 400, 1.0)
    base = np.array([96, 60, 36], np.float32)
    dark = np.array([58, 34, 20], np.float32)
    t = np.clip(rings * 0.55 + fibers * 0.08 + tone * 0.12 + 0.2, 0, 1)[..., None]
    col = base * (1 - t) + dark * t
    is_top = (yy < top_depth)[..., None].astype(np.float32)
    top_col = col * 1.35 * (0.86 + 0.14 * (yy / max(1, top_depth)))[..., None]
    front_shade = np.clip(1.0 - 0.38 * ((yy - top_depth) / max(1, h - top_depth)), 0.55, 1)[..., None]
    col = top_col * is_top + col * front_shade * (1 - is_top)
    # 亮漆：前緣倒角的亮線＋桌面上淡淡的反光
    edge = np.exp(-((yy - top_depth) / max(1.5, h / 200)) ** 2)[..., None]
    col = col + edge * np.array([110, 80, 55], np.float32)
    sheen = np.exp(-(((xx - w * 0.35) / (w * 0.35)) ** 2)) * is_top[..., 0] * 22
    col = col + sheen[..., None]
    img = np.clip(col, 0, 255).astype(np.uint8)
    im = Image.fromarray(img, "RGB").convert("RGBA")
    d = ImageDraw.Draw(im)
    inset = int(h * 0.12)
    pw = (w - inset * 3) // 2
    for i in range(2):   # 抽屜面板的陰影線
        x0 = inset + i * (pw + inset)
        d.rectangle((x0, top_depth + inset, x0 + pw, h + 10), outline=(40, 24, 14, 160), width=max(2, h // 140))
        d.line((x0 + 2, top_depth + inset + 3, x0 + pw - 2, top_depth + inset + 3), fill=(150, 108, 72, 110),
               width=max(1, h // 220))
    return im.filter(ImageFilter.GaussianBlur(0.5))


# ---------------------------------------------------------------- 組合與表演


class PlushRig:
    """依高度快取縮放後的分件；每格旋轉頭與手臂（角度量化後快取）。"""

    def __init__(self, layers: dict):
        self.meta = layers["_meta"]
        self.src = {k: v for k, v in layers.items() if not k.startswith("_")}
        self.cw, self.ch = self.meta["canvas"]
        self.off = self.meta["offset"]
        self._scaled: dict = {}
        self._rot: dict = {}

    def _layer(self, name: str, s: float):
        key = (name, round(s, 4))
        v = self._scaled.get(key)
        if v is None:
            im = self.src[name]
            bb = im.getchannel("A").getbbox()
            im = im.crop(bb)
            w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
            v = (im.resize((w, h), Image.LANCZOS), (bb[0] * s, bb[1] * s))
            self._scaled[key] = v
        return v

    def _rotated(self, name: str, s: float, angle: float, pivot):
        """回傳 (旋轉後貼圖, 左上角在人偶畫布上的座標)，旋轉中心 pivot（去背圖座標）。"""
        angle = round(angle * 4) / 4
        key = (name, round(s, 4), angle)
        v = self._rot.get(key)
        if v is None:
            im, (x0, y0) = self._layer(name, s)
            px, py = (pivot[0] + self.off[0]) * s - x0, (pivot[1] + self.off[1]) * s - y0
            if abs(angle) < 1e-3:
                v = (im, (x0, y0))
            else:
                # 擴大畫布再轉，避免裁切
                R = int(math.hypot(max(px, im.width - px), max(py, im.height - py))) + 2
                big = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
                big.paste(im, (int(R - px), int(R - py)))
                big = big.rotate(angle, resample=Image.BICUBIC, center=(R, R))
                bb = big.getchannel("A").getbbox() or (0, 0, 1, 1)
                v = (big.crop(bb), (x0 + px - R + bb[0] + (px - int(px)) * 0, y0 + py - R + bb[1]))
            if len(self._rot) > 900:
                self._rot.clear()
            self._rot[key] = v
        return v

    def compose(self, h: int, st: dict, glasses: bool, desk: bool = True, flip: bool = False):
        """h＝整張去背圖的高度（像素）。回傳 (RGBA, 錨點 x, 錨點 y)：錨點＝熊中線在桌面線上的位置。"""
        s = h / self.meta["src_size"][1]
        W, H = round(self.cw * s), round(self.ch * s)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        by = st["body_dy"] * h
        sway = st["sway"]
        # 身體（呼吸：上下極小位移）
        im, (x0, y0) = self._rotated("body", s, sway, (490, 1250))
        paste(canvas, im, x0, y0 + by)
        im, (x0, y0) = self._rotated("arm_l", s, st["arm_l"] + sway, ARM_L_PIVOT)
        paste(canvas, im, x0, y0 + by)
        # 右手（＋教鞭）
        if st["pointer"]:
            im, (x0, y0) = self._rotated("pointer", s, st["arm_r"], ARM_R_PIVOT)
            paste(canvas, im, x0, y0 + by)
        im, (x0, y0) = self._rotated("arm_r", s, st["arm_r"], ARM_R_PIVOT)
        paste(canvas, im, x0, y0 + by)
        # 頭（點頭＝繞脖子轉＋往下一點）
        hy = by + st["head_dy"] * h
        im, (x0, y0) = self._rotated("head", s, st["tilt"], HEAD_PIVOT)
        paste(canvas, im, x0, y0 + hy)
        if glasses:
            im, (x0, y0) = self._rotated("glasses", s, st["tilt"], HEAD_PIVOT)
            paste(canvas, im, x0, y0 + hy)
        ax = (490 + self.off[0]) * s
        ay = (DESK_CUT + self.off[1]) * s
        if flip:
            canvas = canvas.transpose(Image.FLIP_LEFT_RIGHT)
            ax = W - ax
        return canvas, ax, ay


POSE_ARM = {"rest": 0.0, "point": 112.0, "explain": 42.0, "think": 6.0, "wave": 128.0}
POSE_TILT = {"rest": 0.0, "point": -2.0, "explain": 1.0, "think": 7.0, "wave": 2.0}


class PlushPerformance:
    """表演時間表（純函數，給時間回傳狀態）。說話＝音量驅動的點頭與歪頭。"""

    def __init__(self, spec: dict, duration: float, env: list[float] | None, fps: int, seed: int = 7):
        self.fps = fps
        self.env = np.asarray(env or [], np.float32)
        if len(self.env):
            k = np.ones(5, np.float32) / 5   # 平滑：點頭不抖
            self.env = np.convolve(self.env, k, mode="same")
        cues = spec.get("poses") or [{"t": 0, "pose": spec.get("pose", "rest")}]
        self.cues = sorted(cues, key=lambda c: c.get("t", 0))
        self.seed = seed

    def _pose_at(self, t: float):
        prev, cur, t_change = "rest", "rest", -10.0
        tilt_force = None
        for c in self.cues:
            if c.get("t", 0) <= t:
                p = c.get("pose", cur)
                if p != cur:
                    prev, cur, t_change = cur, p, c.get("t", 0)
                tilt_force = c.get("tilt", tilt_force)
        return prev, cur, t_change, tilt_force

    def state(self, t: float) -> dict:
        prev, pose, tc, tilt_force = self._pose_at(t)
        # 姿勢之間 0.45 秒平滑過渡（手臂轉過去，不是瞬間換）
        p = ease_in_out((t - tc) / 0.45) if t - tc < 0.45 else 1.0
        arm = POSE_ARM.get(prev, 0) * (1 - p) + POSE_ARM.get(pose, 0) * p
        tilt0 = POSE_TILT.get(prev, 0) * (1 - p) + POSE_TILT.get(pose, 0) * p
        if pose == "wave":
            arm += math.sin(t * 2 * math.pi * 1.6) * 11 * p
        fi = int(t * self.fps)
        e = float(self.env[fi]) if 0 <= fi < len(self.env) else 0.0
        # 說話：音量 → 點頭（往前下）＋慢速左右歪頭
        nod = e * 2.6
        talk_tilt = math.sin(t * 2.3 + self.seed) * 1.6 * min(1.0, e * 2.5)
        breath = math.sin(2 * math.pi * t / 3.6)
        tilt = tilt0 - nod + talk_tilt + math.sin(2 * math.pi * t / 6.1) * 0.6
        if tilt_force is not None:
            tilt = float(tilt_force) - nod
        return {
            "pose": pose,
            "arm_r": arm + math.sin(2 * math.pi * t / 4.3 + 1) * 1.2,
            "arm_l": math.sin(2 * math.pi * t / 5.0) * 0.8 - e * 0.8,
            "tilt": tilt,
            "head_dy": e * 0.006 + breath * 0.0015,
            "body_dy": breath * 0.002,
            "sway": math.sin(2 * math.pi * t / 7.0) * 0.5 + talk_tilt * 0.15,
            "pointer": pose == "point" or (prev == "point" and p < 1),
        }
