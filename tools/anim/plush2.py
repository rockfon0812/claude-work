"""熊博士 v2：真實絨毛熊（穿條紋 T 恤），用 assets/bear/photos/ 的多張實拍照片當不同姿勢。

- 去背：GrabCut（色彩先驗）＋毛邊 alpha 估計（沿用 plush_cut.matte）；拿著熊的人手用手工多邊形整塊移除，
  被手擋住的毛／布料用附近的真實紋理補（_fill，低頻明暗對齊周圍）。
- 每張照片拆成「頭」與「身體」（某些姿勢再加手臂），說話時頭依旁白音量點頭／歪頭；姿勢之間用短交叉溶接＋微微的身體轉動。
- 各姿勢先對齊到正面照（頭部大小、桌面線、身體中線），色彩再對齊正面照（Lab 均值／標準差），最後統一調色融入場景。

座標都是原始照片的像素座標（1536×2048）。改了任何多邊形或參數就把 VERSION 換新字串。
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import ROOT
from .gfx import ease_in_out, paste
from .plush_cut import _fill_holes, _largest, matte

VERSION = "plush2-v16"
PHOTOS = ROOT / "assets" / "bear" / "photos"
OUT = ROOT / "assets" / "bear" / "plush" / "v2"
REF_VISIBLE = 1235.0     # 正面照：耳朵頂到桌面線的高度（像素），其他姿勢縮放到一樣大

# ---------------------------------------------------------------- 各照片設定
# hand：人手（整塊移除）；fill：(多邊形, 取樣位移, 說明)＝被手擋住的地方用位移處的真實紋理補；
# erase：背景雜物；desk：桌面線 y；top：耳朵頂 y；cx：桌面線上的身體中線 x；neck：頭／身體分界折線；pivot：頭轉軸
POSES = {
    "front": {
        "file": "front.jpg", "desk": 1505, "top": 270, "cx": 790,
        "neck": [(0, 1000), (420, 960), (600, 985), (780, 995), (950, 975), (1080, 930), (1536, 930)],
        "pivot": (760, 980),
        "hide_poly": {"arm_l": [(150, 1236), (452, 1236), (446, 1350), (440, 1560), (150, 1560)]},
        "arms": {
            "arm_l": {"poly": [(150, 1240), (465, 1240), (465, 1350), (452, 1560), (150, 1560)],
                      "pivot": (360, 1255)},
            "arm_r": {"poly": [(1160, 1286), (1440, 1266), (1440, 1560), (1160, 1560)],
                      "pivot": (1250, 1300)},
        },
        "erase": [[(0, 1880), (1536, 1880), (1536, 2048), (0, 2048)]],
        "glasses": {"lenses": [(588, 712, 92, 86, 0), (868, 690, 92, 86, -4)],
                    "bridge": [(680, 712), (712, 690), (742, 684), (776, 690)],
                    "temples": [[(496, 716), (430, 702), (400, 700)], [(960, 688), (1030, 676), (1060, 672)]]},
    },
    "wave": {
        "file": "front_wave.jpg", "desk": 1504, "top": 60, "cx": 800,
        "hand": [(0, 868), (100, 862), (200, 846), (300, 828), (380, 798), (416, 782), (442, 818), (450, 900),
                 (447, 980), (452, 1062), (404, 1084), (332, 1102), (282, 1162), (222, 1242), (122, 1312),
                 (0, 1336)],
        # 揮手＝把這張照片裡舉起的手掌（人手上方那一段）合成到正面照人偶上，手掌下緣藏在肩膀後面
        "composite": {"base": "front", "hide": "arm_l", "layer": "paw", "pivot": (300, 836), "at": (392, 1012),
                      "base_angle": -6.0},
        "neck": [(0, 900), (480, 880), (640, 905), (820, 910), (1000, 880), (1200, 860), (1536, 860)],
        "pivot": (800, 890),
        "arms": {"paw": {"poly": [(60, 500), (440, 500), (446, 700), (424, 786), (380, 800), (300, 828),
                                  (200, 846), (100, 862), (60, 800)], "pivot": (300, 836)}},
        "erase": [[(0, 1700), (1536, 1700), (1536, 2048), (0, 2048)]],
        "glasses": {"lenses": [(688, 604, 104, 98, 0), (996, 598, 104, 98, -2)],
                    "bridge": [(790, 606), (826, 584), (860, 580), (894, 590)],
                    "temples": [[(584, 606), (500, 590), (470, 588)], [(1100, 596), (1180, 584), (1210, 580)]]},
    },
    "point": {
        "file": "side_point.jpg", "desk": 1415, "top": 345, "cx": 650,
        "hand": [(0, 1110), (60, 1010), (200, 948), (330, 978), (424, 1008), (474, 1060), (476, 1250),
                 (530, 1216), (540, 1262), (470, 1300), (410, 1400), (360, 1520), (310, 1650), (250, 1730),
                 (0, 1770)],
        # 背部 T 恤被手完全擋住：不硬補，改把背部輪廓收成一條自然的弧線（熊的背線），手留下的範圍全部透明
        "cutback": [(0, 900), (440, 900), (468, 960), (478, 1060), (480, 1180), (482, 1300), (478, 1420),
                    (462, 1520), (430, 1620), (380, 1720), (0, 1720)],
        "neck": [(0, 960), (400, 950), (560, 960), (700, 975), (880, 960), (1100, 950), (1536, 950)],
        "pivot": (640, 960),
        "glasses": {"lenses": [(852, 786, 24, 64, -8)], "bridge": [(872, 800), (900, 812), (920, 820)],
                    "temples": [[(838, 756), (760, 738), (690, 726), (650, 722)]]},
    },
    "look": {
        "file": "side_left.jpg", "flip": True, "desk": 1551, "top": 490, "cx": 900,
        "neck": [(0, 1110), (600, 1080), (800, 1095), (1000, 1110), (1200, 1100), (1536, 1100)],
        "pivot": (920, 1090),
        "erase": [[(1300, 1380), (1536, 1380), (1536, 2048), (1300, 2048)],
                  [(0, 1650), (1536, 1650), (1536, 2048), (0, 2048)],
                  [(0, 1330), (522, 1330), (526, 2048), (0, 2048)],
                  [(1220, 1490), (1320, 1490), (1320, 1560), (1220, 1560)]],   # 床單的粉色圖案          # 伸出去的腿（桌子擋不住）
        "erase_bg": [[(500, 1030), (680, 1030), (700, 1260), (560, 1350), (500, 1250)]],   # 腋下露出的白牆
        "glasses": {"lenses": [(772, 868, 24, 62, 6)], "bridge": [(752, 878), (730, 884), (714, 886)],
                    "temples": [[(792, 840), (880, 826), (960, 812), (1000, 806)]]},
    },
}
POSE_OF = {"rest": "front", "explain": "front", "think": "front", "wave": "wave", "point": "point",
           "look": "look"}


def _poly(shape, pts, feather=0.0):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), feather) if feather > 0 else m


def _fill(rgb: np.ndarray, region: np.ndarray, offset, known=None) -> np.ndarray:
    """region（0–1）內換成位移 offset 處的真實紋理；低頻明暗改用附近「known」像素（熊身上、沒被手擋住）的加權平均。
    只在 region 周圍的視窗裡計算（快）。"""
    H, W = region.shape
    ys, xs = np.where(region > 0.01)
    pad = 160
    y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad)
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad)
    out = rgb.copy()
    reg = region[y0:y1, x0:x1]
    sy0, sx0 = y0 + offset[1], x0 + offset[0]
    src = rgb[max(0, sy0):sy0 + (y1 - y0), max(0, sx0):sx0 + (x1 - x0)].astype(np.float32)
    if src.shape[:2] != reg.shape:
        src = cv2.resize(src, (reg.shape[1], reg.shape[0]))
    kn = (region[y0:y1, x0:x1] < 0.05)
    if known is not None:
        kn &= known[y0:y1, x0:x1]
    w = kn.astype(np.float32)
    tgt = cv2.GaussianBlur(rgb[y0:y1, x0:x1].astype(np.float32) * w[..., None], (0, 0), 45) /         np.maximum(cv2.GaussianBlur(w, (0, 0), 45), 1e-3)[..., None]
    tex = np.clip(src - cv2.GaussianBlur(src, (0, 0), 20) + tgt, 0, 255)
    r = reg[..., None]
    out[y0:y1, x0:x1] = (rgb[y0:y1, x0:x1].astype(np.float32) * (1 - r) + tex * r).astype(np.uint8)
    return out


def _cloth(rgb: np.ndarray, region: np.ndarray, spec: dict) -> np.ndarray:
    """合成條紋 T 恤布料（白底淡黃橫紋、往背後漸暗、加真實布紋細節），用在被手完全擋住的大片布料。"""
    H, W = region.shape
    ys, xs = np.where(region > 0.01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    white = np.array(spec.get("white", (232, 229, 222)), np.float32)
    yellow = np.array(spec.get("yellow", (228, 206, 172)), np.float32)
    period, phase = spec.get("period", 80.0), spec.get("phase", 1350.0)
    st = 0.5 + 0.5 * np.cos(2 * np.pi * (yy - phase) / period)
    st = (np.clip((st - 0.5) / 0.4, 0, 1) * spec.get("contrast", 1.0))[..., None]
    col = white * (1 - st) + yellow * st
    # 背面離光遠：往 x0 漸暗
    shade = spec.get("shade", (0.82, 0.97))
    t = ((xx - x0) / max(1, x1 - x0))[..., None]
    col = col * (shade[0] + (shade[1] - shade[0]) * t)
    # 真實布紋（高頻）
    if spec.get("grain_from"):
        ox, oy = spec["grain_from"]
        src = rgb[y0 + oy:y1 + oy, x0 + ox:x1 + ox].astype(np.float32)
        if src.shape[:2] == col.shape[:2]:
            col = col + (src - cv2.GaussianBlur(src, (0, 0), 6)) * 0.6
    # 布料的低頻皺褶＋細顆粒
    rng = np.random.default_rng(3)
    lo = cv2.resize(rng.normal(0, 1, (max(2, (y1 - y0) // 60), max(2, (x1 - x0) // 60))).astype(np.float32),
                    (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC)
    col = col * (1 + lo[..., None] * 0.035) + rng.normal(0, 1.8, col.shape)
    out = rgb.copy().astype(np.float32)
    r = region[y0:y1, x0:x1][..., None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - r) + np.clip(col, 0, 255) * r
    return out.astype(np.uint8)


def _auto_mask(im: np.ndarray, hand=None) -> np.ndarray:
    H, W = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB)
    h, s, v = [hsv[..., i].astype(int) for i in range(3)]
    L, B = lab[..., 0].astype(int), lab[..., 2].astype(int)
    fur = (h >= 8) & (h <= 28) & (s > 60) & (v > 70)
    red = ((h <= 8) | (h >= 160)) & (s > 80)
    stripe = (B >= 136) & (L > 180)
    fg = (fur | red | stripe).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    # 黑色眼睛、鼻子（側面照時在輪廓上，填洞補不到）：緊貼毛的暗色塊也算前景
    near = cv2.dilate(fg, np.ones((25, 25), np.uint8)) > 0
    eyes = ((v < 90) & near).astype(np.uint8)
    fg = fg | eyes
    gc = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
    gc[:30, :] = cv2.GC_BGD
    gc[:, :20] = cv2.GC_BGD
    gc[:, -20:] = cv2.GC_BGD
    gc[cv2.erode(fg, np.ones((15, 15), np.uint8)) > 0] = cv2.GC_FGD
    gc[(fg > 0) & (gc != cv2.GC_FGD)] = cv2.GC_PR_FGD
    if hand is not None:
        gc[hand > 0.5] = cv2.GC_BGD
    s_ = 0.5
    sm = cv2.resize(im, None, fx=s_, fy=s_, interpolation=cv2.INTER_AREA)
    g2 = cv2.resize(gc, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST)
    b, f = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(sm, g2, None, b, f, 6, cv2.GC_INIT_WITH_MASK)
    m = np.where((g2 == 1) | (g2 == 3), 255, 0).astype(np.uint8)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = ((m > 127) * 255).astype(np.uint8)
    if hand is not None:
        m[hand > 0.5] = 0
    return _fill_holes(_largest(m))


def _fur_stats(rgb: np.ndarray, a: np.ndarray):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    sel = (a > 0.9) & (hsv[..., 0] >= 8) & (hsv[..., 0] <= 28) & (hsv[..., 1] > 70)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    px = lab[sel]
    return px.mean(0), px.std(0) + 1e-3


def cut(name: str, ref_stats=None) -> tuple[np.ndarray, np.ndarray]:
    """回傳 (RGB uint8, alpha 0–1)，原照片座標。"""
    cfg = POSES[name]
    bgr = cv2.imread(str(PHOTOS / cfg["file"]))
    H, W = bgr.shape[:2]
    hand = _poly((H, W), cfg["hand"]) if cfg.get("hand") else None
    hard = _auto_mask(bgr, hand)
    for e in cfg.get("erase", []):
        hard[_poly((H, W), e) > 0.5] = 0
    hard = _fill_holes(_largest(hard))
    col, a = matte(bgr, hard, erase=[])
    rgb = cv2.cvtColor(col, cv2.COLOR_BGR2RGB)
    src_rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    if hand is not None:
        a = a * (1 - cv2.GaussianBlur(hand, (0, 0), 2))
    if cfg.get("cutback"):
        a = a * (1 - _poly((H, W), cfg["cutback"], 3.0))
    for pts, off, _kind in cfg.get("fill", []):
        reg = _poly((H, W), pts, 4.0 if _kind == "cloth_syn" else 2.5)
        reg_col = _poly((H, W), pts, 9)   # 顏色過渡寬一點，接縫不明顯
        # 被手擋住的區域：用原照片的紋理補，再疊回去
        known = (hard > 0) & ((hand < 0.5) if hand is not None else True)
        hsv0 = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
        if _kind == "cloth":   # 布料只參考附近的布（亮、低飽和），不要被毛色帶偏
            known &= (hsv0[..., 2] > 170) & (hsv0[..., 1] < 70)
        else:
            known &= (hsv0[..., 0] >= 8) & (hsv0[..., 0] <= 28) & (hsv0[..., 1] > 60)
        filled = _cloth(src_rgb, reg, off) if _kind == "cloth_syn" else _fill(src_rgb, reg, off, known)
        rc = np.maximum(reg_col, reg)[..., None] * ((a[..., None] > 0.01) | (reg[..., None] > 0.01))
        rgb = (rgb * (1 - rc) + filled * rc).astype(np.uint8)
        a = np.maximum(a, reg)
    for e in cfg.get("erase", []):
        a = a * (1 - _poly((H, W), e))
    if cfg.get("erase_bg"):   # 框內只清掉不像毛、也不是緞帶的像素（牆）
        hsv1 = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2HSV)
        keep = ((hsv1[..., 0] >= 6) & (hsv1[..., 0] <= 30) & (hsv1[..., 1] > 60)) |                (((hsv1[..., 0] < 8) | (hsv1[..., 0] > 160)) & (hsv1[..., 1] > 80))
        keep = cv2.GaussianBlur(cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32),
                                (0, 0), 1.2)
        for e in cfg["erase_bg"]:
            pm = _poly((H, W), e)
            a = a * (1 - pm * (1 - keep))
    if ref_stats is not None:   # 色彩對齊正面照（只調毛色統計，整張套用）
        m0, s0 = _fur_stats(rgb, a)
        m1, s1 = ref_stats
        lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
        lab = (lab - m0) * np.clip(s1 / s0, 0.8, 1.25) + m1
        rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return rgb, a.astype(np.float32)


def grade(rgb: np.ndarray) -> np.ndarray:
    """統一調色：照片是白牆日光燈，偏冷偏亮；調成溫暖柔和、對比稍低，才坐得進書房。"""
    x = rgb.astype(np.float32) / 255
    x = x * np.array([1.03, 0.995, 0.93], np.float32)            # 暖一點
    x = 0.04 + x * 0.93                                           # 黑位抬一點、白位壓一點（柔光）
    lum = (x * np.array([0.3, 0.59, 0.11], np.float32)).sum(-1, keepdims=True)
    x = lum + (x - lum) * 0.95                                    # 稍降飽和
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


# ---------------------------------------------------------------- 眼鏡


def draw_glasses(size, spec: dict, scale: float = 1.0, ss: int = 3) -> Image.Image:
    W, H = size
    k = ss
    L = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0))
    sh = Image.new("L", L.size, 0)
    d, ds = ImageDraw.Draw(L), ImageDraw.Draw(sh)

    def P(x, y):
        return (x * k, y * k)

    def ell(cx, cy, rx, ry, ang, n=96):
        a = math.radians(ang)
        out = []
        for i in range(n + 1):
            t = 2 * math.pi * i / n
            x, y = rx * math.cos(t), ry * math.sin(t)
            out.append(P(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)))
        return out

    wire = 6.5 * k * scale
    lenses = spec["lenses"]
    for ln in lenses:
        d.polygon(ell(*ln), fill=(235, 240, 255, 18))
    glint = Image.new("RGBA", L.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glint)
    clip = Image.new("L", L.size, 0)
    cd = ImageDraw.Draw(clip)
    for cx, cy, rx, ry, ang in lenses:
        gd.line([P(cx - rx * 0.55, cy - ry * 0.1), P(cx - rx * 0.1, cy - ry * 0.6)], fill=(255, 255, 255, 140),
                width=int(max(rx, ry) * 0.14 * k))
        cd.polygon(ell(cx, cy, rx - 4, ry - 4, ang), fill=255)
    glint = glint.filter(ImageFilter.GaussianBlur(3 * k))
    glint.putalpha(Image.fromarray(np.minimum(np.asarray(glint.getchannel("A")), np.asarray(clip))))
    L.alpha_composite(glint)
    lines = [ell(*ln) for ln in lenses]
    if spec.get("bridge"):
        lines.append([P(*p) for p in spec["bridge"]])
    for t in spec.get("temples", []):
        lines.append([P(*p) for p in t])
    for pts in lines:
        ds.line(pts, fill=255, width=int(wire * 1.3), joint="curve")
    for pts in lines:
        d.line(pts, fill=(118, 86, 32, 255), width=int(wire), joint="curve")
    for pts in lines:
        d.line(pts, fill=(212, 170, 80, 255), width=int(wire * 0.5), joint="curve")
    for cx, cy, rx, ry, _a in lenses:   # 上緣受光
        d.arc([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], 200, 300, fill=(255, 238, 176, 255), width=int(wire * 0.32))
    # 鏡腳伸進毛裡：尾端淡出
    a = np.asarray(L.getchannel("A")).astype(np.float32)
    for t in spec.get("temples", []):
        ex, ey = t[-1]
        yy, xx = np.ogrid[0:L.height, 0:L.width]
        dist = np.sqrt((xx - ex * k) ** 2 + (yy - ey * k) ** 2) / k
        a = a * np.clip(dist / 60, 0, 1)
    L.putalpha(Image.fromarray(a.astype(np.uint8)))
    shadow = Image.new("RGBA", L.size, (40, 24, 10, 0))
    sa = Image.new("L", L.size, 0)
    sa.paste(sh, (int(8 * k * scale), int(12 * k * scale)))
    shadow.putalpha(sa.filter(ImageFilter.GaussianBlur(5 * k * scale)).point(lambda v: int(v * 0.4)))
    out = Image.new("RGBA", L.size, (0, 0, 0, 0))
    out.alpha_composite(shadow)
    out.alpha_composite(L)
    return out.resize((W, H), Image.LANCZOS)


# ---------------------------------------------------------------- 拆件（存檔快取）


def _below(shape, pts, feather=10.0, shift=0.0):
    H, W = shape
    xs = np.array([p[0] for p in pts], np.float32)
    ys = np.array([p[1] + shift for p in pts], np.float32)
    line = np.interp(np.arange(W), xs, ys)
    d = np.arange(H)[:, None].astype(np.float32) - line[None, :]
    return np.clip(0.5 + d / (2 * feather), 0, 1)


def build(force: bool = False) -> dict:
    meta_p = OUT / "meta.json"
    if not force and meta_p.exists():
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if meta.get("version") == VERSION:
            layers = {}
            for name, info in meta["poses"].items():
                layers[name] = {k: Image.open(OUT / f"{name}_{k}.png").convert("RGBA") for k in info["layers"]}
            return {"meta": meta, "layers": layers}
    OUT.mkdir(parents=True, exist_ok=True)
    rgb_f, a_f = cut("front")
    ref = _fur_stats(rgb_f, a_f)
    meta = {"version": VERSION, "poses": {}}
    layers = {}
    for name, cfg in POSES.items():
        rgb, a = (rgb_f, a_f) if name == "front" else cut(name, ref)
        rgb = grade(rgb)
        H, W = a.shape
        # 去背全圖（檢查用）
        Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)])).save(OUT / f"{name}_full.png")
        below = _below((H, W), cfg["neck"])
        # 縮小 interior 侵蝕半徑（61→15）並把脖子內襯往上多延伸 95px，避免歪頭時右頸／領口裂開露出背景
        interior = cv2.GaussianBlur(cv2.erode((a > 0.5).astype(np.uint8), np.ones((15, 15), np.uint8))
                                    .astype(np.float32), (0, 0), 4)
        stump = _below((H, W), cfg["neck"], shift=-95)
        desk = 1 - _below((H, W), [(0, cfg["desk"] + 40), (W, cfg["desk"] + 40)], feather=4)
        hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
        head_a = a * (1 - below)
        body_a = (a * below + a * stump * (1 - below) * interior) * desk
        if name == "front":
            # 把黏在 head 下緣（y>=820）的白色領口布料剝離回 body，歪頭時領口才不會斷裂騰空
            yy_h = np.arange(H)[:, None]
            white_collar = ((yy_h >= 820) & (hsv[..., 1] < 62) & (hsv[..., 2] > 135)).astype(np.uint8)
            white_collar_soft = cv2.GaussianBlur(
                cv2.dilate(white_collar, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 2.5
            )
            head_a = head_a * (1 - white_collar_soft)
            # 確保被剝離的完整白領口 100% 留在 body 上
            body_a = np.maximum(body_a, a * white_collar_soft * desk)
        L = {"head": head_a, "body": body_a}
        if cfg.get("composite"):
            del L["head"], L["body"]
        not_red = 1 - (((hsv[..., 0] < 10) | (hsv[..., 0] > 160)) & (hsv[..., 1] > 90)).astype(np.float32)
        not_red_blur = cv2.GaussianBlur(not_red, (0, 0), 2)
        # 區分毛手與白衣袖口：只挖除金棕色毛手（避免誤切白衣陰影摺痕），手臂畫在白袖口後方徹底消除殘影
        is_fur = ((hsv[..., 0] >= 8) & (hsv[..., 0] <= 28) & (hsv[..., 1] > 78) & (hsv[..., 2] > 65)).astype(np.uint8)
        is_fur_soft = cv2.GaussianBlur(
            cv2.dilate(is_fur, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5
        )
        for an, ac in cfg.get("arms", {}).items():
            m = _poly((H, W), ac["poly"], 3)
            if not cfg.get("composite"):
                # 完整保留毛手（不打洞），畫在袖口後方自然銜接
                L[an] = a * m * not_red_blur * desk
                # 從 body 挖除此外露毛手區域（保留白條紋袖口），徹底消除殘影
                cut_arm = np.clip(m * is_fur_soft, 0, 1)
                L["body"] = L["body"] * (1 - cut_arm)
            else:
                px, py = ac["pivot"]
                yy, xx = np.mgrid[0:H, 0:W]
                fade = np.clip((np.hypot(xx - px, yy - py) - 10) / 40, 0, 1)
                L[an] = a * m * fade * not_red_blur * desk
        for hn, hp in cfg.get("hide_poly", {}).items():   # 身體去掉某隻手的版本（換成別的手勢時用）
            if "body" in L:
                L[f"body_no_{hn}"] = L["body"] * (1 - _poly((H, W), hp, 2.5))
        info = {"layers": list(L), "size": [W, H]}
        for k_, al in L.items():
            im = Image.fromarray(np.dstack([rgb,
                                            (np.clip(al, 0, 1) * 255).astype(np.uint8)]))
            bb = im.getchannel("A").point(lambda v: 255 if v > 2 else 0).getbbox()
            im = im.crop(bb)
            im.save(OUT / f"{name}_{k_}.png")
            info.setdefault("boxes", {})[k_] = list(bb[:2])
        if cfg.get("glasses") and not cfg.get("composite"):
            g = draw_glasses((W, H), cfg["glasses"])
            bb = g.getchannel("A").getbbox()
            g.crop(bb).save(OUT / f"{name}_glasses.png")
            info["layers"].append("glasses")
            info["boxes"]["glasses"] = list(bb[:2])
        meta["poses"][name] = info
    meta_p.write_text(json.dumps(meta), encoding="utf-8")
    return build(False)


# ---------------------------------------------------------------- 組合


class Plush2Rig:
    def __init__(self, data: dict):
        self.meta = data["meta"]
        self.src = data["layers"]
        self._sc: dict = {}
        self._rot: dict = {}

    def scale_of(self, pose: str, h_visible: float) -> float:
        cfg = POSES[pose]
        return h_visible / (cfg["desk"] - cfg["top"])

    def _layer(self, pose, name, s):
        key = (pose, name, round(s, 4))
        v = self._sc.get(key)
        if v is None:
            im = self.src[pose][name]
            bx, by = self.meta["poses"][pose]["boxes"][name]
            v = (im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS),
                 (bx * s, by * s))
            self._sc[key] = v
        return v

    def _rotated(self, pose, name, s, angle, pivot):
        angle = round(angle * 4) / 4
        key = (pose, name, round(s, 4), angle)
        v = self._rot.get(key)
        if v is None:
            im, (x0, y0) = self._layer(pose, name, s)
            if abs(angle) < 1e-3:
                v = (im, (x0, y0))
            else:
                px, py = pivot[0] * s - x0, pivot[1] * s - y0
                R = int(math.hypot(max(px, im.width - px), max(py, im.height - py))) + 2
                big = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
                big.paste(im, (int(round(R - px)), int(round(R - py))))
                big = big.rotate(angle, resample=Image.BICUBIC, center=(R, R))
                bb = big.getchannel("A").getbbox() or (0, 0, 1, 1)
                v = (big.crop(bb), (x0 + px - R + bb[0], y0 + py - R + bb[1]))
            if len(self._rot) > 1200:
                self._rot.clear()
            self._rot[key] = v
        return v

    def pose_image(self, pose: str, h_visible: float, st: dict, glasses: bool):
        """單一姿勢的 RGBA 與錨點（身體中線在桌面線上的位置）。"""
        cfg = POSES[pose]
        comp = cfg.get("composite")
        if comp:   # 合成姿勢：底圖是另一張照片的人偶，加上這張照片的一個部件
            base = comp["base"]
            bcfg = POSES[base]
            sb = self.scale_of(base, h_visible)
            sp = self.scale_of(pose, h_visible)
            W, H = self.meta["poses"][base]["size"]
            canvas = Image.new("RGBA", (round(W * sb), round((bcfg["desk"] + 60) * sb)), (0, 0, 0, 0))
            by = st["body_dy"] * h_visible
            im, (x0, y0) = self._rotated(pose, comp["layer"], sp, comp["base_angle"] + st.get("paw", 0.0),
                                         comp["pivot"])
            dx = comp["at"][0] * sb - comp["pivot"][0] * sp
            dy = comp["at"][1] * sb - comp["pivot"][1] * sp
            paste(canvas, im, x0 + dx, y0 + dy + by)
            self._draw_base(canvas, base, sb, h_visible, st, glasses, skip=comp["hide"])
            return canvas, bcfg["cx"] * sb, bcfg["desk"] * sb
        s = self.scale_of(pose, h_visible)
        W, H = self.meta["poses"][pose]["size"]
        canvas = Image.new("RGBA", (round(W * s), round((cfg["desk"] + 60) * s)), (0, 0, 0, 0))
        self._draw_base(canvas, pose, s, h_visible, st, glasses)
        ax, ay = cfg["cx"] * s, cfg["desk"] * s
        if cfg.get("flip"):
            canvas = canvas.transpose(Image.FLIP_LEFT_RIGHT)
            ax = canvas.width - ax
        return canvas, ax, ay

    def _draw_base(self, canvas, pose, s, h_visible, st, glasses, skip=None):
        cfg = POSES[pose]
        by = st["body_dy"] * h_visible
        # 手臂先畫在身體（白袖口）後方，讓旋轉時毛手自然藏在袖口下、零殘影無接縫
        for an, ac in cfg.get("arms", {}).items():
            if an == skip:
                continue
            ang = st.get(an, 0.0)
            im, (x0, y0) = self._rotated(pose, an, s, ang + st["sway"], ac["pivot"])
            paste(canvas, im, x0, y0 + by)
        body = f"body_no_{skip}" if skip else "body"
        im, (x0, y0) = self._rotated(pose, body, s, st["sway"], (cfg["cx"], cfg["desk"]))
        paste(canvas, im, x0, y0 + by)
        hy = by + st["head_dy"] * h_visible
        im, (x0, y0) = self._rotated(pose, "head", s, st["tilt"], cfg["pivot"])
        paste(canvas, im, x0, y0 + hy)
        if glasses and "glasses" in self.src[pose]:
            im, (x0, y0) = self._rotated(pose, "glasses", s, st["tilt"], cfg["pivot"])
            paste(canvas, im, x0, y0 + hy)

    def compose(self, h_visible: float, st: dict, glasses: bool, flip: bool = False):
        """回傳 (RGBA, 錨點 x, 錨點 y)。st["mix"]＝[(姿勢, 權重), …]，兩張照片時做交叉溶接＋微微轉身。"""
        mix = st["mix"]
        if len(mix) == 1 or mix[1][1] < 0.01:
            img, ax, ay = self.pose_image(mix[0][0], h_visible, st, glasses)
        else:
            (pa, wa), (pb, wb) = mix
            ia, axa, aya = self.pose_image(pa, h_visible, st, glasses)
            ib, axb, ayb = self.pose_image(pb, h_visible, st, glasses)
            # 對齊錨點後疊合；過程中稍微縮放，像轉身
            left = max(axa, axb)
            top = max(aya, ayb)
            Wc = int(left + max(ia.width - axa, ib.width - axb)) + 2
            Hc = int(top + max(ia.height - aya, ib.height - ayb)) + 2
            img = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
            a1 = Image.new("RGBA", img.size, (0, 0, 0, 0))
            a2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
            paste(a1, ia, left - axa, top - aya)
            paste(a2, ib, left - axb, top - ayb)
            img = Image.blend(a1, a2, wb)
            ax, ay = left, top
        if flip:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
            ax = img.width - ax
        return img, ax, ay


# ---------------------------------------------------------------- 表演

POSE_TILT = {"rest": 0.0, "explain": 1.5, "think": 6.0, "wave": 0.0, "point": 0.0, "look": 0.0}
ARM_OFFSET = {"explain": {"arm_r": 7.0, "arm_l": -3.5}}
XFADE = 0.38


class Plush2Performance:
    def __init__(self, spec: dict, duration: float, env, fps: int, seed: int = 7):
        self.fps = fps
        self.env = np.asarray(env or [], np.float32)
        if len(self.env):
            self.env = np.convolve(self.env, np.ones(5, np.float32) / 5, mode="same")
        cues = spec.get("poses") or [{"t": 0, "pose": spec.get("pose", "rest")}]
        self.cues = sorted(cues, key=lambda c: c.get("t", 0))
        self.seed = seed

    def state(self, t: float) -> dict:
        prev, cur, tc, tilt_force = "rest", "rest", -10.0, None
        for c in self.cues:
            if c.get("t", 0) <= t:
                p = c.get("pose", cur)
                if p not in POSE_OF:
                    p = "rest"
                if p != cur:
                    prev, cur, tc = cur, p, c.get("t", 0)
                tilt_force = c.get("tilt", tilt_force)
        p = ease_in_out((t - tc) / XFADE) if t - tc < XFADE else 1.0
        photo_prev, photo_cur = POSE_OF[prev], POSE_OF[cur]
        if photo_prev == photo_cur or p >= 1:
            mix = [(photo_cur, 1.0)]
        else:
            mix = [(photo_prev, 1 - p), (photo_cur, p)]
        tilt0 = POSE_TILT.get(prev, 0) * (1 - p) + POSE_TILT.get(cur, 0) * p
        fi = int(t * self.fps)
        e = float(self.env[fi]) if 0 <= fi < len(self.env) else 0.0
        nod = e * 2.4
        talk_tilt = math.sin(t * 2.3 + self.seed) * 1.5 * min(1.0, e * 2.5)
        breath = math.sin(2 * math.pi * t / 3.8)
        tilt = tilt0 - nod + talk_tilt + math.sin(2 * math.pi * t / 6.1) * 0.5
        if tilt_force is not None:
            tilt = float(tilt_force) - nod
        st = {"mix": mix, "tilt": tilt, "head_dy": e * 0.005 + breath * 0.0015, "body_dy": breath * 0.0018,
              "sway": math.sin(2 * math.pi * t / 7.0) * 0.4 + talk_tilt * 0.12,
              "arm_l": math.sin(2 * math.pi * t / 5.0) * 0.8, "arm_r": -math.sin(2 * math.pi * t / 5.6) * 0.8,
              "paw": math.sin(t * 2 * math.pi * 1.5) * 7.0}
        for k, v in ARM_OFFSET.get(cur, {}).items():
            st[k] += v * p
        for k, v in ARM_OFFSET.get(prev, {}).items():
            st[k] += v * (1 - p)
        return st
