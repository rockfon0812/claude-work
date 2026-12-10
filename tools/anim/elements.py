"""資訊圖表元件（會動畫進場）：title／bullets／linechart／counter／timeline／flags／quote／text／tag／ticker／image。

每個元件在場景 JSON 裡長這樣（共通欄位）：
  {"type": "...", "start": 秒, "end": 秒或 null, "box": [x, y, w, h] 或 "board",
   "in": "fade|up|left|right|pop|wipe|none", "out": "fade|none", "style": "light|dark|chalk|plain",
   "layer": "overlay|world", "sfx": "pop"}
box 是正規化座標（0–1，相對畫布寬高）；"board" ＝ 背景的黑板／主要內容區。
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import ROOT
from .gfx import (clamp, drop_shadow, ease_in_out, ease_out, ease_out_back, font, paste, rounded_rect,
                  text_block, text_sprite, text_width, with_alpha, wrap)

# ---------------------------------------------------------------- 風格

STYLES = {
    "light": {"card": (255, 251, 243, 240), "edge": (226, 208, 180, 255), "text": (46, 34, 24), "sub": (110, 90, 70),
              "accent": (200, 40, 50), "accent2": (40, 90, 160), "grid": (0, 0, 0, 28), "axis": (90, 76, 60),
              "up": (24, 150, 80), "down": (210, 40, 50), "shadow": True},
    "dark": {"card": (16, 24, 46, 228), "edge": (90, 110, 160, 255), "text": (246, 246, 250), "sub": (170, 184, 210),
             "accent": (255, 196, 64), "accent2": (110, 190, 255), "grid": (255, 255, 255, 30),
             "axis": (180, 190, 210), "up": (70, 220, 130), "down": (255, 90, 90), "shadow": True},
    "chalk": {"card": None, "edge": None, "text": (244, 244, 236), "sub": (206, 220, 210), "accent": (255, 214, 110),
              "accent2": (150, 210, 255), "grid": (255, 255, 255, 34), "axis": (220, 228, 220),
              "up": (140, 230, 150), "down": (255, 130, 120), "shadow": False},
    "plain": {"card": None, "edge": None, "text": (255, 255, 255), "sub": (230, 230, 240), "accent": (255, 210, 80),
              "accent2": (120, 200, 255), "grid": (255, 255, 255, 40), "axis": (230, 230, 240),
              "up": (70, 220, 130), "down": (255, 90, 90), "shadow": False, "stroke": True},
}


def _rgb(c, default):
    if c is None:
        return default
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(c)


class Element:
    default_in = "fade"
    in_dur = 0.5
    out_dur = 0.4

    def __init__(self, spec: dict, W: int, H: int, board: tuple, default_style: str):
        self.spec = spec
        self.W, self.H = W, H
        box = spec.get("box", "board")
        if box == "board":
            bx, by, bw, bh = board
            m = 0.025
            box = [bx + m * bw / max(bw, 1e-6) * 0.6, by + m, bw - m * 1.2, bh - m * 2]
        self.x, self.y = int(box[0] * W), int(box[1] * H)
        self.w, self.h = max(8, int(box[2] * W)), max(8, int(box[3] * H))
        self.start = float(spec.get("start", 0))
        self.end = spec.get("end")
        self.end = float(self.end) if self.end is not None else None
        self.anim_in = spec.get("in", self.default_in)
        self.anim_out = spec.get("out", "fade")
        self.in_dur = float(spec.get("in_seconds", self.in_dur))
        st = spec.get("style") or (default_style if spec.get("box", "board") == "board" else
                                   ("dark" if default_style in ("chalk", "dark") else "light"))
        self.st = dict(STYLES.get(st, STYLES["light"]))
        self.style_name = st
        if spec.get("accent"):
            self.st["accent"] = _rgb(spec["accent"], self.st["accent"])
        # 放在黑板上的元件預設跟著背景一起運鏡（world），其他浮在最上層（overlay）
        self.layer = spec.get("layer", "world" if spec.get("box", "board") == "board" else "overlay")
        self._cache = None

    # 尺寸單位：以畫布短邊為準，16:9 與 9:16 的字一樣大
    def px(self, v: float) -> int:
        return int(v * min(self.W, self.H))

    def card(self, w=None, h=None) -> Image.Image:
        w, h = w or self.w, h or self.h
        if self.st["card"] is None:
            return Image.new("RGBA", (w, h), (0, 0, 0, 0))
        return rounded_rect((w, h), self.px(0.025), self.st["card"], self.st["edge"], 2)

    def content(self, t: float) -> tuple[Image.Image, bool]:
        """回傳 (貼圖, 是否已靜止)。子類別實作。"""
        raise NotImplementedError

    def anim_done_at(self) -> float:
        return self.in_dur

    def render(self, frame: Image.Image, t: float) -> None:
        lt = t - self.start
        if lt < 0:
            return
        a_out = 1.0
        if self.end is not None and t >= self.end:
            if self.anim_out == "none" or t >= self.end + self.out_dur:
                return
            a_out = 1 - ease_in_out((t - self.end) / self.out_dur)
        if self._cache is not None:
            img = self._cache
        else:
            img, static = self.content(lt)
            img = self._with_shadow(img)
            if static and lt >= self.anim_done_at():
                self._cache = img
        pad = (img.width - self.w) // 2 if img.width > self.w else 0
        padh = (img.height - self.h) // 2 if img.height > self.h else 0
        x, y = self.x - pad, self.y - padh
        p = ease_out(lt / self.in_dur) if self.in_dur > 0 else 1.0
        a = p if self.anim_in != "none" else 1.0
        if self.anim_in == "up":
            y += (1 - p) * self.px(0.05)
        elif self.anim_in == "left":
            x -= (1 - p) * self.px(0.08)
        elif self.anim_in == "right":
            x += (1 - p) * self.px(0.08)
        elif self.anim_in == "pop" and p < 1:
            s = 0.6 + 0.4 * ease_out_back(lt / self.in_dur)
            nw, nh = max(1, int(img.width * s)), max(1, int(img.height * s))
            img = img.resize((nw, nh), Image.BILINEAR)
            x += (self.w + 2 * pad - nw) / 2
            y += (self.h + 2 * padh - nh) / 2
            a = min(1.0, p * 2)
        elif self.anim_in == "wipe" and p < 1:
            img = img.crop((0, 0, max(1, int(img.width * p)), img.height))
            a = 1.0
        paste(frame, with_alpha(img, a * a_out), x, y)

    def _with_shadow(self, img: Image.Image) -> Image.Image:
        """卡片陰影只算一次（用卡片形狀），每格把內容疊上去。"""
        if not (self.st.get("shadow") and self.st["card"] is not None) or img.size != (self.w, self.h):
            return img
        if getattr(self, "_shadow", None) is None:
            self._shadow = drop_shadow(self.card(), (0, self.px(0.008)), self.px(0.012), 0.3)
            self._shadow_pad = (self._shadow.width - self.w) // 2
            sh = self._shadow.copy()
            # 只留陰影（卡片本體由內容自己畫）
            m = Image.new("L", sh.size, 0)
            m.paste(self.card().getchannel("A"), (self._shadow_pad, self._shadow_pad))
            a = np.asarray(sh.getchannel("A")).astype(np.int16) - np.asarray(m).astype(np.int16)
            sh.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
            self._shadow = sh
        out = self._shadow.copy()
        out.alpha_composite(img, (self._shadow_pad, self._shadow_pad))
        return out


# ---------------------------------------------------------------- 標題卡


class Title(Element):
    default_in = "pop"

    def content(self, t):
        if getattr(self, "_base", None) is None:
            sp = self.spec
            card = self.card()
            size = self.px(sp.get("size", 0.085))
            maxw = int(self.w * 0.9)
            s0 = size
            while text_width(sp["text"], size) > maxw and size > s0 * 0.72:   # 先縮字，盡量一行
                size = int(size * 0.95)
            if text_width(sp["text"], size) <= maxw:
                lines = [sp["text"]]
            else:   # 還是太長：用中文斷行規則（標點優先、各行平均、不留孤字）分兩行以上
                size = s0
                while True:
                    lines = wrap(sp["text"], size, maxw)
                    if len(lines) <= 2 or size < 20:
                        break
                    size = int(size * 0.93)
            stroke = self.px(0.006) if self.st.get("stroke") else 0
            tb = text_block(lines, size, self.st["text"], "center", 1.2, stroke, (0, 0, 0))
            sub = None
            if sp.get("sub"):
                ss = self.px(sp.get("sub_size", 0.04))
                sub = text_block(wrap(sp["sub"], ss, int(self.w * 0.9)), ss, self.st["sub"], "center", 1.3,
                                 self.px(0.004) if self.st.get("stroke") else 0)
            total = tb.height + (sub.height + self.px(0.04) if sub else 0)
            y = (self.h - total) // 2
            paste(card, tb, (self.w - tb.width) / 2, y)
            self._bar_y = y + tb.height + self.px(0.012)
            if sub:
                paste(card, sub, (self.w - sub.width) / 2, y + tb.height + self.px(0.04))
            self._base = card
            self._bar_w = min(self.w * 0.5, tb.width * 0.6)
        img = self._base.copy()
        p = ease_out((t - 0.25) / 0.6)
        if p > 0:
            d = ImageDraw.Draw(img)
            bw = self._bar_w * p
            d.rounded_rectangle(((self.w - bw) / 2, self._bar_y, (self.w + bw) / 2, self._bar_y + self.px(0.008)),
                                radius=self.px(0.004), fill=self.st["accent"])
        return img, t > 0.9

    def anim_done_at(self):
        return max(self.in_dur, 0.9)


# ---------------------------------------------------------------- 條列


class Bullets(Element):
    default_in = "none"
    in_dur = 0.0

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        items = sp["items"]
        iv = float(sp.get("interval", 1.2))
        self.at = [float(x) for x in sp.get("at", [i * iv for i in range(len(items))])]
        # 預設字級：16:9 約短邊 5.5%、9:16 約 4.5%（手機上看得清楚）；放不下會自動縮小
        size = self.px(sp.get("size", 0.045 if self.H > self.W else 0.055))
        pad = self.px(0.035)
        stroke = self.px(0.004) if self.st.get("stroke") else 0
        while True:
            blocks = []
            for it in items:
                lines = wrap(it, size, self.w - pad * 2 - int(size * 1.2))
                blocks.append(text_block(lines, size, self.st["text"], "left", 1.3, stroke))
            gap = int(size * 0.55)
            total = sum(b.height for b in blocks) + gap * (len(blocks) - 1)
            if total <= self.h - pad * 2 or size <= self.px(0.03):
                break
            size = int(size * 0.92)
        self.size, self.blocks, self.pad = size, blocks, pad
        # 內容短時：行距拉開一點，整體垂直置中（略偏上），不要全擠在左上角
        free = self.h - pad * 2 - total
        if free > 0 and len(blocks) > 1:
            extra = min(free * 0.5 / (len(blocks) - 1), size * 0.9)
            gap += int(extra)
            total += int(extra) * (len(blocks) - 1)
        self.gap = gap
        self.y0 = pad + max(0, (self.h - pad * 2 - total) * 0.42)
        self.base = self.card()

    def anim_done_at(self):
        return self.at[-1] + 0.5 if self.at else 0

    def content(self, t):
        img = self.base.copy()
        y = self.y0
        d = ImageDraw.Draw(img)
        for at, blk in zip(self.at, self.blocks):
            p = ease_out((t - at) / 0.45)
            if p > 0:
                x = self.pad + int(self.size * 1.2) - (1 - p) * self.px(0.04)
                r = self.size * 0.2
                cy = y + self.size * 0.62
                d.ellipse((self.pad + r * 0.5 - (1 - p) * self.px(0.04), cy - r,
                           self.pad + r * 2.5 - (1 - p) * self.px(0.04), cy + r), fill=self.st["accent"])
                paste(img, with_alpha(blk, p), x, y)
            y += blk.height + self.gap
        return img, t > self.anim_done_at()


# ---------------------------------------------------------------- 折線圖


class LineChart(Element):
    """data：[[標籤, 數值], ...]。線條隨時間畫出來；可加 annotations [{"i": 索引, "text": "..."}]。"""
    default_in = "fade"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        data = sp["data"]
        self.labels = [str(d[0]) for d in data]
        self.vals = [float(d[1]) for d in data]
        self.n = len(self.vals)
        self.draw_s = float(sp.get("draw_seconds", 3.0))
        self.delay = float(sp.get("draw_delay", 0.4))
        self.dec = int(sp.get("decimals", 2))
        lo, hi = min(self.vals), max(self.vals)
        span = hi - lo or 1
        self.ymin = float(sp.get("y_min", lo - span * 0.15))
        self.ymax = float(sp.get("y_max", hi + span * 0.15))
        falling = self.vals[-1] < self.vals[0]
        self.color = _rgb(sp.get("color"), self.st["down"] if falling else self.st["up"])
        self._base = None

    def _geom(self):
        pad = self.px(0.03)
        ts = self.px(self.spec.get("title_size", 0.045))
        top = pad + (int(ts * 1.5) if self.spec.get("title") else 0)
        ls = self.px(0.028)
        left = pad + text_width(self._fmt(self.ymax), ls) + self.px(0.015)
        right = self.w - pad - self.px(0.06)
        bottom = self.h - pad - int(ls * 1.6)
        return pad, ts, top, ls, left, right, bottom

    def _fmt(self, v):
        return f"{v:,.{self.dec}f}"

    def _xy(self, i: float):
        pad, ts, top, ls, left, right, bottom = self.g
        x = left + (right - left) * (i / max(1, self.n - 1))
        v = self._val(i)
        y = bottom - (bottom - top) * (v - self.ymin) / (self.ymax - self.ymin)
        return x, y

    def _val(self, i: float):
        a = int(math.floor(i))
        b = min(self.n - 1, a + 1)
        f = i - a
        return self.vals[a] * (1 - f) + self.vals[b] * f

    def _build_base(self):
        sp = self.spec
        self.g = pad, ts, top, ls, left, right, bottom = self._geom()
        img = self.card()
        d = ImageDraw.Draw(img, "RGBA")
        tx = pad
        for code in sp.get("flags", []):   # 標題前的小國旗徽章
            dd = int(ts * 1.05)
            badge = flag_badge(code, dd)
            paste(img, badge, tx, pad * 0.8 + ts * 0.62 - badge.height / 2)
            tx += badge.width + self.px(0.006)
        if sp.get("title"):
            paste(img, text_sprite(sp["title"], ts, self.st["text"]), tx + (self.px(0.008) if tx > pad else 0),
                  pad * 0.8)
        # y 格線＋標籤
        ticks = int(sp.get("y_ticks", 4))
        for k in range(ticks + 1):
            v = self.ymin + (self.ymax - self.ymin) * k / ticks
            y = bottom - (bottom - top) * k / ticks
            d.line((left, y, right, y), fill=self.st["grid"], width=max(1, self.px(0.002)))
            s = text_sprite(self._fmt(v), ls, self.st["sub"], bold=False)
            paste(img, s, left - s.width - self.px(0.012), y - s.height / 2)
        d.line((left, bottom, right, bottom), fill=self.st["axis"], width=max(2, self.px(0.003)))
        # x 標籤
        xt = sp.get("x_ticks")
        if xt is None:
            k = max(1, (self.n - 1) // 4)
            xt = sorted(set(list(range(0, self.n, k)) + [self.n - 1]))
            if len(xt) > 2 and xt[-1] - xt[-2] < k * 0.6:
                xt.pop(-2)
        for i in xt:
            x, _ = self._xy(i)
            s = text_sprite(self.labels[i], ls, self.st["sub"], bold=False)
            xx = min(max(x - s.width / 2, left - self.px(0.02)), self.w - pad - s.width)
            paste(img, s, xx, bottom + ls * 0.35)
        if sp.get("unit"):
            s = text_sprite(sp["unit"], int(ls * 0.9), self.st["sub"], bold=False)
            paste(img, s, self.w - pad - s.width, pad * 0.9 + (ts * 0.25 if sp.get("title") else 0))
        self._base = img

    def anim_done_at(self):
        return self.delay + self.draw_s + 0.6

    def content(self, t):
        if self._base is None:
            self._build_base()
        p = ease_in_out((t - self.delay) / self.draw_s)
        img = self._base.copy()
        if p <= 0:
            return img, False
        S = 2
        ov = Image.new("RGBA", (self.w * S, self.h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        head = p * (self.n - 1)
        pts = [self._xy(i) for i in range(int(math.floor(head)) + 1)]
        hx, hy = self._xy(head)
        if pts[-1] != (hx, hy):
            pts.append((hx, hy))
        P = [(x * S, y * S) for x, y in pts]
        bottom = self.g[6]
        # 面積
        if len(P) > 1:
            area = Image.new("L", ov.size, 0)
            ImageDraw.Draw(area).polygon(P + [(P[-1][0], bottom * S), (P[0][0], bottom * S)], fill=70)
            fill = Image.new("RGBA", ov.size, self.color + (255,))
            ov.paste(fill, (0, 0), area)
            lw = max(3, self.px(0.007)) * S
            d.line(P, fill=self.color + (255,), width=lw, joint="curve")
            for x, y in (P[0], P[-1]):
                d.ellipse((x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2), fill=self.color + (255,))
        # 註記
        for an in self.spec.get("annotations", []):
            i = int(an["i"])
            if head + 1e-6 < i:
                continue
            ax, ay = self._xy(i)
            r = self.px(0.009) * S
            d.ellipse((ax * S - r, ay * S - r, ax * S + r, ay * S + r), fill=self.st["accent"] + (255,))
        ov = ov.reduce(2)   # 2 倍超取樣縮回（box 濾波，比 LANCZOS 快很多）
        img.alpha_composite(ov)
        for an in self.spec.get("annotations", []):
            i = int(an["i"])
            if head + 1e-6 < i:
                continue
            ax, ay = self._xy(i)
            q = ease_out((head - i) / 1.5 + 0.35)
            s = text_sprite(an["text"], self.px(0.03), self.st["accent"])
            above = an.get("pos", "above") == "above"
            ty = ay - s.height - self.px(0.02) if above else ay + self.px(0.02)
            paste(img, with_alpha(s, q), min(max(ax - s.width / 2, self.g[4]), self.w - s.width - self.g[0]), ty)
        # 線頭：發光點＋目前數值
        d2 = ImageDraw.Draw(img)
        r = self.px(0.012)
        glow = 0.5 + 0.5 * math.sin(t * 8)
        d2.ellipse((hx - r * (1.4 + glow * 0.4), hy - r * (1.4 + glow * 0.4), hx + r * (1.4 + glow * 0.4),
                    hy + r * (1.4 + glow * 0.4)), fill=self.color + (70,))
        d2.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(255, 255, 255), outline=self.color, width=max(2, r // 3))
        v = self._val(head)
        vs = text_sprite(self._fmt(v), self.px(0.04), self.color, self.px(0.004),
                         (255, 255, 255) if self.style_name == "light" else (20, 28, 40))
        vx = min(hx + r * 1.6, self.w - vs.width - self.px(0.005))
        vy = hy - vs.height - r if hy - vs.height - r > self.g[2] - self.px(0.03) else hy + r
        if vx < hx + r and hx > self.w * 0.6:   # 右邊放不下就放左上
            vx = hx - vs.width - r * 1.6
        paste(img, vs, vx, vy)
        return img, p >= 1 and t > self.anim_done_at()


# ---------------------------------------------------------------- 大數字計數器


class Counter(Element):
    default_in = "pop"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        self.value = float(sp["value"])
        self.v0 = float(sp.get("from", 0))
        self.count_s = float(sp.get("count_seconds", 2.0))
        self.dec = int(sp.get("decimals", 0 if float(self.value).is_integer() else 1))
        self.base = self.card()
        ns = self.px(sp.get("size", 0.2))
        self.ns = ns
        self.ss = int(ns * float(sp.get("suffix_ratio", 0.38)))
        self.ls = self.px(sp.get("label_size", 0.045))
        self.color = _rgb(sp.get("color"), self.st["accent"])

    def anim_done_at(self):
        return self.count_s + 0.6

    def content(self, t):
        sp = self.spec
        p = ease_out(t / self.count_s)
        v = self.v0 + (self.value - self.v0) * p
        num = f"{sp.get('prefix', '')}{v:,.{self.dec}f}"
        img = self.base.copy()
        stroke = self.px(0.006) if self.st.get("stroke") else 0
        ns_img = text_sprite(num, self.ns, self.color, stroke)
        suf = text_sprite(sp["suffix"], self.ss, self.st["text"], stroke // 2) if sp.get("suffix") else None
        lab = text_sprite(sp["label"], self.ls, self.st["sub"], stroke // 2) if sp.get("label") else None
        # 結束時彈一下
        pulse = 1.0
        if t > self.count_s:
            q = (t - self.count_s) / 0.35
            if q < 1:
                pulse = 1 + 0.08 * math.sin(q * math.pi)
        if pulse != 1.0:
            ns_img = ns_img.resize((int(ns_img.width * pulse), int(ns_img.height * pulse)), Image.BILINEAR)
        gap = int(self.ss * 0.25)
        tw = ns_img.width + (gap + suf.width if suf else 0)
        total_h = ns_img.height + (lab.height + self.px(0.01) if lab else 0)
        y = (self.h - total_h) / 2
        if lab:
            paste(img, lab, (self.w - lab.width) / 2, y)
            y += lab.height + self.px(0.01)
        x = (self.w - tw) / 2
        paste(img, ns_img, x, y)
        if suf:
            paste(img, suf, x + ns_img.width + gap, y + ns_img.height * 0.88 - suf.height * 0.95)
        return img, t > self.anim_done_at()


# ---------------------------------------------------------------- 時間軸


class Timeline(Element):
    """events：[{"date": "1990/10", "text": "英國加入 ERM"}, ...]；at 或 interval 控制每點出現時間。"""
    default_in = "fade"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        ev = sp["events"]
        iv = float(sp.get("interval", 1.0))
        self.at = [float(x) for x in sp.get("at", [0.3 + i * iv for i in range(len(ev))])]
        self.vertical = sp.get("orient", "auto") == "vertical" or (sp.get("orient", "auto") == "auto"
                                                                    and self.h > self.w)
        port = self.H > self.W
        ts = self.px(sp.get("size", 0.045 if port else 0.05))
        ds = self.px(sp.get("date_size", 0.05 if port else 0.055))
        self.base = self.card()
        n = len(ev)
        pad = self.px(0.04)
        # 字放不下就一起縮（最小到短邊 3%）
        while True:
            items, fits = [], True
            for i, e in enumerate(ev):
                if self.vertical:
                    row_h = (self.h - pad * 2) / n
                    y = pad + row_h * (i + 0.5)
                    pos = (pad + self.px(0.03), y)
                    tw = self.w - pad * 2 - self.px(0.09)
                    room = row_h - ds * 1.1
                else:
                    x = pad + (self.w - pad * 2) * (i + 0.5) / n
                    pos = (x, self.h * 0.36)
                    tw = int((self.w - pad * 2) / n * 0.94)
                    room = self.h * 0.64 - pad - self.px(0.035)
                date = text_sprite(e["date"], ds, self.st["accent"])
                if date.width > (tw if not self.vertical else self.w):
                    fits = False
                txt = None
                if e.get("text"):
                    txt = text_block(wrap(e["text"], ts, tw), ts, self.st["text"],
                                     "left" if self.vertical else "center", 1.22)
                    if txt.height > room or txt.width > tw + 4:
                        fits = False
                items.append((pos, date, txt))
            if fits or ts <= self.px(0.03):
                break
            ts, ds = int(ts * 0.92), int(ds * 0.94)
        self.ds, self.ts, self.items = ds, ts, items

    def anim_done_at(self):
        return self.at[-1] + 0.6

    def content(self, t):
        img = self.base.copy()
        d = ImageDraw.Draw(img)
        lw = max(3, self.px(0.005))
        p_line = ease_out(t / max(0.5, self.at[-1] + 0.3))
        (fx, fy), (lx, ly) = self.items[0][0], self.items[-1][0]
        if self.vertical:
            d.line((fx, fy, fx, fy + (ly - fy) * p_line), fill=self.st["axis"], width=lw)
        else:
            x0 = self.px(0.03)
            d.line((x0, fy, x0 + (self.w - 2 * x0) * p_line, fy), fill=self.st["axis"], width=lw)
        for at, (pos, date, txt) in zip(self.at, self.items):
            p = ease_out_back((t - at) / 0.45)
            if t < at:
                continue
            x, y = pos
            r = self.px(0.014) * clamp(p, 0, 1.3)
            d.ellipse((x - r, y - r, x + r, y + r), fill=self.st["accent"], outline=self.st["text"],
                      width=max(2, lw // 2))
            a = clamp((t - at) / 0.4)
            if self.vertical:
                paste(img, with_alpha(date, a), x + self.px(0.04), y - date.height * 0.85)
                if txt:
                    paste(img, with_alpha(txt, a), x + self.px(0.04), y + date.height * 0.15)
            else:
                paste(img, with_alpha(date, a), x - date.width / 2, y - date.height - self.px(0.03))
                if txt:
                    paste(img, with_alpha(txt, a), x - txt.width / 2, y + self.px(0.035))
        return img, t > self.anim_done_at()


# ---------------------------------------------------------------- 國旗徽章


def draw_flag(code: str, w: int, h: int) -> Image.Image:
    """自己畫的簡化國旗（平面色塊）。可用：UK DE US JP FR EU CH。"""
    S = 4
    W, H = w * S, h * S
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    code = code.upper()
    if code in ("UK", "GB"):
        blue, red = (1, 33, 105), (200, 16, 46)
        d.rectangle((0, 0, W, H), fill=blue)
        t = H * 0.2
        d.line((0, 0, W, H), fill=(255, 255, 255), width=int(t))
        d.line((0, H, W, 0), fill=(255, 255, 255), width=int(t))
        d.line((0, 0, W, H), fill=red, width=int(t * 0.4))
        d.line((0, H, W, 0), fill=red, width=int(t * 0.4))
        d.rectangle((W / 2 - H * 0.17, 0, W / 2 + H * 0.17, H), fill=(255, 255, 255))
        d.rectangle((0, H / 2 - H * 0.17, W, H / 2 + H * 0.17), fill=(255, 255, 255))
        d.rectangle((W / 2 - H * 0.1, 0, W / 2 + H * 0.1, H), fill=red)
        d.rectangle((0, H / 2 - H * 0.1, W, H / 2 + H * 0.1), fill=red)
    elif code in ("DE", "WG"):
        for i, c in enumerate([(20, 20, 20), (221, 0, 0), (255, 206, 0)]):
            d.rectangle((0, H * i / 3, W, H * (i + 1) / 3), fill=c)
    elif code == "FR":
        for i, c in enumerate([(0, 35, 149), (255, 255, 255), (237, 41, 57)]):
            d.rectangle((W * i / 3, 0, W * (i + 1) / 3, H), fill=c)
    elif code == "JP":
        r = H * 0.3
        d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=(188, 0, 45))
    elif code == "US":
        for i in range(13):
            d.rectangle((0, H * i / 13, W, H * (i + 1) / 13), fill=(178, 34, 52) if i % 2 == 0 else (255, 255, 255))
        d.rectangle((0, 0, W * 0.42, H * 7 / 13), fill=(60, 59, 110))
        for r_ in range(5):
            for c_ in range(6):
                cx, cy = W * 0.42 * (c_ + 0.5) / 6, H * 7 / 13 * (r_ + 0.5) / 5
                rr = H * 0.018
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 255, 255))
    elif code == "EU":
        d.rectangle((0, 0, W, H), fill=(0, 51, 153))
        for k in range(12):
            a = k * math.pi / 6
            cx, cy = W / 2 + math.cos(a) * H * 0.33, H / 2 + math.sin(a) * H * 0.33
            pts = []
            for j in range(10):
                rr = H * 0.05 if j % 2 == 0 else H * 0.02
                b = -math.pi / 2 + j * math.pi / 5
                pts.append((cx + math.cos(b) * rr, cy + math.sin(b) * rr))
            d.polygon(pts, fill=(255, 204, 0))
    elif code == "CH":
        d.rectangle((0, 0, W, H), fill=(218, 41, 28))
        d.rectangle((W / 2 - H * 0.1, H * 0.2, W / 2 + H * 0.1, H * 0.8), fill=(255, 255, 255))
        d.rectangle((W / 2 - H * 0.3, H * 0.4, W / 2 + H * 0.3, H * 0.6), fill=(255, 255, 255))
    else:
        raise ValueError(f"未支援的國旗：{code}（可用：UK DE US JP FR EU CH）")
    return im.resize((w, h), Image.LANCZOS)


def flag_badge(code: str, d: int, ring: int = 0) -> Image.Image:
    """圓形國旗徽章（白邊）。"""
    ring = ring or max(2, d // 14)
    fl = draw_flag(code, int(d * 1.5), d).crop((int(d * 0.25), 0, int(d * 1.25), d)).convert("RGBA")
    S = 4
    D = d + ring * 2
    m = Image.new("L", (d * S, d * S), 0)
    ImageDraw.Draw(m).ellipse((0, 0, d * S - 1, d * S - 1), fill=255)
    fl.putalpha(m.resize((d, d), Image.LANCZOS))
    rm = Image.new("L", (D * S, D * S), 0)
    ImageDraw.Draw(rm).ellipse((0, 0, D * S - 1, D * S - 1), fill=255)
    out = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    out.paste((255, 255, 255, 255), (0, 0), rm.resize((D, D), Image.LANCZOS))
    out.alpha_composite(fl, (ring, ring))
    return out


class Flags(Element):
    """items：[{"code": "UK", "label": "英鎊 GBP"}, ...]；圓形徽章依序彈出。"""
    default_in = "none"
    in_dur = 0.0

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        items = sp["items"]
        iv = float(sp.get("interval", 0.35))
        self.at = [float(x) for x in sp.get("at", [i * iv for i in range(len(items))])]
        n = len(items)
        ls = self.px(sp.get("label_size", 0.036))
        d = int(min(self.h - ls * 2.2, self.w / n * 0.8))
        self.badges = []
        for it in items:
            fl = draw_flag(it["code"], int(d * 1.5), d).crop((int(d * 0.25), 0, int(d * 1.25), d))
            S = 4
            m = Image.new("L", (d * S, d * S), 0)
            ImageDraw.Draw(m).ellipse((0, 0, d * S - 1, d * S - 1), fill=255)
            m = m.resize((d, d), Image.LANCZOS)
            ring = Image.new("RGBA", (d + 12, d + 12), (0, 0, 0, 0))
            rm = Image.new("L", ((d + 12) * S, (d + 12) * S), 0)
            ImageDraw.Draw(rm).ellipse((0, 0, (d + 12) * S - 1, (d + 12) * S - 1), fill=255)
            ring.paste((255, 255, 255, 255), (0, 0), rm.resize((d + 12, d + 12), Image.LANCZOS))
            fr = fl.convert("RGBA")
            fr.putalpha(m)
            ring.alpha_composite(fr, (6, 6))
            ring = drop_shadow(ring, (0, 6), 10, 0.35)
            lab = text_sprite(it.get("label", ""), ls, self.st["text"], self.px(0.004) if self.st.get("stroke") or
                              self.st["card"] is None else 0, (20, 20, 30)) if it.get("label") else None
            self.badges.append((ring, lab))
        self.n = n

    def anim_done_at(self):
        return self.at[-1] + 0.5

    def content(self, t):
        img = Image.new("RGBA", (self.w + 80, self.h + 80), (0, 0, 0, 0))
        for i, (at, (ring, lab)) in enumerate(zip(self.at, self.badges)):
            if t < at:
                continue
            s = ease_out_back((t - at) / 0.4)
            cx = 40 + self.w * (i + 0.5) / self.n
            r = ring
            if s < 0.999 or s > 1.001:
                r = ring.resize((max(1, int(ring.width * s)), max(1, int(ring.height * s))), Image.BILINEAR)
            cy = 40 + (self.h - (lab.height if lab else 0)) / 2
            paste(img, r, cx - r.width / 2, cy - r.height / 2)
            if lab:
                paste(img, with_alpha(lab, clamp((t - at) / 0.4)), cx - lab.width / 2, cy + ring.height / 2 - 18)
        return img, t > self.anim_done_at()

    def render(self, frame, t):
        lt = t - self.start
        if lt < 0 or (self.end is not None and t >= self.end + self.out_dur):
            return
        a = 1.0
        if self.end is not None and t >= self.end:
            a = 1 - ease_in_out((t - self.end) / self.out_dur)
        if self._cache is None:
            img, static = self.content(lt)
            if static:
                self._cache = img
        else:
            img = self._cache
        paste(frame, with_alpha(img, a), self.x - 40, self.y - 40)


# ---------------------------------------------------------------- 引言卡


class Quote(Element):
    default_in = "up"

    def content(self, t):
        if self._cache is None and getattr(self, "_img", None) is None:
            sp = self.spec
            img = self.card()
            size = self.px(sp.get("size", 0.05))
            pad = self.px(0.05)
            lines = wrap(sp["text"], size, self.w - pad * 2)
            tb = text_block(lines, size, self.st["text"], "left", 1.4)
            q = text_sprite("“", int(size * 3.2), self.st["accent"])
            paste(img, q, pad * 0.5, -size * 0.6)
            au = text_sprite("— " + sp["author"], self.px(0.034), self.st["sub"]) if sp.get("author") else None
            total = tb.height + (au.height + self.px(0.03) if au else 0)
            y = max(pad, (self.h - total) / 2)
            paste(img, tb, pad, y)
            if au:
                paste(img, au, self.w - pad - au.width, y + tb.height + self.px(0.03))
            self._img = img
        return self._img, True


# ---------------------------------------------------------------- 文字／標籤


class Text(Element):
    default_in = "fade"

    def content(self, t):
        if getattr(self, "_img", None) is None:
            sp = self.spec
            size = self.px(sp.get("size", 0.05))
            color = _rgb(sp.get("color"), self.st["text"])
            stroke = self.px(sp.get("stroke", 0.005 if self.st.get("stroke") else 0))
            lines = wrap(sp["text"], size, self.w)
            tb = text_block(lines, size, color, sp.get("align", "left"), 1.3, stroke, (10, 10, 20))
            img = self.card() if self.st["card"] is not None else Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            al = sp.get("align", "left")
            x = 0 if al == "left" else (self.w - tb.width) / 2 if al == "center" else self.w - tb.width
            y = {"top": 0, "middle": (self.h - tb.height) / 2, "bottom": self.h - tb.height}[sp.get("valign", "top")]
            paste(img, tb, x, y)
            self._img = img
        return self._img, True


class Tag(Element):
    """小標籤（例如「示意圖」「資料來源：…」）：box 只用左上角，大小自動。"""
    default_in = "fade"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        size = self.px(sp.get("size", 0.026))
        bg = _rgb(sp.get("bg"), (20, 20, 28))
        fg = _rgb(sp.get("color"), (255, 255, 255))
        s = text_sprite(sp["text"], size, fg)
        pw, ph = s.width + size, int(s.height + size * 0.4)
        pill = rounded_rect((pw, ph), ph // 2, bg + (int(255 * float(sp.get("opacity", 0.72))),))
        paste(pill, s, (pw - s.width) / 2, (ph - s.height) / 2)
        self.pill = pill
        al = sp.get("anchor", "topleft")
        if "right" in al:
            self.x = self.x + self.w - pw
        if "bottom" in al:
            self.y = self.y + self.h - ph
        self.w, self.h = pw, ph

    def content(self, t):
        return self.pill, True


class Ticker(Element):
    """跑馬燈：items 一串字（例 "GBP/DEM 2.78 ▼"），由右往左捲。預設放在交易大廳背景的跑馬燈底座。"""
    default_in = "none"
    in_dur = 0.0

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        size = int(self.h * 0.62)
        parts = []
        for it in sp["items"]:
            col = (255, 210, 80)
            if "▼" in it:
                col = (255, 100, 100)
            elif "▲" in it:
                col = (90, 230, 140)
            parts.append(text_sprite(it, size, col))
        gap = size * 2
        tw = sum(p.width for p in parts) + gap * len(parts)
        strip = Image.new("RGBA", (tw, self.h), (0, 0, 0, 0))
        x = 0
        for p in parts:
            paste(strip, p, x, (self.h - p.height) / 2)
            x += p.width + gap
        self.strip = strip
        self.speed = self.px(sp.get("speed", 0.12))
        self.layer = sp.get("layer", "world")   # 跑馬燈是背景的一部分：熊站在它前面

    def render(self, frame, t):
        lt = t - self.start
        if lt < 0 or (self.end is not None and t >= self.end):
            return
        off = (lt * self.speed) % self.strip.width
        x = self.x - off
        while x < self.x + self.w:
            paste(frame, self.strip, x, self.y)
            x += self.strip.width


class ImageEl(Element):
    default_in = "fade"

    def content(self, t):
        if getattr(self, "_img", None) is None:
            p = Path(self.spec["path"])
            if not p.is_absolute():
                p = ROOT / p
            im = Image.open(p).convert("RGBA")
            s = min(self.w / im.width, self.h / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            out = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
            paste(out, im, (self.w - im.width) / 2, (self.h - im.height) / 2)
            self._img = out
        return self._img, True


# ---------------------------------------------------------------- 循環圖（反身性）


class Cycle(Element):
    """3–5 個節點繞成一圈，依序出現、節點之間有弧形箭頭，然後一個亮點沿著圈轉。
    spec：nodes、direction（cw／ccw）、color、spin_seconds（亮點轉一圈秒數）、interval（節點出現間隔）、
    highlight_last（最後一個節點加框強調）、down（true＝紅色「向下螺旋」版：整圈慢慢下沉、箭頭帶向下的感覺）、
    center_text（圈中央的字，例如「反身性」）。"""
    default_in = "fade"

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        sp = self.spec
        self.nodes = list(sp["nodes"])[:6]
        n = len(self.nodes)
        iv = float(sp.get("interval", 0.7))
        self.at = [float(x) for x in sp.get("at", [0.2 + i * iv for i in range(n)])]
        self.down = bool(sp.get("down", False))
        default_col = (230, 72, 64) if self.down else self.st["accent"]
        self.color = _rgb(sp.get("color"), default_col)
        self.cw = sp.get("direction", "cw") != "ccw"
        self.spin = float(sp.get("spin_seconds", 3.0))
        self.base = self.card()
        port = self.H > self.W
        self.ns = self.px(sp.get("size", 0.042 if port else 0.048))
        # 先排字（節點寬度決定圓的大小），再讓整圈剛好塞進 box
        while True:
            self.labels = [text_block(wrap(t, self.ns, int(self.w * 0.3)), self.ns, (255, 255, 255), "center", 1.15)
                           for t in self.nodes]
            self.hw = max(max(l.width for l in self.labels), self.ns * 2.2) / 2 + self.ns * 0.6
            self.hh = max(l.height for l in self.labels) / 2 + self.ns * 0.45
            m = self.px(0.012)
            rx, ry = self.w / 2 - self.hw - m, self.h / 2 - self.hh - m
            if (rx > self.hw * 1.1 and ry > self.hh * 1.6) or self.ns <= self.px(0.022):
                break
            self.ns = int(self.ns * 0.9)
        rx, ry = max(rx, self.hw), max(ry, self.hh)
        self.cx, self.cy, self.rx, self.R = self.w / 2, self.h / 2, rx, ry
        self.pos = []
        for i in range(n):
            ang = -math.pi / 2 + (2 * math.pi * i / n) * (1 if self.cw else -1)
            self.pos.append((self.cx + math.cos(ang) * rx, self.cy + math.sin(ang) * ry, ang))
        # 中央文字：塞得進圈內才放，放不下就縮
        self.center = None
        if sp.get("center_text"):
            cs = int(self.ns * 1.05)
            room = 2 * (rx - self.hw) - self.px(0.01)
            while cs > self.ns * 0.55 and text_width(sp["center_text"], cs) > room:
                cs = int(cs * 0.92)
            if text_width(sp["center_text"], cs) <= max(room, 1):
                self.center = text_sprite(sp["center_text"], cs, self.st["text"])
        self.done = self.at[-1] + 0.8

    def anim_done_at(self):
        return 1e9   # 一直在轉，不快取

    def _arc(self, d, i, p, S):
        """第 i 個節點到下一個節點的弧形箭頭，p＝畫出比例。"""
        n = len(self.pos)
        a0 = self.pos[i][2]
        a1 = self.pos[(i + 1) % n][2]
        sgn = 1 if self.cw else -1
        span = 2 * math.pi / n
        gap = 0.32 * span if n <= 4 else 0.38 * span
        start, end = a0 + sgn * gap, a0 + sgn * (span - gap)
        end = start + (end - start) * p
        rx = self.rx
        pts = []
        for j in range(25):
            t = start + (end - start) * j / 24
            pts.append(((self.cx + math.cos(t) * rx) * S, (self.cy + math.sin(t) * self.R) * S))
        col = tuple(self.color) + (255,)
        lw = max(3, self.px(0.006)) * S
        d.line(pts, fill=col, width=int(lw), joint="curve")
        if p > 0.95 and len(pts) > 2:   # 箭頭
            (x1, y1), (x2, y2) = pts[-3], pts[-1]
            ang = math.atan2(y2 - y1, x2 - x1)
            L = lw * 3.2
            d.polygon([(x2 + math.cos(ang) * L * 0.5, y2 + math.sin(ang) * L * 0.5),
                       (x2 + math.cos(ang + 2.5) * L, y2 + math.sin(ang + 2.5) * L),
                       (x2 + math.cos(ang - 2.5) * L, y2 + math.sin(ang - 2.5) * L)], fill=col)

    def content(self, t):
        img = self.base.copy()
        S = 2
        ov = Image.new("RGBA", (self.w * S, self.h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        n = len(self.nodes)
        for i in range(n):   # 箭頭：節點 i 出現後開始畫到 i+1
            p = clamp((t - self.at[i] - 0.25) / max(0.3, (self.at[(i + 1) % n] if i + 1 < n else self.done) - self.at[i]))
            if p > 0:
                self._arc(d, i, ease_out(p), S)
        ov = ov.reduce(S)
        img.alpha_composite(ov)
        d2 = ImageDraw.Draw(img)
        # 旋轉的亮點（全部出現後才開始轉）
        hi = -1
        if t > self.done:
            ph = ((t - self.done) / self.spin) % 1.0
            hi = int(ph * n) % n
        sink = 0.0
        if self.down and t > self.done:
            sink = min(self.px(0.03), (t - self.done) * self.px(0.004))
        for i, ((x, y, _), lab) in enumerate(zip(self.pos, self.labels)):
            if t < self.at[i]:
                continue
            q = ease_out_back((t - self.at[i]) / 0.45)
            rw = max(lab.width, self.ns * 2.2) / 2 + self.ns * 0.6
            rh = self.hh
            rw, rh = rw * clamp(q, 0, 1.2), rh * clamp(q, 0, 1.2)
            yy = y + sink * (i / max(1, n - 1))
            active = (i == hi) or (self.spec.get("highlight_last", False) and i == n - 1 and t > self.done
                                   and hi < 0)
            fill = tuple(self.color) if active else tuple(int(c * 0.55) for c in self.color)
            if active:
                g = self.ns * 0.35
                d2.rounded_rectangle((x - rw - g, yy - rh - g, x + rw + g, yy + rh + g), radius=int(rh + g),
                                     fill=tuple(self.color) + (70,))
            d2.rounded_rectangle((x - rw, yy - rh, x + rw, yy + rh), radius=int(rh), fill=fill,
                                 outline=(255, 255, 255), width=max(2, self.px(0.003)))
            if q > 0.6:
                paste(img, with_alpha(lab, clamp((q - 0.6) / 0.4)), x - lab.width / 2, yy - lab.height / 2)
        if self.center is not None and t > self.done - 0.3:
            ct = self.center
            paste(img, with_alpha(ct, clamp((t - self.done + 0.3) / 0.5)), self.cx - ct.width / 2,
                  self.cy - ct.height / 2 + (sink if self.down else 0))
        if self.down and t > self.done:   # 向下螺旋：中央一個往下的箭頭
            ax, ay = self.cx, self.cy + (self.center.height * 0.7 if self.center is not None else 0)
            L = self.ns * 1.4
            a = clamp((t - self.done) / 0.6)
            col = tuple(self.color) + (int(220 * a),)
            d2.line((ax, ay - L * 0.2, ax, ay + L * 0.6), fill=col, width=max(3, self.px(0.006)))
            d2.polygon([(ax - L * 0.25, ay + L * 0.45), (ax + L * 0.25, ay + L * 0.45), (ax, ay + L * 0.8)], fill=col)
        return img, False


TYPES = {"title": Title, "bullets": Bullets, "linechart": LineChart, "counter": Counter, "timeline": Timeline,
         "flags": Flags, "quote": Quote, "text": Text, "tag": Tag, "ticker": Ticker, "image": ImageEl, "cycle": Cycle}


def make(spec: dict, W: int, H: int, board: tuple, default_style: str) -> Element:
    t = spec.get("type")
    if t not in TYPES:
        raise ValueError(f"未知的元件：{t}（可用：{', '.join(TYPES)}）")
    return TYPES[t](spec, W, H, board, default_style)
