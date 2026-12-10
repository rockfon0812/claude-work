"""字幕：用 edge-tts 的逐詞時間把旁白原文切成短句，燒在畫面下方 15% 內。"""
from __future__ import annotations

import re

from PIL import Image

from .gfx import paste, rounded_rect, text_sprite, text_width

PROTECT = re.compile(r"\d[\d.,]*(?:\s*[年月日點時分秒%％億萬兆元倍次](?:\s*\d[\d.,]*)?)*\s*[年月日點時分秒%％億萬兆元倍次]?"
                     r"|[A-Za-z][A-Za-z0-9'&.\-]*")
PUNCT = "，。！？；：、,.!?;:…"
KEEP_END = "？！?!"


def char_times(text: str, words: list, total: float) -> list[tuple[float, float]]:
    """原文每個字的 (起, 訖) 秒。words 來自 TTS 的 WordBoundary；對不上的字（標點）跟著前一個字。"""
    n = len(text)
    times: list = [None] * n
    p = 0
    for a, b, w in words:
        w = str(w).strip()
        if not w:
            continue
        idx = text.find(w, p)
        if idx < 0 or idx - p > 12:
            continue
        L = len(w)
        for k in range(L):
            times[idx + k] = (a + (b - a) * k / L, a + (b - a) * (k + 1) / L)
        p = idx + L
    if all(t is None for t in times):   # 沒有逐詞時間：依字數平均分配
        body = [i for i, c in enumerate(text) if c not in PUNCT and not c.isspace()]
        step = total / max(1, len(body))
        for j, i in enumerate(body):
            times[i] = (j * step, (j + 1) * step)
    last = (0.0, 0.0)
    for i in range(n):
        if times[i] is None:
            times[i] = (last[1], last[1])
        last = times[i]
    return times


def cues(text: str, words: list, total: float, max_chars: int) -> list[tuple[float, float, str]]:
    """切成字幕句：先依標點，太長的再平均切；回傳 [(起, 訖, 字)]（相對旁白開頭）。"""
    times = char_times(text, words, total)
    spans, s = [], 0
    for i, c in enumerate(text):
        if c in PUNCT:
            if i > s:
                spans.append((s, i + (1 if c in KEEP_END else 0)))
            s = i + 1
    if s < len(text):
        spans.append((s, len(text)))
    out = []
    for a, b in spans:
        seg = text[a:b].strip()
        if not seg:
            continue
        L = b - a
        if L <= max_chars:
            parts = [(a, b)]
        else:
            # 不能切的位置：日期／數字＋單位（「1992 年 9 月 16 日」「10 億」「15%」）與英數字串的中間
            bad = set()
            for m in PROTECT.finditer(text, a, b):
                bad.update(range(m.start() + 1, m.end()))
            k = -(-L // max_chars)
            step = L / k
            cuts = [a]
            for j in range(1, k):
                ideal = a + round(step * j)
                c = min((x for x in range(cuts[-1] + 1, b) if x not in bad and not text[x].isspace()
                         or (x not in bad and text[x - 1].isspace())),
                        key=lambda x: abs(x - ideal) + (20 if (x - cuts[-1] < 4 or b - x < 4) else 0)
                        + (0 if text[x - 1] in "的了在和與及" or text[x].isspace() or text[x - 1].isspace() else 0.5),
                        default=None)
                if c is not None and c not in cuts:
                    cuts.append(c)
            cuts.append(b)
            parts = list(zip(cuts, cuts[1:]))
        for pa, pb in parts:
            t = text[pa:pb].strip()
            if t:
                out.append([times[pa][0], times[pb - 1][1], t])
    # 句與句之間不留空：前一句延到下一句開始（間隔 0.6 秒以內）
    for i in range(len(out) - 1):
        if out[i + 1][0] - out[i][1] < 0.6:
            out[i][1] = out[i + 1][0]
        else:
            out[i][1] += 0.25
    if out:
        out[-1][1] += 0.35
    return [tuple(c) for c in out]


class SubtitleTrack:
    def __init__(self, cue_list: list[tuple[float, float, str]], W: int, H: int):
        self.cues = cue_list
        self.W, self.H = W, H
        port = H > W
        self.size = int(min(W, H) * (0.058 if port else 0.05))
        self.center_y = H * (0.905 if port else 0.925)   # 畫面最下方 15% 之內
        self._cache: dict = {}

    def sprite(self, text: str) -> Image.Image:
        im = self._cache.get(text)
        if im is None:
            size = self.size
            while text_width(text, size) > self.W * 0.88 and size > 20:
                size -= 2
            s = text_sprite(text, size, (255, 255, 255), max(2, size // 14), (12, 12, 20))
            pw, ph = s.width + size, int(s.height + size * 0.36)
            im = rounded_rect((pw, ph), int(ph * 0.3), (10, 12, 22, 150))
            paste(im, s, (pw - s.width) / 2, (ph - s.height) / 2)
            self._cache[text] = im
        return im

    def render(self, frame: Image.Image, t: float) -> None:
        for a, b, txt in self.cues:
            if a <= t < b:
                im = self.sprite(txt)
                paste(frame, im, (self.W - im.width) / 2, self.center_y - im.height / 2)
                return
