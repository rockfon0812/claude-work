"""熊博士（Dr. Bear）：角色繪製（分件）與表演控制（呼吸、眨眼、對嘴、姿勢、進出場）。

角色依據 assets/outro/bear_src/bear_circle.png 的金棕色絨毛泰迪熊：淺色口鼻、圓耳、黑色小眼睛，
紅色緞帶改成紅色領結；加上金框圓眼鏡、深藍學院西裝外套、胸前紅色口袋巾，手持教鞭。

座標系：角色畫在 1400×1320「單位」的畫布上（身體中線 x=700，腳底 y≈1290），
最後縮成實際像素。所有部件分開畫，動畫時再組合：身體 → 頭（眼、嘴、眉組合）→ 手臂（姿勢）。
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

from common import ROOT
from .gfx import Sketch, catmull_closed, ink, paste, render_part

VERSION = "bear-v10"   # 改了畫法就改版號，快取會自動重建
UW, UH = 1400, 1320   # 單位畫布
CX = 700
HEAD_BOX = (330, 0, 1070, 650)     # 頭部貼圖範圍（單位）
NECK = (700, 585)                   # 頭的轉動支點
HEAD_SCALE = 0.9                    # 頭身比：頭縮小一點，看起來比較成熟（不像幼兒角色）
SPRITE_DIR = ROOT / "assets" / "bear" / "sprites"

# ---------- 配色（取自絨毛熊照片：金棕毛、淺色口鼻、深色眼珠、紅緞帶） ----------
FUR = (198, 134, 60)
FUR_SHADE = (148, 88, 34)
FUR_LIGHT = (232, 178, 102)
MUZZLE = (240, 212, 166)
MUZZLE_SHADE = (212, 170, 118)
INNER_EAR = (226, 168, 112)
OUTLINE = (70, 40, 20)
NOSE = (48, 30, 24)
EYE = (30, 20, 18)
JACKET = (42, 58, 94)
JACKET_SHADE = (24, 32, 58)
JACKET_LIGHT = (74, 94, 138)
LAPEL = (52, 70, 110)
JACKET_OL = (18, 22, 38)
SHIRT = (248, 243, 232)
SHIRT_SHADE = (210, 200, 186)
BOW = (204, 30, 46)
BOW_SHADE = (132, 14, 28)
BOW_LIGHT = (246, 104, 112)
GOLD = (216, 172, 66)
GOLD_DARK = (146, 106, 28)
GOLD_LIGHT = (255, 230, 150)
MOUTH_IN = (110, 34, 38)
TONGUE = (226, 110, 112)
STICK = (120, 78, 42)

EYES = ("open", "half", "closed")
MOUTHS = ("closed", "small", "wide")
BROWS = ("neutral", "raised", "serious")
POSES = ("rest", "point", "explain", "think", "wave")
POSE_FRAMES = {"wave": 2}   # 揮手有兩格，輪流播放

OW = 7.0        # 外描邊（單位）
OW_THIN = 5.0


def _mx(x: float) -> float:
    return 2 * CX - x


# ======================================================================
# 繪製
# ======================================================================

class BearArtist:
    def __init__(self, height_px: int = 1000, ss: int = 3):
        self.sk = Sketch(UW, UH, height_px / UH, ss)
        self.height_px = height_px

    def _new(self) -> Image.Image:
        return Image.new("RGBA", self.sk.size, (0, 0, 0, 0))

    def _finish(self, layer: Image.Image, box=None) -> Image.Image:
        """裁切（單位座標框）並縮回實際尺寸（超取樣抗鋸齒）。"""
        sk = self.sk
        if box is None:
            box = (0, 0, UW, UH)
        crop = layer.crop(tuple(int(round(v * sk.k)) for v in box))
        w = int(round((box[2] - box[0]) * sk.k / sk.ss))
        h = int(round((box[3] - box[1]) * sk.k / sk.ss))
        return crop.resize((w, h), Image.LANCZOS)

    # ---------------- 身體 ----------------
    def body(self) -> Image.Image:
        sk = self.sk
        L = self._new()
        # 腿與腳
        for sx in (-1, 1):
            m = sk.ellipse(sk.mask(), CX + sx * 112, 1150, 100, 118)
            render_part(sk, m, FUR, OUTLINE, OW, FUR_SHADE, FUR_LIGHT, layer=L)
        for sx in (-1, 1):
            m = sk.ellipse(sk.mask(), CX + sx * 128, 1242, 118, 56)
            render_part(sk, m, FUR, OUTLINE, OW, FUR_SHADE, FUR_LIGHT, depth=16, layer=L)
            for j in (-1, 1):   # 腳趾分線
                ink(sk, sk.curve(sk.mask(), [(CX + sx * 128 + j * 34, 1262), (CX + sx * 128 + j * 30, 1278),
                                             (CX + sx * 128 + j * 32, 1292)], 5), FUR_SHADE, 0.8, layer=L)
        # 外套（軀幹）
        torso = sk.blob(sk.mask(), [(CX, 572), (CX + 150, 584), (CX + 212, 632), (CX + 236, 740), (CX + 246, 880),
                                    (CX + 236, 1010), (CX + 196, 1100), (CX + 100, 1132), (CX, 1138),
                                    (CX - 100, 1132), (CX - 196, 1100), (CX - 236, 1010), (CX - 246, 880),
                                    (CX - 236, 740), (CX - 212, 632), (CX - 150, 584)], 16)
        render_part(sk, torso, JACKET, JACKET_OL, OW, JACKET_SHADE, JACKET_LIGHT, shade_amt=0.75,
                    light_amt=0.35, depth=34, soft=20, layer=L)
        # 襯衫 V 領
        shirt = sk.poly(sk.mask(), [(CX - 78, 588), (CX + 78, 588), (CX + 6, 812), (CX - 6, 812)])
        render_part(sk, shirt, SHIRT, JACKET_OL, OW_THIN, SHIRT_SHADE, None, depth=14, layer=L)
        # 翻領（左右）
        for sx in (-1, 1):
            pts = [(CX + sx * 70, 586), (CX + sx * 2, 815), (CX + sx * 36, 832), (CX + sx * 128, 712),
                   (CX + sx * 98, 690), (CX + sx * 132, 650), (CX + sx * 110, 590)]
            lap = sk.poly(sk.mask(), pts)
            render_part(sk, lap, LAPEL, JACKET_OL, OW_THIN, JACKET_SHADE, JACKET_LIGHT, depth=12, soft=8,
                        light_amt=0.55, layer=L)
        # 門襟線與鈕扣
        ink(sk, sk.stroke(sk.mask(), [(CX + 4, 830), (CX + 10, 1000), (CX + 4, 1120)], 6), JACKET_OL, layer=L)
        for y in (890, 985):
            m = sk.ellipse(sk.mask(), CX + 34, y, 15, 15)
            render_part(sk, m, GOLD, GOLD_DARK, 4, GOLD_DARK, GOLD_LIGHT, depth=5, soft=3, layer=L)
        # 胸前口袋與紅色口袋巾（熊的左胸＝畫面右側）
        pk = sk.poly(sk.mask(), [(CX + 118, 774), (CX + 128, 758), (CX + 145, 774), (CX + 160, 752),
                                 (CX + 174, 774), (CX + 190, 760), (CX + 196, 780), (CX + 118, 786)])
        render_part(sk, pk, BOW, BOW_SHADE, 4, BOW_SHADE, BOW_LIGHT, depth=6, soft=4, layer=L)
        ink(sk, sk.stroke(sk.mask(), [(CX + 106, 784), (CX + 206, 780)], 8), JACKET_OL, layer=L)
        # 紅色領結（取自照片的紅緞帶）
        self._bowtie(L)
        return self._finish(L)

    def _bowtie(self, L: Image.Image) -> None:
        sk = self.sk
        y = 612
        for sx in (-1, 1):
            lobe = sk.blob(sk.mask(), [(CX + sx * 18, y - 6), (CX + sx * 58, y - 36), (CX + sx * 96, y - 44),
                                       (CX + sx * 108, y - 10), (CX + sx * 104, y + 30), (CX + sx * 80, y + 46),
                                       (CX + sx * 46, y + 32), (CX + sx * 18, y + 8)], 12)
            render_part(sk, lobe, BOW, BOW_SHADE, OW_THIN, BOW_SHADE, BOW_LIGHT, depth=14, soft=10,
                        shade_amt=0.7, light_amt=0.6, layer=L)
            # 緞面皺褶
            ink(sk, sk.curve(sk.mask(), [(CX + sx * 30, y + 2), (CX + sx * 60, y - 8), (CX + sx * 88, y - 24)], 5),
                BOW_SHADE, 0.7, layer=L)
            ink(sk, sk.curve(sk.mask(), [(CX + sx * 32, y + 12), (CX + sx * 62, y + 20), (CX + sx * 86, y + 30)], 5),
                BOW_SHADE, 0.6, layer=L)
        knot = sk.blob(sk.mask(), [(CX - 24, y - 26), (CX + 24, y - 26), (CX + 28, y + 24), (CX - 28, y + 24)], 10)
        render_part(sk, knot, BOW, BOW_SHADE, OW_THIN, BOW_SHADE, BOW_LIGHT, depth=10, soft=6,
                    shade_amt=0.6, light_amt=0.7, layer=L)

    # ---------------- 頭 ----------------
    def head_base(self) -> Image.Image:
        sk = self.sk
        L = self._new()
        hx, hy = CX, 338
        # 耳朵
        for sx in (-1, 1):
            m = sk.ellipse(sk.mask(), hx + sx * 205, 140, 92, 88)
            render_part(sk, m, FUR, OUTLINE, OW, FUR_SHADE, FUR_LIGHT, layer=L)
            m = sk.ellipse(sk.mask(), hx + sx * 198, 150, 52, 50)
            render_part(sk, m, INNER_EAR, None, 0, FUR_SHADE, None, shade_amt=0.4, depth=14, layer=L)
        # 頭（圓臉＋兩頰蓬毛＋頭頂一撮毛）
        head = sk.mask()
        sk.ellipse(head, hx, hy, 262, 232)
        sk.ellipse(head, hx - 150, hy + 98, 140, 112)
        sk.ellipse(head, hx + 150, hy + 98, 140, 112)
        sk.blob(head, [(hx - 46, 118), (hx - 30, 82), (hx - 6, 96), (hx + 10, 72), (hx + 30, 94), (hx + 48, 116)], 10)
        # 臉緣毛茸茸的小鋸齒
        render_part(sk, head, FUR, OUTLINE, OW, FUR_SHADE, FUR_LIGHT, depth=34, soft=24, shade_amt=0.6, layer=L)
        # 毛流：幾道淡淡的短弧線
        for (x, y, a) in [(hx - 120, 168, -20), (hx + 115, 172, 20), (hx - 40, 140, -5), (hx + 50, 136, 8),
                          (hx - 200, 300, -60), (hx + 205, 300, 60)]:
            r = math.radians(a)
            p0 = (x - 22 * math.cos(r), y - 22 * math.sin(r))
            p2 = (x + 22 * math.cos(r), y + 22 * math.sin(r))
            ink(sk, sk.curve(sk.mask(), [p0, (x, y - 10), p2], 5), FUR_SHADE, 0.55, layer=L)
        # 口鼻
        mz = sk.mask()
        sk.ellipse(mz, hx, hy + 112, 128, 96)
        render_part(sk, mz, MUZZLE, OUTLINE, OW_THIN, MUZZLE_SHADE, None, depth=20, soft=16, shade_amt=0.6, layer=L)
        return L

    def nose(self, L: Image.Image) -> None:
        sk = self.sk
        hx, y = CX, 402
        n = sk.blob(sk.mask(), [(hx - 44, y - 18), (hx, y - 26), (hx + 44, y - 18), (hx + 30, y + 14), (hx, y + 28),
                                (hx - 30, y + 14)], 14)
        render_part(sk, n, NOSE, None, 0, None, None, layer=L)
        ink(sk, sk.ellipse(sk.mask(), hx - 14, y - 12, 15, 7, angle=-10), (255, 255, 255), 0.75, layer=L)

    def mouth(self, L: Image.Image, kind: str) -> None:
        sk = self.sk
        hx, y = CX, 432
        if kind == "closed":
            ink(sk, sk.stroke(sk.mask(), [(hx, 420), (hx, y + 10)], 7), OUTLINE, layer=L)
            ink(sk, sk.curve(sk.mask(), [(hx, y + 10), (hx - 22, y + 34), (hx - 54, y + 14)], 7), OUTLINE, layer=L)
            ink(sk, sk.curve(sk.mask(), [(hx, y + 10), (hx + 22, y + 34), (hx + 54, y + 14)], 7), OUTLINE, layer=L)
            return
        if kind == "small":
            top, depth, half = y + 8, 44, 40
        else:
            top, depth, half = y + 4, 82, 54
        ink(sk, sk.stroke(sk.mask(), [(hx, 420), (hx, top)], 7), OUTLINE, layer=L)
        shape = [(hx - half, top), (hx - half * 0.2, top + 4), (hx + half * 0.2, top + 4), (hx + half, top),
                 (hx + half * 0.7, top + depth * 0.7), (hx, top + depth), (hx - half * 0.7, top + depth * 0.7)]
        m = sk.blob(sk.mask(), shape, 12)
        render_part(sk, m, MOUTH_IN, OUTLINE, 6, None, None, layer=L)
        tg = sk.mask()
        sk.ellipse(tg, hx, top + depth * 0.82, half * 0.62, depth * 0.34)
        tg = Image.fromarray(np.minimum(np.asarray(tg), np.asarray(m)))
        ink(sk, tg, TONGUE, layer=L)

    def eyes(self, L: Image.Image, kind: str) -> None:
        sk = self.sk
        for ex in (CX - 92, CX + 92):
            ey = 326
            if kind == "open":
                m = sk.ellipse(sk.mask(), ex, ey, 21, 26)
                ink(sk, m, EYE, layer=L)
                ink(sk, sk.ellipse(sk.mask(), ex - 7, ey - 9, 7, 8), (255, 255, 255), 0.95, layer=L)
                ink(sk, sk.ellipse(sk.mask(), ex + 8, ey + 10, 3.5, 3.5), (255, 255, 255), 0.6, layer=L)
            elif kind == "half":
                m = sk.ellipse(sk.mask(), ex, ey + 4, 22, 22)
                cut = sk.poly(sk.mask(), [(ex - 40, ey - 40), (ex + 40, ey - 40), (ex + 40, ey), (ex - 40, ey)])
                m = Image.fromarray(np.minimum(np.asarray(m), 255 - np.asarray(cut)))
                ink(sk, m, EYE, layer=L)
                ink(sk, sk.stroke(sk.mask(), [(ex - 26, ey), (ex + 26, ey)], 7), OUTLINE, layer=L)
                ink(sk, sk.ellipse(sk.mask(), ex - 7, ey + 8, 5, 5), (255, 255, 255), 0.85, layer=L)
            else:
                ink(sk, sk.curve(sk.mask(), [(ex - 26, ey), (ex, ey + 14), (ex + 26, ey)], 8), EYE, layer=L)

    def glasses(self, L: Image.Image) -> None:
        sk = self.sk
        ey, R = 326, 66
        # 鏡腳（到臉側）
        for sx in (-1, 1):
            ink(sk, sk.stroke(sk.mask(), [(CX + sx * (92 + R + 2), ey - 10), (CX + sx * 196, ey - 18)], 9), GOLD_DARK,
                layer=L)
        for ex in (CX - 92, CX + 92):
            lens = sk.ellipse(sk.mask(), ex, ey, R, R)
            ink(sk, lens, (255, 255, 255), 0.10, layer=L)
            # 鏡片反光（斜的兩道）
            ink(sk, sk.stroke(sk.mask(), [(ex - 36, ey - 16), (ex - 14, ey - 40)], 9), (255, 255, 255), 0.55,
                layer=L)
            ink(sk, sk.stroke(sk.mask(), [(ex - 40, ey + 2), (ex - 34, ey - 6)], 6), (255, 255, 255), 0.45, layer=L)
            ring = sk.ellipse(sk.mask(), ex, ey, R + 7, R + 7)
            inner = sk.ellipse(sk.mask(), ex, ey, R - 5, R - 5)
            ring = Image.fromarray(np.minimum(np.asarray(ring), 255 - np.asarray(inner)))
            ink(sk, ring, GOLD_DARK, layer=L)
            ring2 = sk.ellipse(sk.mask(), ex, ey, R + 3, R + 3)
            inner2 = sk.ellipse(sk.mask(), ex, ey, R - 2, R - 2)
            ring2 = Image.fromarray(np.minimum(np.asarray(ring2), 255 - np.asarray(inner2)))
            ink(sk, ring2, GOLD, layer=L)
            hl = sk.curve(sk.mask(), [(ex - R * 0.75, ey - R * 0.55), (ex - R * 0.3, ey - R * 0.95),
                                      (ex + R * 0.1, ey - R * 1.0)], 3)
            ink(sk, hl, GOLD_LIGHT, 0.9, layer=L)
        # 鼻樑
        ink(sk, sk.curve(sk.mask(), [(CX - 28, ey - 10), (CX, ey - 26), (CX + 28, ey - 10)], 10), GOLD_DARK, layer=L)
        ink(sk, sk.curve(sk.mask(), [(CX - 28, ey - 12), (CX, ey - 27), (CX + 28, ey - 12)], 5), GOLD, layer=L)

    def brows(self, L: Image.Image, kind: str) -> None:
        sk = self.sk
        for sx in (-1, 1):
            ex = CX + sx * 92
            if kind == "neutral":
                pts = [(ex - sx * 38, 238), (ex, 228), (ex + sx * 36, 236)]
            elif kind == "raised":
                pts = [(ex - sx * 38, 222), (ex, 204), (ex + sx * 36, 214)]
            else:   # serious：眉頭（靠中間）壓低
                pts = [(ex - sx * 36, 250), (ex - sx * 2, 240), (ex + sx * 34, 232)]
                pts = [(ex + sx * 36, 228), (ex, 236), (ex - sx * 40, 252)]
            ink(sk, sk.curve(sk.mask(), pts, 15), (92, 54, 26), layer=L)

    # ---------------- 手臂 ----------------
    def _sleeve(self, L: Image.Image, pts) -> None:
        sk = self.sk
        m = sk.stroke(sk.mask(), pts, 98)
        render_part(sk, m, JACKET, JACKET_OL, OW, JACKET_SHADE, JACKET_LIGHT, shade_amt=0.7, light_amt=0.35,
                    depth=22, soft=14, layer=L)
        # 袖口白襯衫
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        d = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        cuff = sk.stroke(sk.mask(), [(x2 - ux * 6, y2 - uy * 6), (x2 + ux * 10, y2 + uy * 10)], 86)
        render_part(sk, cuff, SHIRT, JACKET_OL, OW_THIN, SHIRT_SHADE, None, depth=8, soft=6, layer=L)

    def _paw(self, L: Image.Image, x, y, r=54, open_palm=False, angle=0.0) -> None:
        sk = self.sk
        m = sk.ellipse(sk.mask(), x, y, r, r * 0.95, angle=angle)
        render_part(sk, m, FUR, OUTLINE, OW, FUR_SHADE, FUR_LIGHT, depth=14, soft=10, layer=L)
        if open_palm:
            a = math.radians(angle)

            def rot(dx, dy):
                return (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
            pad = sk.ellipse(sk.mask(), *rot(0, 10), r * 0.5, r * 0.42, angle=angle)
            render_part(sk, pad, MUZZLE, None, 0, MUZZLE_SHADE, None, depth=6, soft=5, layer=L)
            for dx, dy in ((-28, -26), (0, -36), (28, -26)):
                tp = sk.ellipse(sk.mask(), *rot(dx, dy), 11, 12, angle=angle)
                render_part(sk, tp, MUZZLE, None, 0, None, None, layer=L)

    def _stick(self, L: Image.Image, p0, p1) -> None:
        sk = self.sk
        ink(sk, sk.stroke(sk.mask(), [p0, p1], 20), OUTLINE, layer=L)
        ink(sk, sk.stroke(sk.mask(), [p0, p1], 12), STICK, layer=L)
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        d = math.hypot(dx, dy)
        tip0 = (p1[0] - dx / d * 34, p1[1] - dy / d * 34)
        ink(sk, sk.stroke(sk.mask(), [tip0, p1], 20), OUTLINE, layer=L)
        ink(sk, sk.stroke(sk.mask(), [tip0, p1], 12), BOW, layer=L)
        ink(sk, sk.stroke(sk.mask(), [(p0[0] + dx * 0.25, p0[1] + dy * 0.25 - 3), (tip0[0], tip0[1] - 3)], 3),
            (190, 140, 90), 0.8, layer=L)

    def arms(self, pose: str, frame: int = 0) -> Image.Image:
        L = self._new()
        shL, shR = (CX - 182, 672), (CX + 182, 672)
        rest_L = [shL, (CX - 236, 820), (CX - 214, 950)]

        def rest_left():
            self._sleeve(L, rest_L)
            self._paw(L, CX - 212, 988)

        def rest_right():
            pts = [(_mx(x), y) for x, y in rest_L]
            self._sleeve(L, pts)
            self._paw(L, _mx(CX - 212), 988)

        if pose == "rest":
            rest_left()
            rest_right()
        elif pose == "point":     # 右側手臂舉起教鞭，指向畫面右上方
            rest_left()
            self._stick(L, (CX + 392, 492), (CX + 640, 236))
            self._sleeve(L, [shR, (CX + 300, 628), (CX + 380, 520)])
            self._paw(L, CX + 396, 492, angle=-40)
        elif pose == "explain":   # 右手攤開手掌（解說）
            rest_left()
            self._sleeve(L, [shR, (CX + 296, 812), (CX + 352, 672)])
            self._paw(L, CX + 362, 628, r=58, open_palm=True, angle=14)
        elif pose == "think":     # 左手托下巴，右手橫在肚子前
            self._sleeve(L, [shR, (CX + 196, 880), (CX - 40, 902)])
            self._paw(L, CX - 74, 900, angle=10)
            self._sleeve(L, [shL, (CX - 170, 870), (CX - 70, 640)])
            self._paw(L, CX - 56, 596, angle=-20)
        elif pose == "wave":      # 右手舉高揮手（兩格）
            rest_left()
            if frame == 0:
                self._sleeve(L, [shR, (CX + 320, 600), (CX + 346, 452)])
                self._paw(L, CX + 350, 406, r=58, open_palm=True, angle=-6)
            else:
                self._sleeve(L, [shR, (CX + 322, 604), (CX + 402, 470)])
                self._paw(L, CX + 424, 430, r=58, open_palm=True, angle=24)
        else:
            raise ValueError(f"未知的姿勢：{pose}（可用：{', '.join(POSES)}）")
        return self._finish(L)

    # ---------------- 頭部各表情 ----------------
    def head_layers(self) -> dict[str, Image.Image]:
        out = {}
        base = self.head_base()
        out["head"] = self._finish(base, HEAD_BOX)
        for kind in EYES:
            L = self._new()
            self.eyes(L, kind)
            out[f"eyes_{kind}"] = self._finish(L, HEAD_BOX)
        for kind in MOUTHS:
            L = self._new()
            self.mouth(L, kind)
            self.nose(L)
            out[f"mouth_{kind}"] = self._finish(L, HEAD_BOX)
        for kind in BROWS:
            L = self._new()
            self.brows(L, kind)
            out[f"brows_{kind}"] = self._finish(L, HEAD_BOX)
        L = self._new()
        self.glasses(L)
        out["glasses"] = self._finish(L, HEAD_BOX)
        return out


def build_sprites(height_px: int = 1000, force: bool = False) -> dict[str, Image.Image]:
    """畫出全部分件並存在 assets/bear/sprites/（有快取就直接讀）。"""
    meta = SPRITE_DIR / "meta.json"
    names = (["body", "head", "glasses"] + [f"eyes_{k}" for k in EYES] + [f"mouth_{k}" for k in MOUTHS]
             + [f"brows_{k}" for k in BROWS]
             + [f"arms_{p}_{f}" for p in POSES for f in range(POSE_FRAMES.get(p, 1))])
    if not force and meta.exists():
        info = json.loads(meta.read_text(encoding="utf-8"))
        if info.get("version") == VERSION and info.get("height") == height_px and \
                all((SPRITE_DIR / f"{n}.png").exists() for n in names):
            return {n: Image.open(SPRITE_DIR / f"{n}.png").convert("RGBA") for n in names}
    SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    art = BearArtist(height_px)
    sp: dict[str, Image.Image] = {"body": art.body()}
    sp.update(art.head_layers())
    for p in POSES:
        for f in range(POSE_FRAMES.get(p, 1)):
            sp[f"arms_{p}_{f}"] = art.arms(p, f)
    for n, im in sp.items():
        im.save(SPRITE_DIR / f"{n}.png")
    meta.write_text(json.dumps({"version": VERSION, "height": height_px,
                                "unit_canvas": [UW, UH], "head_box": HEAD_BOX, "neck": NECK}), encoding="utf-8")
    return sp


# ======================================================================
# 組合與表演
# ======================================================================

class BearRig:
    """把分件組成一張熊；依高度快取縮放後的分件。"""

    def __init__(self, sprites: dict[str, Image.Image]):
        self.master = sprites
        self.master_h = sprites["body"].height
        self._scaled: dict = {}
        self._heads: dict = {}

    def _get(self, name: str, h: int, flip: bool) -> Image.Image:
        key = (name, h, flip)
        im = self._scaled.get(key)
        if im is None:
            src = self.master[name]
            s = h / self.master_h
            im = src.resize((max(1, round(src.width * s)), max(1, round(src.height * s))), Image.LANCZOS)
            if flip:
                im = ImageOps.mirror(im)
            self._scaled[key] = im
        return im

    def head(self, h: int, eyes: str, mouth: str, brows: str, tilt: float, flip: bool) -> Image.Image:
        """頭部貼圖（已套 HEAD_SCALE）；h 是整隻熊的高度。"""
        h = int(round(h * HEAD_SCALE))
        tilt = round(tilt * 2) / 2   # 0.5 度量化，方便快取
        key = (h, eyes, mouth, brows, tilt, flip)
        im = self._heads.get(key)
        if im is None:
            base = self._get("head", h, flip).copy()
            for n in (f"mouth_{mouth}", f"eyes_{eyes}", "glasses", f"brows_{brows}"):
                base.alpha_composite(self._get(n, h, flip))
            if tilt:
                s = h / UH
                px = (NECK[0] - HEAD_BOX[0]) * s
                if flip:
                    px = base.width - px
                py = (NECK[1] - HEAD_BOX[1]) * s
                base = base.rotate(-tilt if flip else tilt, resample=Image.BICUBIC, center=(px, py))
            if len(self._heads) > 600:
                self._heads.clear()
            self._heads[key] = im = base
        return im

    def compose(self, h: int, pose: str, pose_frame: int, eyes: str, mouth: str, brows: str,
                body_dy: float = 0.0, head_dy: float = 0.0, tilt: float = 0.0, flip: bool = False) -> Image.Image:
        """回傳一張整隻熊的 RGBA（尺寸＝單位畫布縮放後，再加上方餘裕）。"""
        s = h / UH
        W, H = round(UW * s), round(UH * s)
        pad = int(30 * s) + 4
        canvas = Image.new("RGBA", (W, H + pad), (0, 0, 0, 0))
        body = self._get("body", h, flip)
        paste(canvas, body, 0, pad + body_dy)
        hd = self.head(h, eyes, mouth, brows, tilt, flip)
        hs = s * HEAD_SCALE   # 以脖子為支點縮放
        nx = NECK[0] * s - (NECK[0] - HEAD_BOX[0]) * hs
        if flip:
            nx = W - nx - hd.width
        ny = NECK[1] * s - (NECK[1] - HEAD_BOX[1]) * hs
        paste(canvas, hd, nx, pad + ny + body_dy + head_dy)
        nf = POSE_FRAMES.get(pose, 1)
        arms = self._get(f"arms_{pose}_{pose_frame % nf}", h, flip)
        paste(canvas, arms, 0, pad + body_dy)
        return canvas


class Performance:
    """一個場景裡熊的表演時間表：姿勢、眉毛、眨眼、對嘴。純函數（給時間就回傳狀態），方便多行程平行算圖。"""

    def __init__(self, spec: dict, duration: float, mouth_levels: list[int] | None, fps: int, seed: int = 7):
        self.spec = spec
        self.fps = fps
        self.duration = duration
        self.mouth = mouth_levels or []
        cues = spec.get("poses") or [{"t": 0, "pose": spec.get("pose", "rest")}]
        self.cues = sorted(cues, key=lambda c: c.get("t", 0))
        # 眨眼排程：每 2.4–5 秒一次，偶爾連眨兩下
        rnd = random.Random(seed)
        t, blinks = rnd.uniform(0.8, 2.0), []
        while t < duration + 1:
            blinks.append(t)
            if rnd.random() < 0.18:
                blinks.append(t + 0.32)
            t += rnd.uniform(2.4, 5.0)
        self.blinks = blinks

    def state(self, t: float) -> dict:
        pose, brows, eyes_force, tilt_force = "rest", "neutral", None, None
        last_change = -10.0
        for c in self.cues:
            if c.get("t", 0) <= t:
                if c.get("pose") and c["pose"] != pose:
                    last_change = c.get("t", 0)
                pose = c.get("pose", pose)
                brows = c.get("brows", brows)
                eyes_force = c.get("eyes", eyes_force)
                tilt_force = c.get("tilt", tilt_force)
        # 眨眼
        eyes = "open"
        for b in self.blinks:
            dt = t - b
            if 0 <= dt < 0.2:
                eyes = "half" if dt < 0.05 or dt >= 0.14 else "closed"
                break
        if eyes_force and eyes == "open":
            eyes = eyes_force
        # 對嘴
        fi = int(t * self.fps)
        lvl = self.mouth[fi] if 0 <= fi < len(self.mouth) else 0
        mouth = MOUTHS[lvl]
        # 呼吸與點頭
        breath = math.sin(2 * math.pi * t / 3.4)
        body_dy = breath * 0.006
        speak = 0.0
        if self.mouth:
            lo, hi = max(0, fi - 3), min(len(self.mouth), fi + 3)
            speak = sum(self.mouth[lo:hi]) / max(1, (hi - lo) * 2)
        head_dy = math.sin(2 * math.pi * t / 3.4 - 0.6) * 0.004 + speak * 0.006 * math.sin(t * 9.0)
        tilt = math.sin(2 * math.pi * t / 5.3) * 1.2
        if pose == "think":
            tilt += 5
        if tilt_force is not None:
            tilt = float(tilt_force)
        # 換姿勢時小彈跳
        since = t - last_change
        pop = 0.0
        if 0 <= since < 0.35:
            pop = -math.sin(since / 0.35 * math.pi) * 0.012
        frame = int(t / 0.28) % 2 if pose == "wave" else 0
        return {"pose": pose, "frame": frame, "brows": brows, "eyes": eyes, "mouth": mouth,
                "body_dy": body_dy + pop, "head_dy": head_dy, "tilt": tilt}


def mouth_levels_from_env(env: np.ndarray) -> list[int]:
    """每格音量（0–1）→ 嘴型 0 閉、1 小開、2 大開；去掉單格抖動。"""
    if len(env) == 0:
        return []
    lv = np.zeros(len(env), dtype=int)
    lv[env > 0.16] = 1
    lv[env > 0.52] = 2
    out = lv.copy()
    for i in range(1, len(lv) - 1):   # 單格孤立值跟鄰居
        if lv[i - 1] == lv[i + 1] != lv[i]:
            out[i] = lv[i - 1]
    return out.tolist()
