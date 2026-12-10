"""算圖引擎：場景 JSON → mp4（30 fps，1920×1080 或 1080×1920）。

流程：
1. 主行程 prepare()：每個場景合成旁白（快取）、量音量包絡 → 嘴型、切字幕、算場景長度與起點、混音成 wav。
2. 把影格平均切給多個工作行程（render_chunk），每個行程自己建背景／角色／元件快取，逐格畫好用 stdin 餵給 ffmpeg。
3. 各段 mp4 串接（不重新編碼）後再和 wav 合併。
"""
from __future__ import annotations

import copy
import json
import math
import multiprocessing as mp
import os
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

from common import DATA, FFMPEG, ROOT
from . import audio as A
from . import backgrounds as BG
from . import bear as B
from . import elements as E
from .gfx import ease_in_out, ease_out, ease_out_back, lerp, paste, with_alpha
from .subtitles import SubtitleTrack, cues

FPS = 30
WORK = DATA / "anim" / "work"
FEET_UNITS = 1294   # 腳底在單位畫布上的 y


def canvas_size(aspect: str) -> tuple[int, int]:
    if aspect not in ("16:9", "9:16"):
        raise ValueError("aspect 只能是 16:9 或 9:16")
    return (1920, 1080) if aspect == "16:9" else (1080, 1920)


# ---------------------------------------------------------------- 直式覆寫


def resolve(obj, vertical: bool):
    """物件裡的 "vertical": {...} 在 9:16 時覆寫同層欄位；"only": "16:9"/"9:16" 只在該比例出現。"""
    if isinstance(obj, list):
        out = []
        for x in obj:
            if isinstance(x, dict) and x.get("only") and x["only"] != ("9:16" if vertical else "16:9"):
                continue
            out.append(resolve(x, vertical))
        return out
    if isinstance(obj, dict):
        base = {k: v for k, v in obj.items() if k != "vertical"}
        if vertical and isinstance(obj.get("vertical"), dict):
            base.update(obj["vertical"])
        return {k: resolve(v, vertical) for k, v in base.items()}
    return obj


# ---------------------------------------------------------------- 準備（主行程）


def _bgm_path(spec) -> Path | None:
    if spec is None or spec is False:
        return None
    if isinstance(spec, str):
        spec = {"mood": spec}
    if spec.get("file"):
        p = Path(spec["file"])
        return p if p.is_absolute() else ROOT / p
    mood = spec.get("mood", "calm")
    files = sorted((ROOT / "assets" / "bgm" / mood).glob("*.mp3"))
    files = [f for f in files if "noise" not in f.name]
    if not files:
        return None
    pref = [f for f in files if f.stem == spec.get("name", "Deliberate Thought")]
    return (pref or files)[0]


def _sfx_path(name: str) -> Path:
    p = Path(name)
    if p.suffix:
        return p if p.is_absolute() else ROOT / p
    return ROOT / "assets" / "sfx" / f"{name}.wav"


def prepare(project: dict, aspect: str, out_wav: Path, log=print, normalize: bool = True) -> dict:
    vertical = aspect == "9:16"
    proj = resolve(project, vertical)
    W, H = canvas_size(aspect)
    fps = int(proj.get("fps", FPS))
    voice, rate = proj.get("voice", A.VOICE), proj.get("rate", "+0%")
    max_chars = int(proj.get("sub_max_chars", 12 if vertical else 18))
    scenes = []
    t_cursor = 0.0
    voices, sfx = [], []
    bgm_segs = [(0.0, _bgm_path(proj.get("bgm", "calm")), 1.0)]   # 場景可寫 "bgm" 換曲（到下一個寫 bgm 的場景為止）
    for i, sc in enumerate(proj["scenes"]):
        sc = copy.deepcopy(sc)
        delay = float(sc.get("say_delay", 0.35))
        x, words, text = None, [], sc.get("say") or sc.get("text") or ""
        if sc.get("say"):
            mp3, words = A.synth(sc["say"], sc.get("voice", voice), sc.get("rate", rate))
            x = A.decode(mp3)
            log(f"  場景 {i + 1}：旁白 {len(x) / A.SR:.2f} 秒")
        elif sc.get("audio"):
            x = A.decode(sc["audio"])
        speech = A.trim_tail(x) if x is not None else 0.0
        need = delay + speech + float(sc.get("tail", 0.6))
        dur = float(sc.get("duration", need))
        if dur < need - 0.05 and x is not None:
            log(f"  場景 {i + 1}：duration {dur} 秒放不下旁白，延長為 {need:.2f} 秒")
            dur = need
        trans = sc.get("transition", "cut" if i == 0 else "fade")
        td = float(sc.get("transition_seconds", 0.6)) if trans != "cut" and i > 0 else 0.0
        start = t_cursor - td
        sc.update({"_start": start, "_dur": dur, "_trans": trans, "_td": td, "_idx": i})
        nfr = int(math.ceil(dur * fps)) + 2
        if x is not None:
            env = A.envelope(x, fps)
            lv = B.mouth_levels_from_env(env)
            off = int(round(delay * fps))
            levels = [0] * nfr
            for k, v in enumerate(lv):
                if 0 <= k + off < nfr:
                    levels[k + off] = v
            sc["_mouth"] = levels
            ev = [0.0] * nfr
            for k, v in enumerate(env):
                if 0 <= k + off < nfr:
                    ev[k + off] = round(float(v), 3)
            sc["_env"] = ev
            voices.append((start + delay, x))
            sc["_cues"] = [(a + delay, b + delay, s) for a, b, s in cues(text, words, speech, max_chars)] \
                if text and sc.get("subtitles", True) else []
        else:
            sc["_mouth"] = []
            sc["_env"] = []
            sc["_cues"] = []
        sc["_char"] = sc.get("character", proj.get("character", "plush"))
        if sc["_char"] not in ("plush", "plush_v1", "cartoon"):
            raise ValueError(f"character 只能是 plush／plush_v1／cartoon：{sc['_char']}")
        sc["_glasses"] = bool(sc.get("glasses", proj.get("glasses", False)))
        for el in sc.get("elements", []):
            if el.get("sfx"):
                sfx.append((start + float(el.get("start", 0)) + float(el.get("sfx_offset", 0)), _sfx_path(el["sfx"]),
                            float(el.get("sfx_volume", 0.5))))
        for s in sc.get("sfx", []):
            sfx.append((start + float(s["t"]), _sfx_path(s["file"]), float(s.get("volume", 0.5))))
        if trans in ("fade", "slide_left", "slide_up", "dip") and i > 0 and proj.get("transition_sfx", True):
            sfx.append((start, _sfx_path("whoosh"), 0.25))
        if "bgm" in sc:
            spec = sc["bgm"]
            vol = float(spec.get("volume", 1.0)) if isinstance(spec, dict) else 1.0
            # 換曲點放在轉場中間（畫面一換音樂就換）
            bgm_segs.append((max(0.0, start + td / 2), _bgm_path(spec), vol))
        scenes.append(sc)
        t_cursor = start + dur
    total = t_cursor
    loud = proj.get("loudness", -14)
    A.mix(total, voices, bgm_segs, float(proj.get("bgm_volume", 0.14)), sfx, out_wav,
          loudness=(float(loud) if (normalize and loud is not None) else None))
    used = list(dict.fromkeys(p.stem for _, p, _ in bgm_segs if p))
    return {"W": W, "H": H, "fps": fps, "aspect": aspect, "total": total, "frames": int(round(total * fps)),
            "scenes": scenes, "bgm": "、".join(used) or None, "title": proj.get("title", ""),
            "character": proj.get("character", "plush"), "glasses": bool(proj.get("glasses", False))}


# ---------------------------------------------------------------- 場景算圖（工作行程）


_RIG = None
_PRIG = None
_P2RIG = None


def plush_rig(version: str = "plush"):
    """plush＝v2 條紋 T 恤多姿勢照片人偶（預設）；plush_v1＝舊的窗邊單張照片。"""
    global _PRIG, _P2RIG
    if version == "plush_v1":
        if _PRIG is None:
            from . import plush as PL
            _PRIG = PL.PlushRig(PL.build())
        return _PRIG
    if _P2RIG is None:
        from . import plush2 as P2
        _P2RIG = P2.Plush2Rig(P2.build())
    return _P2RIG


def rig() -> B.BearRig:
    global _RIG
    if _RIG is None:
        _RIG = B.BearRig(B.build_sprites())
    return _RIG


class SceneRenderer:
    def __init__(self, sc: dict, W: int, H: int, fps: int):
        self.sc, self.W, self.H, self.fps = sc, W, H, fps
        self.dur = sc["_dur"]
        bgspec = sc.get("background", "study")
        self.char = sc.get("_char", "cartoon")
        real = sc.get("realistic_bg", self.char.startswith("plush"))
        self.bg_name, self.bg = BG.make(bgspec, W, H, realistic=real)
        board = BG.board_box(self.bg_name, W, H)
        default_style = "chalk" if self.bg_name in ("study", "board") else "dark"
        self.world, self.overlay = [], []
        for el in sc.get("elements", []):
            e = E.make(el, W, H, board, default_style)
            (self.world if e.layer == "world" else self.overlay).append(e)
        self.bear = sc.get("bear")
        if self.bear:
            # 角色專屬覆寫："plush": {...}／"cartoon": {...}
            over = self.bear.get(self.char) or (self.bear.get("plush") if self.char == "plush_v1" else None) or {}
            self.bear = {k: v for k, v in self.bear.items() if k not in ("plush", "plush_v1", "cartoon")} | over
            if self.char == "plush_v1":
                from . import plush as PL
                self.perf = PL.PlushPerformance(self.bear, self.dur, sc.get("_env"), fps, seed=7 + sc["_idx"])
                self._plush_static()
            elif self.char == "plush":
                from . import plush2 as P2
                self.perf = P2.Plush2Performance(self.bear, self.dur, sc.get("_env"), fps, seed=7 + sc["_idx"])
                self._plush_static()
            else:
                self.perf = B.Performance(self.bear, self.dur, sc.get("_mouth"), fps, seed=7 + sc["_idx"])
        self.subs = SubtitleTrack(sc.get("_cues", []), W, H)
        self.cam = sc.get("camera") or {}

    # ---------------- 真實絨毛熊（照片人偶）
    def _plush_static(self) -> None:
        """書桌、桌面接觸陰影、牆上柔和投影：場景內固定，只算一次。"""
        from PIL import ImageDraw, ImageFilter
        from . import plush as PL
        b = self.bear
        self.p_h = int(self.H * float(b.get("height", 0.8)))
        if self.char == "plush":   # v2 的高度＝桌面以上看得到的部分；換算成和 v1 同樣大小
            self.p_h = int(self.p_h * 1035 / 1257)
        self.p_flip = b.get("facing", "right") == "left"
        prig = plush_rig(self.char)
        st0 = self.perf.state(0.0)
        st0.update({"arm_r": 0.0, "arm_l": 0.0, "tilt": 0.0, "pointer": False, "head_dy": 0, "body_dy": 0,
                    "sway": 0, "paw": 0.0, "mix": [("front", 1.0)]})
        img, ax, ay = prig.compose(self.p_h, st0, False, flip=self.p_flip)
        self.p_anchor = (float(b.get("x", 0.25)) * self.W, float(b.get("y", 0.86)) * self.H)
        # 牆上的柔和投影（光從左上）
        a = img.getchannel("A").filter(ImageFilter.GaussianBlur(max(6, self.p_h // 45)))
        a = a.point(lambda v: int(v * 0.26))
        sh = Image.new("RGBA", img.size, (20, 12, 6, 0))
        sh.putalpha(a)
        self.p_shadow = (sh, self.p_anchor[0] - ax + self.p_h * 0.035, self.p_anchor[1] - ay + self.p_h * 0.012)
        self.p_desk = None
        if b.get("desk", True):
            bw = img.getbbox()
            body_w = (bw[2] - bw[0]) if bw else img.width
            dw = int(body_w * float(b.get("desk_width", 1.25)))
            top = max(6, int(self.p_h * 0.045))
            dh = int(self.H - self.p_anchor[1]) + top + 4
            desk = PL.draw_desk(dw, max(dh, top + 10), top)
            # 接觸陰影：桌面後緣、熊身體那一段變暗
            cs = Image.new("L", desk.size, 0)
            cx = dw / 2 + float(b.get("desk_shift", 0.0)) * dw
            ImageDraw.Draw(cs).ellipse((cx - body_w * 0.40, -top * 0.6, cx + body_w * 0.40, top * 1.5), fill=150)
            cs = cs.filter(ImageFilter.GaussianBlur(top * 0.6))
            shade = Image.new("RGBA", desk.size, (14, 8, 4, 0))
            shade.putalpha(cs)
            desk.alpha_composite(shade)
            self.p_desk = (desk, self.p_anchor[0] - cx, self.p_anchor[1] - top * 0.35)

    def _plush(self, frame: Image.Image, t: float) -> None:
        b = self.bear
        st = self.perf.state(t)
        img, ax, ay = plush_rig(self.char).compose(self.p_h, st, bool(self.sc.get("_glasses")), flip=self.p_flip)
        x, y = self.p_anchor[0] - ax, self.p_anchor[1] - ay
        a = 1.0
        enter, ed = b.get("enter", "none"), float(b.get("enter_seconds", 0.6))
        exit_, xd = b.get("exit", "none"), float(b.get("exit_seconds", 0.5))
        dx = dy = 0.0
        p = kind = None
        if enter != "none" and t < ed:
            p, kind = ease_out(t / ed), enter
        elif exit_ != "none" and t > self.dur - xd:
            p, kind = 1 - ease_in_out((t - (self.dur - xd)) / xd), exit_
        if p is not None:
            if kind == "slide_left":
                dx = (1 - p) * -(x + img.width)
            elif kind == "slide_right":
                dx = (1 - p) * (self.W - x)
            elif kind == "slide_up":     # 從桌子後面冒出來
                dy = (1 - p) * self.p_h * 0.9
            else:                        # fade／pop：真實人偶一律淡入
                a = p
        sh, sx, sy = self.p_shadow
        if a > 0.01:
            paste(frame, with_alpha(sh, a) if a < 1 else sh, sx + dx, sy + dy)
            paste(frame, with_alpha(img, a) if a < 1 else img, x + dx, y + dy)
        if self.p_desk:
            desk, ddx, ddy = self.p_desk
            paste(frame, desk, ddx, ddy)

    def _bear(self, frame: Image.Image, t: float) -> None:
        if self.char.startswith("plush"):
            return self._plush(frame, t)
        b = self.bear
        h = int(self.H * float(b.get("height", 0.8)))
        s = h / B.UH
        st = self.perf.state(t)
        flip = b.get("facing", "right") == "left"
        img = rig().compose(h, st["pose"], st["frame"], st["eyes"], st["mouth"], st["brows"],
                            body_dy=st["body_dy"] * h, head_dy=st["head_dy"] * h, tilt=st["tilt"], flip=flip)
        pad = img.height - round(B.UH * s)
        x = float(b.get("x", 0.25)) * self.W - B.CX * s
        y = float(b.get("y", 0.97)) * self.H - pad - FEET_UNITS * s
        a = 1.0
        enter, ed = b.get("enter", "none"), float(b.get("enter_seconds", 0.6))
        exit_, xd = b.get("exit", "none"), float(b.get("exit_seconds", 0.5))
        p = None
        if enter != "none" and t < ed:
            p = ease_out(t / ed)
            kind = enter
        elif exit_ != "none" and t > self.dur - xd:
            p = 1 - ease_in_out((t - (self.dur - xd)) / xd)
            kind = exit_
        if p is not None:
            if kind == "slide_left":
                x = lerp(-img.width, x, p)
            elif kind == "slide_right":
                x = lerp(self.W, x, p)
            elif kind == "slide_up":
                y = lerp(self.H, y, p)
            elif kind == "fade":
                a = p
            elif kind == "pop":
                sc_ = max(0.05, ease_out_back(t / ed) if enter == "pop" and t < ed else p)
                nw, nh = max(1, int(img.width * sc_)), max(1, int(img.height * sc_))
                cxp, by = x + img.width / 2, y + img.height
                img = img.resize((nw, nh), Image.BILINEAR)
                x, y = cxp - nw / 2, by - nh
        paste(frame, with_alpha(img, a) if a < 1 else img, x, y)

    def _camera(self, img: Image.Image, t: float) -> Image.Image:
        if not self.cam:
            return img
        p = ease_in_out(t / self.dur) if self.cam.get("ease", "inout") == "inout" else min(1.0, t / self.dur)
        z = self.cam.get("zoom", [1.0, 1.0])
        z = lerp(float(z[0]), float(z[1]), p) if isinstance(z, list) else float(z)
        c = self.cam.get("center", [0.5, 0.5])
        if isinstance(c[0], list):
            cx, cy = lerp(c[0][0], c[1][0], p), lerp(c[0][1], c[1][1], p)
        else:
            cx, cy = c
        if z <= 1.0001:
            return img
        w, h = self.W / z, self.H / z
        x0 = min(max(cx * self.W - w / 2, 0), self.W - w)
        y0 = min(max(cy * self.H - h / 2, 0), self.H - h)
        return img.resize((self.W, self.H), Image.BILINEAR, box=(x0, y0, x0 + w, y0 + h))

    def frame(self, t: float) -> Image.Image:
        img = self.bg.copy()
        for e in self.world:
            e.render(img, t)
        if self.bear:
            self._bear(img, t)
        img = self._camera(img, t)
        for e in self.overlay:
            e.render(img, t)
        self.subs.render(img, t)
        return img


def _compose_transition(prev: Image.Image, cur: Image.Image, kind: str, p: float, W: int, H: int) -> Image.Image:
    p = ease_in_out(p)
    if kind == "fade":
        return Image.blend(prev, cur, p)
    if kind == "dip":
        black = Image.new("RGB", (W, H), (0, 0, 0))
        return Image.blend(prev, black, p * 2) if p < 0.5 else Image.blend(black, cur, (p - 0.5) * 2)
    out = Image.new("RGB", (W, H))
    if kind == "slide_left":
        dx = int(W * p)
        out.paste(prev, (-dx, 0))
        out.paste(cur, (W - dx, 0))
    elif kind == "slide_up":
        dy = int(H * p)
        out.paste(prev, (0, -dy))
        out.paste(cur, (0, H - dy))
    else:
        return cur
    return out


def render_chunk(args) -> str:
    plan, f0, f1, out_path = args
    W, H, fps = plan["W"], plan["H"], plan["fps"]
    cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
           f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-threads", "2", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    renderers: dict[int, SceneRenderer] = {}
    scenes = plan["scenes"]
    for f in range(f0, f1):
        t = f / fps
        active = [s for s in scenes if s["_start"] - 1e-9 <= t < s["_start"] + s["_dur"]]
        if not active:
            active = [scenes[-1]]
        for k in list(renderers):   # 用完的場景丟掉，省記憶體
            s = scenes[k]
            if t >= s["_start"] + s["_dur"] + 0.1:
                del renderers[k]
        frames = []
        for s in active[-2:]:
            r = renderers.get(s["_idx"])
            if r is None:
                r = renderers[s["_idx"]] = SceneRenderer(s, W, H, fps)
            frames.append((s, r.frame(t - s["_start"])))
        if len(frames) == 2:
            (_, a), (s, b) = frames
            img = _compose_transition(a, b, s["_trans"], (t - s["_start"]) / max(s["_td"], 1e-6), W, H)
        else:
            img = frames[0][1]
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg 編碼失敗：{out_path}")
    return str(out_path)


# ---------------------------------------------------------------- 對外


def render(project: dict, aspect: str, out: Path, workers: int | None = None, log=print) -> dict:
    t0 = time.time()
    W, H = canvas_size(aspect)
    tag = out.stem
    work = WORK / tag
    work.mkdir(parents=True, exist_ok=True)
    B.build_sprites()   # 先在主行程建好角色分件（存檔），工作行程直接讀
    from . import plush as PL
    from . import plush2 as P2
    chars = {sc.get("character", project.get("character", "plush")) for sc in project.get("scenes", [])}
    if "plush_v1" in chars:
        PL.build()
    if "plush" in chars:
        P2.build()
    log(f"準備旁白與混音（{aspect}）…")
    wav = work / "audio.wav"
    plan = prepare(project, aspect, wav, log)
    (work / "plan.json").write_text(json.dumps({k: v for k, v in plan.items() if k != "scenes"} | {
        "scenes": [{k: v for k, v in s.items() if k not in ("_mouth", "_env")} for s in plan["scenes"]]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    N = plan["frames"]
    workers = workers or max(1, min(6, (os.cpu_count() or 2) // 2))
    workers = max(1, min(workers, N // 30 or 1))
    bounds = [round(N * k / workers) for k in range(workers + 1)]
    jobs = [(plan, bounds[k], bounds[k + 1], work / f"part{k:02d}.mp4") for k in range(workers)]
    log(f"算圖 {N} 格（{plan['total']:.1f} 秒），{workers} 個行程…")
    t1 = time.time()
    if workers == 1:
        parts = [render_chunk(jobs[0])]
    else:
        ctx = mp.get_context("spawn")
        with ctx.Pool(workers) as pool:
            parts = pool.map(render_chunk, jobs)
    t2 = time.time()
    lst = work / "parts.txt"
    lst.write_text("".join(f"file '{Path(p).as_posix()}'\n" for p in parts), encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                        "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", "-movflags", "+faststart", str(out)], capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "replace")[-800:])
    t3 = time.time()
    info = {"out": str(out), "seconds": plan["total"], "frames": N, "workers": workers,
            "prepare_s": round(t1 - t0, 1), "render_s": round(t2 - t1, 1), "total_s": round(t3 - t0, 1),
            "render_per_video_second": round((t3 - t0) / max(plan["total"], 1e-6), 2)}
    _record_produced(project, plan, out, aspect)
    log(f"完成：{out}（影片 {plan['total']:.1f} 秒；總耗時 {t3 - t0:.1f} 秒，"
        f"每 1 秒影片 {info['render_per_video_second']} 秒）")
    return info


def _record_produced(project: dict, plan: dict, out: Path, aspect: str) -> None:
    """學習紀錄（和 make_short 一樣寫 data/learning/produced.jsonl），讓 learn.py score／feedback 找得到這支。
    name＝輸出檔名（不含副檔名）。"""
    from common import TODAY
    scenes = plan["scenes"]
    rec = {"date": TODAY, "name": out.stem, "style": project.get("style", "finance"), "file": str(out),
           "seconds": round(plan["total"]), "segments": len(scenes), "mode": "narrated", "bgm": plan.get("bgm"),
           "aspect": aspect, "title": project.get("title", out.stem), "credit": project.get("credit"),
           "url": None, "id": None, "tool": "anim_bear", "character": plan.get("character"),
           "glasses": plan.get("glasses"), "avg_seg": round(plan["total"] / max(1, len(scenes)), 1),
           "transition": sorted({s.get("_trans") for s in scenes if s.get("_trans")}),
           "narr_chars": sum(len(s.get("say") or "") for s in scenes),
           "elements": sorted({e.get("type") for s in scenes for e in s.get("elements", []) if e.get("type")})}
    try:
        (DATA / "learning").mkdir(parents=True, exist_ok=True)
        with (DATA / "learning" / "produced.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError as e:   # 學習紀錄寫不進去不影響成品
        print(f"[警告] produced.jsonl 寫入失敗：{e}")


def preview(project: dict, aspect: str, t: float, out: Path, log=print) -> Path:
    """只算一格（全片時間 t 秒）存 PNG，調版面用。"""
    work = WORK / f"preview_{aspect.replace(':', 'x')}"
    work.mkdir(parents=True, exist_ok=True)
    plan = prepare(project, aspect, work / "audio.wav", log, normalize=False)
    W, H, fps = plan["W"], plan["H"], plan["fps"]
    sc = [s for s in plan["scenes"] if s["_start"] <= t < s["_start"] + s["_dur"]] or [plan["scenes"][-1]]
    s = sc[-1]
    img = SceneRenderer(s, W, H, fps).frame(t - s["_start"])
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out
