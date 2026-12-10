"""把真實絨毛熊照片去背（不下載任何模型）：色彩分類 → GrabCut → 邊緣毛髮的顏色去背（alpha matting）＋去藍邊。

來源：assets/outro/bear_src/avatar_uncropped_0x0.jpg（1536×1536，窗邊、藍天藍海、白色窗框、黑色包包、窗台）。
輸出：assets/bear/plush/bear_full.png（RGBA，裁到熊的範圍）＋ bear_full_meta.json（裁切位移）。

這支只針對這張照片調過參數（窗台斜線、上半部暗毛的範圍）；換照片要重調。
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np

from common import ROOT

SRC = ROOT / "assets" / "outro" / "bear_src" / "avatar_uncropped_0x0.jpg"
OUT_DIR = ROOT / "assets" / "bear" / "plush"
ERASE = [(790, 1060, 850, 1096), (840, 1136, 880, 1164), (822, 1014, 838, 1034)]


def _largest(m: np.ndarray) -> np.ndarray:
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return m
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    return (lab == k).astype(np.uint8) * 255


def _fill_holes(m: np.ndarray) -> np.ndarray:
    H, W = m.shape
    ff = m.copy()
    cv2.floodFill(ff, np.zeros((H + 2, W + 2), np.uint8), (0, 0), 255)
    return m | (~ff)


def _ell(r: int):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def hard_mask(im: np.ndarray) -> np.ndarray:
    H, W = im.shape[:2]
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    h, s, v = [hsv[..., i].astype(int) for i in range(3)]
    b, g, r = [im[..., i].astype(int) for i in range(3)]
    yy, xx = np.mgrid[0:H, 0:W]
    fur = (h >= 6) & (h <= 30) & (s > 70) & (v > 55)
    red = ((h <= 6) | (h >= 160)) & (s > 90) & (v > 45)          # 紅緞帶
    warm = ((r - b) > 32) & (r > 45) & (r >= g)
    # 頭的左側背光暗毛（背景是藍天與灰色窗框，暗但仍偏暖）
    warm_dark = ((r - b) > 10) & ((r - b) > 0.28 * r) & (r > 24) & (yy < 950) & (xx < 700)
    # 窗台（右下斜帶）顏色接近暗毛：在那一帶只接受亮的毛
    ledge = (yy > 1085 + (xx - 840) * (1400 - 1085) / (1536 - 840)) & (xx > 800)
    cand = (fur | red | warm | warm_dark) & ~(ledge & (v < 120))
    m = cand.astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, _ell(7))
    m = _fill_holes(_largest(m))
    # GrabCut 只修邊界
    gc = np.full((H, W), cv2.GC_BGD, np.uint8)
    gc[cv2.dilate(m, _ell(20)) > 0] = cv2.GC_PR_BGD
    gc[m > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(m, _ell(4)) > 0] = cv2.GC_FGD
    gc[ledge & (v < 100) & (m == 0)] = cv2.GC_BGD
    bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(im, gc, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
    g2 = np.where((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    return _fill_holes(_largest(g2))


def _norm_blur(img: np.ndarray, w: np.ndarray, sigma: float) -> np.ndarray:
    """只用 w>0 的像素做模糊（normalized convolution）：估計附近的前景色／背景色。"""
    w = w.astype(np.float32)
    num = cv2.GaussianBlur(img * w[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(w, (0, 0), sigma)[..., None]
    return num / np.maximum(den, 1e-4)


def matte(im: np.ndarray, hard: np.ndarray, erase=None) -> tuple[np.ndarray, np.ndarray]:
    """回傳 (去藍邊後的 BGR, alpha 0–1)。邊界帶內用「附近前景色 vs 附近背景色」投影估 alpha，保留毛尖。"""
    I = im.astype(np.float32)
    inner = cv2.erode(hard, _ell(6)) > 0
    outer = cv2.dilate(hard, _ell(14)) > 0
    band = outer & ~inner
    F = _norm_blur(I, inner, 10)
    # 背景色：只取遠一點的背景，避免把毛算進去
    bgm = ~(cv2.dilate(hard, _ell(22)) > 0)
    B = _norm_blur(I, bgm, 18)
    d = F - B
    dd = (d * d).sum(-1)
    a_col = np.clip(((I - B) * d).sum(-1) / np.maximum(dd, 1.0), 0, 1)
    conf = np.clip((np.sqrt(dd) - 25) / 60, 0, 1)        # 前景背景顏色差太小（暗毛對黑包包）就不信任顏色
    soft = cv2.GaussianBlur(hard.astype(np.float32) / 255, (0, 0), 2.0)
    a_band = conf * a_col + (1 - conf) * soft
    # 硬遮罩外面的毛尖：顏色說是毛才收（a_col 夠高），否則 0
    a = np.where(inner, 1.0, np.where(band, a_band, 0.0)).astype(np.float32)
    a = np.where((hard == 0) & band, a * np.clip((a_col - 0.25) / 0.5, 0, 1), a)
    # 去雜點：很小的孤立 alpha 清掉
    a = cv2.medianBlur((a * 255).astype(np.uint8), 3).astype(np.float32) / 255
    a = np.where(inner, 1.0, a)
    # 和熊身體不相連的碎片（窗框、橋的反光）整塊清掉
    keep = _largest(((a > 0.03) * 255).astype(np.uint8)) > 0
    a = np.where(keep, a, 0.0).astype(np.float32)
    # 人工確認過的背景碎片（原圖座標）：右手掌下緣黏著的一小片反光
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    furlike = (hsv[..., 1] > 95) & (hsv[..., 0] >= 6) & (hsv[..., 0] <= 30) & (hsv[..., 2] > 70)
    for x0, y0, x1, y1 in (ERASE if erase is None else erase):   # 只清掉框內「不像毛」的像素，毛保留
        sub = a[y0:y1, x0:x1]
        sub[~furlike[y0:y1, x0:x1]] = 0
    # 去藍邊：顏色 = (I − (1−a)B) / a，再和附近的毛色混合；藍色多於紅色的一律換成毛色
    aa = np.maximum(a, 0.05)[..., None]
    Fc = np.clip((I - (1 - aa) * B) / aa, 0, 255)
    wmix = np.clip((a - 0.2) / 0.6, 0, 1)[..., None]
    col = wmix * Fc + (1 - wmix) * F
    col = np.where(band[..., None], col, I)
    blueish = band & (col[..., 0] > col[..., 2] * 0.92)
    col[blueish] = F[blueish]
    return col.astype(np.uint8), a


def build(force: bool = False) -> Path:
    out = OUT_DIR / "bear_full.png"
    if out.exists() and not force:
        return out
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    im = cv2.imread(str(SRC))
    hard = hard_mask(im)
    col, a = matte(im, hard)
    rgba = np.dstack([col, (a * 255).astype(np.uint8)])
    ys, xs = np.where(a > 0.02)
    x0, y0, x1, y1 = max(0, xs.min() - 4), max(0, ys.min() - 4), xs.max() + 5, ys.max() + 1
    crop = rgba[y0:y1, x0:x1]
    cv2.imwrite(str(out), crop)
    cv2.imwrite(str(OUT_DIR / "hard_mask.png"), hard[y0:y1, x0:x1])
    (OUT_DIR / "bear_full_meta.json").write_text(json.dumps({"src": SRC.name, "offset": [int(x0), int(y0)],
                                                             "size": [int(x1 - x0), int(y1 - y0)]}), encoding="utf-8")
    return out


if __name__ == "__main__":
    print(build(force=True))
