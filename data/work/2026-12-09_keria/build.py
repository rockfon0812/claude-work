"""熊博士研究筆記 No.01 Keria：長片產生器（卡片、動態片段、熊博士段、plan）。

用法（專案根目錄）：
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py tts        只量旁白（每列秒數）
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py cards      畫卡片
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py scenes     合成動態片段（沒變的跳過）
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py bears      熊博士段（anim_bear）
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py plan       寫 data/plans/2026-12-09_keria-notebook.json
  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\build.py all
時間：每列長度＝max(固定素材秒數, 旁白秒數＋0.15 起頭＋0.6 收尾)；彈性素材依權重分剩下的秒數。
跳字／小物件的出現時間可寫 "@關鍵詞"（旁白念到那個詞的時間，由 TTS 逐詞時間算）。
"""
from __future__ import annotations
import re

import hashlib
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import notebook_card as NC  # noqa: E402
from common import FFMPEG  # noqa: E402

WK = ROOT / "data" / "work" / "2026-12-09_keria"
CARD = ROOT / "data" / "cards" / "2026-12-09_keria"
CLIP = WK / "clips"
SRC = WK / "src"
BEAR = WK / "bear"
TTSD = WK / "tts"
PLAN = ROOT / "data" / "plans" / "2026-12-09_keria-notebook.json"
VOICE, RATE = "zh-TW-HsiaoChenNeural", "+0%"
for p in (CARD, CLIP, BEAR, TTSD):
    p.mkdir(parents=True, exist_ok=True)

SRCS = {  # 本機片段：檔名 → (原片網址, 片段起點秒, 出處)
    "T_3538_3582": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3538, "LoL Esports 官方 VOD：2022 世界賽決賽 DRX vs T1"),
    "T_3610_3668": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3610, "LoL Esports 官方 VOD：2022 世界賽決賽 DRX vs T1"),
    "K_17648_17664": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17648, "LoL Esports 官方轉播：2026 世界賽八強 T1 vs KC"),
    "K_17732_17748": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17732, "LoL Esports 官方轉播：2026 世界賽八強 T1 vs KC"),
    "K_17822_17836": ("https://www.youtube.com/watch?v=3bjMhxxyc-4", 17822, "LoL Esports 官方轉播：2026 世界賽八強 T1 vs KC"),
    "Q_1472_1482": ("https://www.youtube.com/watch?v=QsHEsYUYa6E", 1472, "LCK 官方：2020 LCK 春季季後賽 T1 vs DRX 精華"),
    "V_8_62": ("https://www.youtube.com/watch?v=V3RGFtD2DFQ", 8, "Esports Awards：2020 PC Rookie of the Year"),
    # v2（使用者 12-09 晚：真實畫面 40–50%）
    "W22T_3668_3702": ("https://www.youtube.com/watch?v=TzsCRtzIhDE", 3668, "LoL Esports 官方 VOD：2022 世界賽決賽 DRX vs T1（頒獎）"),
    "M22_2948_2962": ("https://www.youtube.com/watch?v=Ptk_SEOqjps", 2948, "LoL Esports VODs and Highlights：2022 MSI 決賽 RNG vs T1 第 5 局（頒獎）"),
    "M22_3014_3026": ("https://www.youtube.com/watch?v=Ptk_SEOqjps", 3014, "LoL Esports VODs and Highlights：2022 MSI 決賽 RNG vs T1 第 5 局（頒獎）"),
    "U22_1628_1652": ("https://www.youtube.com/watch?v=OAJGhI1cftw", 1628, "LCK Global 官方：2022 LCK 夏季決賽 GEN vs T1 精華"),
    "W23_642_688": ("https://www.youtube.com/watch?v=g3NcF5Uv-w4", 642, "LoL Esports 官方：2023 世界賽決賽 WBG vs T1 精華"),
    "W25_2606_2630": ("https://www.youtube.com/watch?v=AXp6hL8MuDE", 2606, "LoL Esports 官方：2025 世界賽決賽 KT vs T1 第 5 局"),
    "M25_3798_3822": ("https://www.youtube.com/watch?v=TQiYG-tKakY", 3798, "LoL Esports 官方：2025 MSI 決賽 GEN vs T1 第 5 局"),
    "M26_3480_3542": ("https://www.youtube.com/watch?v=8y6Stw9O8J8", 3480, "LoL Esports 官方：2026 MSI 敗部 G2 vs T1 第 4 局"),
    "KI_full": ("https://www.youtube.com/watch?v=-dyK1IYdbMo", 0, "LCK 官方：Case Files - Keria, The Genius Monster"),
    "S26_full": ("https://www.youtube.com/watch?v=LgiefI3GNbw", 0, "LoL Esports 官方：2026 世界賽四強 T1 vs BLG 精華"),
    "Z27_full": ("https://www.youtube.com/watch?v=gfVF1LRvluY", 0, "T1 官方：Welcome Back Home, Zeus"),
    "FJ_169": ("https://www.youtube.com/shorts/FJq9dyhTiJ0", 0, "LoL Esports Moments：2017 世界賽決賽 Ruler 法洛士大招抓 Faker（本地 16:9：同片模糊當背景、主畫面置中、裁掉底部記分板）"),
    "G17_3156_3162": ("https://www.youtube.com/watch?v=REFARlys_6A", 3156, "LoL Esports：2017 世界賽決賽 SSG vs SKT 第 3 局（賽後）"),
    "Q20_3378_3388": ("https://www.youtube.com/watch?v=CTxK2tDyWkU", 3378, "LoL Esports 官方：2020 世界賽八強 DWG vs DRX"),
    "Q20_3514_3520": ("https://www.youtube.com/watch?v=CTxK2tDyWkU", 3514, "LoL Esports 官方：2020 世界賽八強 DWG vs DRX"),
    "W24_25166_25178": ("https://www.youtube.com/watch?v=jWjrdz-lLdU", 25166, "LoL Esports 官方：2024 世界賽決賽 BLG vs T1（頒獎）"),
}


def AI(n: int) -> str:
    return f"assets/scenes/keria/AI-{n:02d}.png"


def PH(pid) -> str:
    return f"assets/scenes/keria/photos/{pid}.jpg"


# 念法詞典的雜湊：詞典改了（例：T1→踢萬），TTS 快取與熊段都要重算
PRON_HASH = hashlib.md5((Path(__file__).resolve().parents[3] / "assets" / "tts_pronunciation.json").read_bytes()).hexdigest()[:10]


def h(obj) -> str:
    return hashlib.md5(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:12]


# ───────────────────────── 旁白量測

def tts_measure(text: str) -> tuple[float, list]:
    key = h([text, VOICE, RATE, PRON_HASH])
    js = TTSD / f"{key}.json"
    if js.exists():
        d = json.loads(js.read_text(encoding="utf-8"))
        return d["d"], d["words"]
    from make_short import probe, tts
    mp3 = TTSD / f"{key}.mp3"
    words = tts(text, mp3, VOICE, RATE)
    d = probe(mp3)["duration"]
    if words:
        d = min(d, words[-1][1] + 0.15)
    js.write_text(json.dumps({"text": text, "d": d, "words": words}, ensure_ascii=False), encoding="utf-8")
    return d, words


# ───────────────────────── 卡片

_CARDS: dict[str, dict] = {}


def card(name: str, **spec) -> str:
    out = CARD / f"{name}.png"
    spec = {"out": str(out), **spec}
    _CARDS[name] = spec
    return str(out.relative_to(ROOT)).replace("\\", "/")


def _deps(obj, skip=None) -> list:
    """spec 裡引用到的圖檔（AI 場景圖、照片…）的修改時間：同名換圖時要重畫。"""
    out = []
    if isinstance(obj, dict):
        for k, v in sorted(obj.items()):
            if k != "out":
                out += _deps(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            out += _deps(v)
    elif isinstance(obj, str) and obj.lower().endswith((".png", ".jpg", ".jpeg")):
        q = Path(obj) if Path(obj).is_absolute() else ROOT / obj
        out.append([obj, q.stat().st_mtime if q.exists() else 0])
    return out


def draw_cards(force=False):
    for name, spec in _CARDS.items():
        stamp = Path(spec["out"]).with_suffix(".json")
        if not force and Path(spec["out"]).exists() and stamp.exists() and stamp.read_text(encoding="utf-8") == json.dumps([spec, _deps(spec)], sort_keys=True):
            continue
        miss = [d[0] for d in _deps(spec) if not d[1]]
        if miss:
            print("SKIP card", name, "缺圖", miss)
            continue
        NC.draw_card(spec)
        stamp.write_text(json.dumps([spec, _deps(spec)], sort_keys=True), encoding="utf-8")
        print("card", name)


def grab(src: str, t: float, name: str) -> str:
    """從本機原片取一格（原片秒數 t）存 PNG。"""
    out = CARD / f"frame_{name}.png"
    if not out.exists() and (SRC / f"{src}.mp4").exists():
        base = SRCS[src][1]
        subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t - base:.3f}", "-i", str(SRC / f"{src}.mp4"),
                        "-frames:v", "1", "-vf", "scale=1920:1080", str(out)], check=True)
    return str(out.relative_to(ROOT)).replace("\\", "/")


# ───────────────────────── 列（腳本的 R01–R52）

class Row:
    def __init__(self, rid, say="", chapter=None, bgm=None, note="", source_text="無對白（旁白）"):
        self.id, self.say, self.chapter, self.bgm = rid, say, chapter, bgm
        self.note, self.source_text = note, source_text
        self.parts, self.sfx, self.min_len = [], [], 0.0
        self.d, self.words = (tts_measure(say) if say else (0.0, []))

    # 旁白念到 keyword 的時間（相對這一列開頭；make_short 旁白從片段開頭 +0.15 秒開始）
    def kw(self, key: str, nth: int = 1) -> float:
        def _spoken(x):
            from make_short import _apply_pronunciation
            return _apply_pronunciation(x)[0]

        def _norm(x):
            return re.sub(r"[\s，。、；：！？「」『』（）,.;:!?\"'—…-]", "", x)
        text, idx = "", []
        for a, b, w in self.words:
            idx.append((len(text), a))
            text += _norm(w)
        pos = -1
        for cand in (_norm(key), _norm(_spoken(key))):
            pos = -1
            for _ in range(nth):
                pos = text.find(cand, pos + 1)
                if pos < 0:
                    break
            if pos >= 0:
                break
        if pos < 0:
            raise KeyError(f"{self.id} 旁白找不到「{key}」")
        t = 0.0
        for p, a in idx:
            if p <= pos:
                t = a
        return 0.15 + t

    def at(self, v) -> float:
        if isinstance(v, str):
            off = 0.0
            if "+" in v[1:]:
                v, o = v.rsplit("+", 1)
                off = float(o)
            elif "-" in v[1:] and v.rsplit("-", 1)[1].replace(".", "").isdigit():
                v, o = v.rsplit("-", 1)
                off = -float(o)
            return self.kw(v[1:]) + off
        return float(v)

    def add(self, **p):
        self.parts.append(p)
        return self

    def scene(self, w=1.0, secs=None, **spec):
        return self.add(kind="scene", w=w, secs=secs, spec=spec)

    def video(self, src, a, b, **kw):
        return self.add(kind="video", secs=b - a, src=src, a=a, b=b, **kw)

    def bear(self, name):
        return self.add(kind="bear", name=name)

    def fx(self, name, at):
        self.sfx.append((name, at))
        return self

    def layout(self):
        """算出每一段的長度與起點（相對這一列）。"""
        need = max(self.min_len, (self.d + 0.15 + 0.6) if self.say else 0.0)
        fixed = sum(p["secs"] for p in self.parts if p.get("secs") is not None)
        flex = [p for p in self.parts if p.get("secs") is None]
        rest = max(need - fixed, 0.0)
        wsum = sum(p.get("w", 1.0) for p in flex) or 1.0
        t = 0.0
        for p in self.parts:
            ln = p["secs"] if p.get("secs") is not None else max(rest * p.get("w", 1.0) / wsum, 1.2)
            p["_len"] = round(ln * 30) / 30
            p["_t0"] = t
            t += p["_len"]
        self.length = t
        return t


def L(png, at=0.0, how="pop", dur=0.35, until=None, kf=None):
    d = {"png": png, "at": at, "in": how, "dur": dur}
    if until is not None:
        d["until"] = until
    if kf:
        d["kf"] = kf
    return d


def ov(name, *items, strip=None):
    """透明疊加層（1920x1080）。"""
    its = list(items)
    if strip:
        its.append({"kind": "strip", "year": strip})
    return card(name, type="overlay", bg="none", items=its)


STRIP_CACHE = {}


def strip(year):
    if year not in STRIP_CACHE:
        STRIP_CACHE[year] = ov(f"strip_{year}", strip=str(year))
    return STRIP_CACHE[year]


# ───────────────────────── 腳本

def rows() -> list[Row]:
    R = []

    # ── 冷開場
    r = Row("R01", "2022 年，舊金山。有人說，他答應過，要幫自己拿下世界冠軍。", bgm="suspense/Lightless Dawn",
            note="2022 世界賽決賽賽後：背後印 KERIA 的 T1 黑外套被穿白色 DRX 球衣的選手抱住（第一格就是外套背面）",
            source_text="無對白（轉播靜音）")
    r.video("T_3610_3668", 3648, 3656, fx="zoomin",
            overlays=[(ov("r01_place", {"kind": "hand", "text": "2022．舊金山", "xy": [0.16, 0.83], "size": 72, "color": "paper"}), 0.3)])
    r.fx("boom", 0.0).fx("riser", 2.5).fx("notebook/drone", 0.0)   # 冷開場低頻墊底到 R04 配樂進來（gap_check 抓到 0–17 秒有 0.7–1.1 秒死寂）
    R.append(r)

    r = Row("R02", "那個人後來真的拿到了。只是那一天，他站在對面。",
            note="DRX 選手擁抱慶祝 → 定格褪成米白紙色、紅筆斜線", source_text="無對白（轉播靜音）")
    r.video("T_3538_3582", 3572, 3575.2)   # 3575.5 起交叉溶到 T1 選手掩面，不能用
    fr = grab("T_3538_3582", 3575.0, "r02")
    r.scene(w=1, bg={"image": fr, "move": "in", "amount": 0.03, "paper": 0.82, "paper_at": [0.0, 0.9]},
            layers=[L(ov("r02_slash", {"kind": "line", "pts": [[0.22, 0.78], [0.80, 0.22]], "width": 16}), 0.7, "wipe", 0.45)])
    r.fx("notebook/pen_write", "@站在對面+0.4").fx("whoosh", "@站在對面+1.2")
    R.append(r)

    # 片頭章＋熊博士開場（anim_bear，見 bears()）
    r = Row("R03", "", note="片頭章：熊博士翻開筆記本，扉頁「熊博士研究筆記 No.01」，蓋紅色研究章「Keria」")
    r.bear("b03")
    R.append(r)
    r = Row("R04", "我是熊博士。這本筆記研究 Keria。他有多強，大家都知道；我們要講的，是他怎麼變成現在這樣。"
                   "三條線索：一間網咖、一個承諾、一座到現在還缺的獎盃。還有，有人看著他哭，想起了 2017 年的 Faker。",
            bgm="calm/Inspired", note="熊博士在左揮手→解說→指向右頁；右頁依序貼上 CRT 螢幕、信封、空獎盃輪廓三張手繪小圖，最後浮出「2017？」便條被紅筆圈起")
    r.bear("b04")
    R.append(r)

    # ── Chapter 1
    r = Row("R05", "", chapter="Ch1 他從哪裡來？", bgm="warm/Dreamer", note="章節卡 Chapter 1 他從哪裡來？（背景 AI-01 模糊）")
    r.min_len = 2.4
    chap(r, 1, "他從哪裡來？", AI(1), "2000s")
    R.append(r)

    r = Row("R06", "Keria 是釜山人。他自己開過玩笑：我也是釜山火拳，不信去釜山問。記住釜山，這個城市後面還會出現。",
            note="v2 真實畫面：釜山空拍（LCK Case Files）→ Keria 走向「부산」霓虹牆；便條本名、手寫引言",
            source_text="本人玩笑（Daily Esports 轉貼）")
    r.video("KI_full", 60.1, 64.8, overlays=[
        (strip("2000s"), 0),
        (ov("r06_name", {"kind": "sticky", "text": "Keria\n本名 Ryu Min-seok", "xy": [0.18, 0.30], "w": 380, "size": 50}), 0.4),
        (ov("r06_pin", {"kind": "tag", "text": "釜山 Busan", "xy": [0.72, 0.30], "size": 54}, {"kind": "pin", "xy": [0.72, 0.215]}), "@釜山人")])
    r.video("KI_full", 535.3, 542.6, overlays=[
        (strip("2000s"), 0),
        (ov("r06_q", {"kind": "hand", "text": "「我也是*釜山火拳*」", "xy": [0.27, 0.70], "size": 76, "color": "paper", "angle": 2}), "@我也是")])
    r.fx("notebook/pin", "@釜山人+0.1").fx("pop", "@我也是")
    R.append(r)

    r = Row("R07", "4 歲那年，奶奶有事要辦，把他和哥哥暫時放在網咖。聽大人講，那時候他就跟著哥哥玩星海爭霸。",
            note="v2：童年照片（LCK Case Files）→ AI-02 2000 年代網咖擬真圖（無人物）慢推；紅色手寫「4 歲」、引言紙條",
            source_text="本人原話（LoL Esports 官方人物訪談）")
    r.video("KI_full", 75.1, 77.9, overlays=[(strip("2000s"), 0),
        (ov("r07_age", {"kind": "hand", "text": "*4 歲*", "xy": [0.20, 0.30], "size": 190, "color": "red", "angle": -6}), "@4 歲")])
    r.scene(bg={"image": AI(2), "move": "in", "amount": 0.10}, layers=[
        L(strip("2000s"), 0, "none"),
        L(card("r07_q", type="quote", bg="none", text="奶奶把他和哥哥暫時放在網咖", who="Keria", tag="轉述", box=[0.62, 0.70, 0.56], size=58),
          "@把他和哥哥", "up"),
    ])
    r.fx("notebook/stamp", "@4 歲+0.1")
    R.append(r)

    r = Row("R08", "把他帶進英雄聯盟的，也是哥哥。哥哥給他看 MadLife 選手的精華影片。那支影片太迷人了，他就從那時候開始玩。",
            note="v2：兄弟童年照 → 哥哥受訪 → MadLife 當年在台上 → Azubu Frost 比賽畫面（LCK Case Files）；便條「MadLife 的精華影片」、手寫「開始玩」",
            source_text="本人原話（LoL Esports 官方人物訪談）")
    r.video("KI_full", 83.1, 84.8, overlays=[(strip("2000s"), 0)])
    r.video("KI_full", 96.1, 99.4, overlays=[(strip("2000s"), 0)])
    r.video("KI_full", 38.0, 41.3, overlays=[(strip("2012"), 0),
        (ov("r08_note", {"kind": "sticky", "text": "MadLife 的\n精華影片", "xy": [0.82, 0.30], "w": 400, "size": 56}), "@MadLife")], push=(1.45, 0.3, 0.0))   # v3：推近到臉，字幕不壓原片名條
    r.video("KI_full", 117.6, 121.6, overlays=[(strip("2012"), 0),
        (ov("r08_play", {"kind": "hand", "text": "→ 從那時候*開始玩*", "xy": [0.50, 0.66], "size": 74, "color": "paper"}), "@開始玩")])
    r.fx("pop", "@MadLife").fx("notebook/pen_write", "@開始玩")
    R.append(r)

    st = [{"kind": "sticky", "text": n, "xy": xy, "w": 300, "size": 64, "angle": a}
          for n, xy, a in (("Keria", [0.22, 0.34], -4), ("Pyosik", [0.50, 0.30], 3), ("Deft", [0.78, 0.36], -2))]
    r = Row("R09", "後來，他成了 DRX 的練習生。2019 年 12 月，他和同期練習生 Pyosik 一起升上一軍，下路搭檔是老將 Deft。",
            note="AI-04 首爾深夜練習室（無人）向右平移；三張名字便條 Keria／Pyosik／Deft 依序貼上",
            source_text="事實（Dot Esports、Inven Global）")
    r.scene(bg={"image": AI(4), "move": "right", "amount": 0.06}, layers=[
        L(strip("2019"), 0, "none"),
        L(ov("r09_tag", {"kind": "tag", "text": "2019．12　升上一軍", "xy": [0.5, 0.12], "size": 46}), "@2019", "fade"),
        L(ov("r09_k", st[0]), "@他和同期", "pop"),
        L(ov("r09_p", st[1]), "@Pyosik", "pop"),
        L(ov("r09_d", st[2]), "@Deft", "pop"),
    ])
    r.fx("pop", "@他和同期").fx("pop", "@Pyosik").fx("pop", "@Deft")
    R.append(r)

    flat = card("r10_flat", type="overlay", bg=AI(4), bg_blur=0, bg_dim=0.18, items=st)
    r = Row("R10", "記住這個名字：Deft。三年後，他們會在世界賽決賽重逢。",
            note="同一面白板推近到「Deft」便條，紅筆圈兩圈，手寫「2022 →　重逢」")
    r.scene(bg={"image": flat, "move": "zoomto", "amount": 0.55, "focus": [0.78, 0.40]}, layers=[
        L(ov("r10_circle", {"kind": "circle", "box": [0.36, 0.20, 0.66, 0.66], "width": 12}), "@Deft", "wipe", 0.6),
        L(ov("r10_note", {"kind": "hand", "text": "2022 →　*重逢*", "xy": [0.50, 0.82], "size": 96, "color": "paper"}), "@重逢-0.6", "up"),
    ])
    r.fx("notebook/pen_circle", "@Deft")
    R.append(r)

    # ── Chapter 2
    r = Row("R11", "", chapter="Ch2 新人能走多遠？", bgm="upbeat/Wallpaper", note="章節卡 Chapter 2 新人能走多遠？（背景 AI-05 模糊）")
    r.min_len = 2.4
    chap(r, 2, "新人能走多遠？", AI(5), "2020")
    R.append(r)

    names = ["Doran", "Pyosik", "Chovy", "Deft", "Keria"]
    r = Row("R12", "2020 年，是他升上一軍後的第一年。DRX 的陣容是 Doran、Pyosik、Chovy、Deft，還有 Keria。",
            note="v2：2020 LCK 春季 DRX 選角畫面 → DRX 隊服的 Keria（LCK Case Files）；下緣資訊條五個名字依序彈出",
            source_text="事實（ESPN）")
    lay = [(strip("2020"), 0)]
    for k, nm in enumerate(names):
        lay.append((card(f"r12_n{k}", type="lineup", bg="none", style="strip", names=names, hi=["Keria"], y=0.70, upto=k + 1, only=k),
                    f"@{nm}" if k < 4 else "@還有 Keria"))
        r.fx("pop", f"@{nm}" if k < 4 else "@還有 Keria")
    r.video("KI_full", 202.1, 206.3, overlays=[(strip("2020"), 0),
        (ov("r12_tag", {"kind": "tag", "text": "2020　DRX", "xy": [0.5, 0.14], "size": 50}), 0.3)], push=(1.15, 0.5, 0.2))   # v3：裁掉下緣 2020 LCK SPRING
    r.video("KI_full", 230.3, 236.8, overlays=lay)
    R.append(r)

    r = Row("R13", "新人年的春季賽，他就進了 All-LCK 一隊，還拿下新人獎。年底，Esports Awards 把年度 PC 新人頒給他。",
            note="數據卡兩個紅章「All-LCK 一隊」「新人獎」→ Esports Awards 2020 得獎卡與 Keria 鏡頭（靜音）",
            source_text="事實（Inven Global、Deadline）；影片段無對白（靜音）")
    # v2：自製數據卡改成 2020 DRX 比賽畫面（LCK Case Files）＋同樣兩個紅章
    r.video("KI_full", 222.2, 227.0, overlays=[(strip("2020"), 0),
        (ov("r13_s1", {"kind": "stamp", "text": "All-LCK 一隊", "xy": [0.36, 0.62], "size": 150, "angle": -8}), "@All-LCK"),
        (ov("r13_s2", {"kind": "stamp", "text": "新人獎", "xy": [0.68, 0.64], "size": 150, "angle": 7}), "@新人獎")])
    r.video("V_8_62", 12, 15.4, note2="得獎卡")
    r.video("V_8_62", 27, 29.3)
    r.fx("notebook/stamp", "@All-LCK+0.1").fx("notebook/stamp", "@新人獎+0.1")
    R.append(r)

    r = Row("R14", "", note="Keria 得獎影片＋原片燒錄英文字幕；上方中文字幕＝燒錄字幕翻譯。原聲只有頒獎音樂、聽不到人聲（whisper 三種設定都抓不到）→ 靜音，配樂接續",
            source_text="Keria：I have received Young Player award at LCK Spring（原片燒錄英文字幕）")
    r.video("V_8_62", 51.5, 54.5, keep_audio=False,   # 審片 12-09：張嘴沒聲音 6.8 秒像音軌壞，縮成 3 秒
            overlays=[(ov("r14_sub", {"kind": "hand", "font": "h", "text": "我拿到了 LCK 春季賽的新人獎", "xy": [0.5, 0.11], "size": 60, "color": "paper"}), 0.0)])
    R.append(r)

    r = Row("R15", "但新人年也有另一面。春季季後賽第二輪，DRX 一比三輸了。把他們淘汰的，是 T1。",
            bgm="calm/Deliberate Thought", note="自製比分卡 DRX 1–3 T1（T1 紅字）→ 官方賽後比分卡原貌 2 秒（靜音）",
            source_text="事實（Inven Global）")
    sc15 = card("r15_card", type="data", bg="desk", kicker="2020 LCK 春季　季後賽第二輪", big="DRX  1–3  *T1*", big_size=170)
    r.scene(w=1, bg={"card": sc15, "move": "in", "amount": 0.05})
    r.video("Q_1472_1482", 1476, 1478)
    r.fx("boom", "@一比三")
    R.append(r)

    r = Row("R16", "那年秋天，DRX 打進世界賽，在八強被 DWG 零比三擋下。",
            note="v2：2020 世界賽八強 DAMWON GAMING VICTORY 轉播畫面 → DRX 走下世界賽舞台（LCK Case Files）；紅字錨點「八強 0–3」",
            source_text="事實（Inven Global）")
    r.video("Q20_3378_3388", 3378.1, 3381.5, overlays=[(strip("2020"), 0)])
    r.video("KI_full", 246.1, 248.3, overlays=[(strip("2020"), 0),
        (ov("r16_a", {"kind": "anchor", "text": "八強 0–3", "xy": [0.76, 0.18], "size": 110}), "@零比三")])
    r.video("KI_full", 248.7, 251.1, overlays=[(strip("2020"), 0)])
    r.fx("boom", "@零比三")
    R.append(r)

    pins = card("r17_pins", type="pins", bg=AI(7), pins=[{"date": "11/16", "text": "DRX 合意解約"}, {"date": "11/18", "text": "T1 官宣", "red": True}],
                gap="")
    r = Row("R17", "11 月 16 號，DRX 宣布和他合意解約。兩天後，T1 官宣簽下 Keria。為什麼選 T1？官方沒有說過原因。",
            note="時間軸卡兩根圖釘「11/16 解約」「11/18 T1 官宣」＋紅字「2 天」→ AI-07 長走廊盡頭透紅光的門，手寫問號",
            source_text="事實（DRX 官方 X、Inven Global）")
    r.scene(w=1.4, bg={"card": pins, "move": "in", "amount": 0.04}, layers=[
        L(ov("r17_gap", {"kind": "hand", "font": "h", "text": "*2 天*", "xy": [0.5, 0.30], "size": 120, "color": "red"}), "@兩天", "stamp", 0.3)])
    r.scene(w=1, bg={"image": AI(7), "move": "in", "amount": 0.10}, layers=[
        L(strip("2020"), 0, "none"),
        L(ov("r17_q", {"kind": "hand", "text": "*？*", "xy": [0.5, 0.42], "size": 260, "color": "red"}), "@沒有說過原因", "pop")])
    r.fx("notebook/pin", "@11 月").fx("notebook/pin", "@兩天後").fx("boom", "@兩天")
    R.append(r)

    r = Row("R18", "聽到要去 T1，他真的不敢相信，因為 Faker 也在。第一次見到 Faker，感覺像在看天上的人。淘汰他的那支隊伍，成了他的新家。",
            note="v2：Keria 受訪笑 → Faker 受訪（LCK Case Files）＋引言「像在看天上的人」→ T1 選手名牌大螢幕（Keria 在最右）",
            source_text="本人原話（LoL Esports 官方人物訪談）")
    r.video("KI_full", 169.0, 172.4, overlays=[(strip("2020"), 0)])
    r.video("KI_full", 276.1, 284.0, overlays=[(strip("2021"), 0),
        (card("r18_q", type="quote", bg="none", text="第一次見到 Faker，\n像在看*天上的人*", who="Keria", tag="轉述", box=[0.20, 0.62, 0.34], size=50),
         "@第一次見到")])
    r.video("KI_full", 326.1, 328.0, overlays=[(strip("2021"), 0)])   # 鏡頭在搖，不畫圈（圈會對不到人）
    R.append(r)

    # ── Chapter 3
    r = Row("R19", "", chapter="Ch3 最好的一年，為什麼最痛？", bgm="epic/Heroic Age", note="章節卡 Chapter 3（背景 AI-09 模糊）")
    r.min_len = 2.6
    chap(r, 3, "最好的一年，為什麼最痛？", AI(9), "2022")
    R.append(r)

    r = Row("R20", "2022 年春天，T1 常規賽十八勝零敗，LCK 第一次有隊伍全勝。Keria 拿下常規賽 MVP，LCK 史上第一位輔助 MVP。",
            note="v2：18 勝 0 敗最後一場 → T1 全勝鞠躬 → 常規賽 MVP 官方卡 → Keria 在座位（LCK Case Files）；紅字錨點 18–0、資訊條「史上第一位輔助 MVP」",
            source_text="事實（Inven Global、Dot Esports）")
    r.video("KI_full", 347.0, 349.65, overlays=[(strip("2022"), 0),
        (ov("r20_a", {"kind": "anchor", "text": "18–0", "xy": [0.5, 0.40], "size": 190}), "@十八勝")])
    r.video("KI_full", 354.1, 356.8, overlays=[(strip("2022"), 0)])
    r.video("KI_full", 361.1, 365.45, overlays=[(strip("2022"), 0)], push=(1.3, 0.5, 0.1))   # v3：推近，字幕不壓 MVP 卡的 KERIA 大字
    r.video("KI_full", 366.1, 368.9, overlays=[(strip("2022"), 0),
        (ov("r20_mvp", {"kind": "tag", "text": "LCK 史上第一位　輔助 MVP", "xy": [0.62, 0.20], "size": 56}), 0.2)])
    r.fx("boom", "@十八勝").fx("ding", "@Keria 拿下")
    R.append(r)

    r = Row("R21", "季後賽決賽，T1 三比一奪冠。他哭了。出道以後，他一直懷疑自己的實力；這季全勝，才終於有了把握。",
            note="v2：決賽最後一波主堡 → 舉盃 → Keria 戴口罩拭淚 → Keria 受訪（LCK Case Files）；錨點「決賽 3–1」、手寫「懷疑」",
            source_text="本人原話（LoL Esports 官方人物訪談）")
    r.video("KI_full", 446.9, 448.9, overlays=[(strip("2022"), 0),
        (ov("r21_s", {"kind": "anchor", "text": "決賽 3–1", "xy": [0.5, 0.30], "size": 110}), "@三比一")])
    r.video("KI_full", 453.2, 455.0, overlays=[(strip("2022"), 0)])
    r.video("KI_full", 467.1, 473.0, overlays=[(strip("2022"), 0),
        (ov("r21_h", {"kind": "hand", "text": "一直*懷疑*自己", "xy": [0.20, 0.26], "size": 76, "color": "paper", "angle": -3}), "@懷疑")])
    r.video("KI_full", 474.1, 476.6, overlays=[(strip("2022"), 0)])
    r.fx("pop", "@懷疑")
    R.append(r)

    r = Row("R22", "還記得釜山嗎？五月，MSI 決賽就辦在他的故鄉。T1 二比三輸給 RNG，而 RNG 因為防疫，人在中國遠端比賽。",
            note="拍立得：2022-05-26 釜山 MSI 媒體日 Keria 與 Gumayusi（Flickr 52101496459）＋圖釘「釜山」→ v2：RNG 在遠端掛獎牌的官方轉播畫面，紅字 2–3、便條「遠端」",
            source_text="事實（Upcomer、Yahoo）")
    pol = card("r22_pol", type="polaroid", bg="desk", paper_page=True,
               photos=[{"path": PH(52101496459), "box": [0.45, 0.50, 0.42], "ratio": 0.75, "focus": [0.5, 0.42], "caption": "2022．5．釜山", "angle": -3}])
    r.scene(w=1, bg={"card": pol, "move": "in", "amount": 0.05}, layers=[
        L(ov("r22_pin", {"kind": "tag", "text": "釜山", "xy": [0.80, 0.30], "size": 60}, {"kind": "pin", "xy": [0.80, 0.21]}), 0.4, "stamp", 0.3)])
    r.video("M22_3014_3026", 3018.1, 3024.0, overlays=[(strip("2022"), 0),
        (ov("r22_a", {"kind": "anchor", "text": "MSI 決賽 2–3", "xy": [0.56, 0.79], "size": 78}), "@二比三"),
        (ov("r22_r", {"kind": "tag", "text": "RNG 遠端比賽", "xy": [0.22, 0.79], "size": 44}), "@遠端")])
    r.fx("notebook/pin", 0.4).fx("boom", "@二比三").fx("pop", "@遠端")
    R.append(r)

    lines23 = ["2022 決賽", "① MSI　2–3", "② 夏季　0–3", "③ *？*"]
    r = Row("R23", "頒獎的時候，現場觀眾看著一座空舞台。八月，夏季決賽，零比三。這一年，只剩最後一個決賽。",
            note="v2：MSI 頒獎時現場只有主持人、冠軍在螢幕另一邊的官方轉播畫面 → 數據卡「2022 決賽：① MSI 2–3 ② 夏季 0–3 ③ ？」", source_text="事實（Inven Global）")
    r.video("M22_2948_2962", 2950.1, 2954.2, overlays=[(strip("2022"), 0)])
    c1 = card("r23_c1", type="data", bg=AI(12), big="\n".join(lines23[:2]), big_size=100, kicker="")
    c2 = card("r23_c2", type="data", bg=AI(12), big="\n".join(lines23[:3]), big_size=100, kicker="")
    c3 = card("r23_c3", type="data", bg=AI(12), big="\n".join(lines23), big_size=100, kicker="")
    r.scene(w=1.2, bg={"card": c1, "move": "in", "amount": 0.03}, layers=[L(c2, "@零比三", "none"), L(c3, "@只剩", "none")])
    r.fx("boom", "@零比三").fx("ding", "@只剩")
    R.append(r)
    sc23 = c3

    r = Row("R24", "Keria 答應過，要幫我拿世界冠軍。說這句話的，是他的老搭檔 Deft。", bgm="epic/Crossing the Chasm",
            note="AI-13 舊金山海灣夜景慢推；剪報風引言卡「Keria 答應過要幫我拿世界冠軍」英譯", source_text="Deft 受訪（Inven Global，英譯）")
    r.scene(bg={"image": AI(13), "move": "in", "amount": 0.08}, layers=[
        L(strip("2022"), 0, "none"),
        L(card("r24_q", type="quote", bg="none", text="Keria 答應過\n要幫我拿世界冠軍", who="Deft", tag="英譯", box=[0.5, 0.45, 0.62], size=70), 0.2, "left")])
    r.fx("whoosh", 0.1)
    R.append(r)

    r = Row("R25", "四強後，Keria 說：DRX 進決賽的話，他一定贏。Deft 回應：現在，是他兌現承諾的時候了，我一定會贏。",
            note="對照卡：左 Keria「DRX 進決賽，我一定贏」右 Deft「是他兌現承諾的時候了」（英譯）＋紅色閃電線 → AI-13 推到體育館",
            source_text="兩人受訪（Inven Global，英譯）")
    vs = card("r25_vs", type="vs", bg=AI(13), title="2022 世界賽四強後", left={"who": "Keria", "text": "DRX 進決賽的話，我一定贏"},
              right={"who": "Deft", "text": "是他兌現承諾的時候了，我一定會贏"}, tag="英譯")
    r.scene(w=1.4, bg={"card": vs, "move": "in", "amount": 0.04})
    r.scene(w=1, bg={"image": AI(13), "move": "zoomto", "amount": 0.25, "focus": [0.7, 0.5]}, layers=[L(strip("2022"), 0, "none")])
    r.fx("riser", "@Deft 回應")
    R.append(r)

    r = Row("R26", "11 月 5 號，舊金山大通中心。決賽對面，是 Deft，和當年一起升上一軍的 Pyosik。",
            note="決勝局最後一波（下方名牌 KINGEN／PYOSIK／ZEKA／DEFT／BERYL）→ 定格推近名牌，紅筆圈 PYOSIK、DEFT（放大鏡）",
            source_text="無對白（轉播靜音）")
    r.video("T_3538_3582", 3542, 3549)
    r.scene(w=1, **MAGNIFIER_R26)
    r.fx("notebook/pen_circle", "@Deft").fx("notebook/pen_circle", "@Pyosik")
    R.append(r)

    r = Row("R27", "第五局打完，DRX 三比二。那座世界冠軍，Deft 拿到了。一年裡的第三個決賽，T1 又輸了。",
            note="DRX 2022 WORLD CHAMPIONS 官方字卡 → v2：DRX 舉起獎盃（官方頒獎畫面）→ T1 選手抱頭趴桌、角落 R23 數據卡③打紅叉；說完配樂全停 2 秒留白",
            source_text="無對白（轉播靜音）")
    r.video("T_3538_3582", 3560, 3565)
    r.video("W22T_3668_3702", 3698.0, 3700.8, overlays=[(strip("2022"), 0)])
    r.video("T_3610_3668", 3614, 3617.6,
            overlays=[(ov("r27_corner", {"kind": "polaroid", "path": sc23, "xy": [0.85, 0.24], "w": 0.22, "ratio": 0.5625, "angle": 4}), 0.3),
                      (ov("r27_x", {"kind": "line", "pts": [[0.80, 0.14], [0.91, 0.34]], "width": 12},
                          {"kind": "line", "pts": [[0.91, 0.14], [0.80, 0.34]], "width": 12}), 1.6)])
    R.append(r)
    r = Row("R27b", "", bgm="none", note="留白 2 秒：定格趴桌畫面，無配樂")
    r.scene(secs=2.0, bg={"image": grab("T_3610_3668", 3617.5, "r27b"), "move": "in", "amount": 0.02})
    r.fx("notebook/roomtone", 0.0)   # 審片 12-09：留白不要數位死寂，墊約 -50 dB 底噪
    R.append(r)

    r = Row("R28", "賽後，他靠在老隊友身上哭。這是他最懷疑自己的一個系列賽。",
            bgm="somber/Touching Moments Three - Deeper",
            note="T1 選手低頭掩面（畫面沒有名字，旁白不說「這是他」）→ 定格縮成拍立得貼回筆記本；引言卡「最懷疑自己」英譯",
            source_text="無對白（轉播靜音）；引言出自 One Esports（英譯）")
    r.video("T_3610_3668", 3656, 3663)
    fr28 = grab("T_3610_3668", 3662.9, "r28")
    r.scene(w=1, bg={"card": card("r28_page", type="overlay", bg="desk", paper_page=True, items=[]), "move": "none"}, layers=[
        L(fr28, 0, "none", kf=[[0, 1.0, 0.5, 0.5, 0, 1], [0.9, 0.42, 0.30, 0.46, 4, 1]]),
        L(ov("r28_tape", {"kind": "hand", "text": "2022．11．5", "xy": [0.30, 0.78], "size": 56, "color": "ink"}), 1.0, "fade"),
        L(card("r28_q", type="quote", bg="none", text="這是我最*懷疑*自己的一個系列賽", who="Keria", tag="英譯", box=[0.70, 0.46, 0.46], size=60), 1.1, "up"),
    ])
    r.fx("notebook/roomtone", "@系列賽+0.5")   # v2 audio_check：句尾鋼琴空檔低於 -50 dB，墊底噪
    R.append(r)

    r = Row("R29", "有一個人看到這一幕，想起了別的事。2017 年世界賽決賽，Faker 被 Ruler 的法洛士大招抓到，那一波結束了系列賽，他也在台上掩面。"
                   "Faker 的父親說：看到 Keria 哭，他第一個想到的，是 2017 年的兒子；這孩子是真的很渴望。",
            note="v2：AI-13＋手寫「2017 ↔ 2022」→ 2017 世界賽決賽第 3 局 Faker 被抓的官方重播 → Faker 賽後在座位掩面（官方轉播）→ 引言卡（背景 R28 定格模糊）",
            source_text="Faker 父親於 Riot 官方紀錄片 Hall of Legends: Faker 的話（轉述，不用畫面）")
    r.scene(w=1, bg={"image": AI(13), "move": "out", "amount": 0.08}, layers=[
        L(ov("r29_h", {"kind": "hand", "text": "2017 ↔ 2022", "xy": [0.5, 0.45], "size": 120, "color": "paper"}), 0.3, "wipe", 0.6)])
    # v3：使用者指定片段 FJq9dyhTiJ0；原片 3.3 秒法洛士大招命中 Faker（ROOTED），a=0 → 命中落在旁白「法洛士」；4.75 秒擊殺訊息
    r.video("FJ_169", 0.0, 7.0, overlays=[(strip("2017"), 0),
        (ov("r29_t", {"kind": "tag", "text": "2017 世界賽決賽　第 3 局", "xy": [0.30, 0.16], "size": 48}), 0.2)])
    r.video("G17_3156_3162", 3156.4, 3161.2, overlays=[(strip("2017"), 0)])
    q29 = card("r29_q", type="quote", bg=fr28, bg_blur=18, bg_dim=0.6, text="看到 Keria 哭，我第一個想到的，\n是 2017 年的*兒子*", who="Faker 的父親",
               tag="轉述", box=[0.5, 0.48, 0.70], size=62)
    r.scene(w=1, bg={"card": q29, "move": "in", "amount": 0.04})
    r.parts[1]["split_at"] = "@2017 年世界賽"
    r.parts[2]["split_at"] = "@他也在台上"
    r.parts[3]["split_at"] = "@看到 Keria 哭"
    r.fx("whoosh", "@2017 年世界賽-0.2").fx("notebook/pen_write", "@看到 Keria 哭+0.3")
    R.append(r)

    # ── 熊博士觀點 1
    r = Row("R30", "熊博士觀點，直接講結論：2022 年這場輸，不是 T1 的結尾，是新篇章的第一頁。Faker 在 2017 年決賽輸掉，到下一次舉起世界賽獎盃，等了 6 年；"
                   "Keria 只等了 1 年。隔年他們一起舉盃，一連拿了三屆。我的推論是：那一場的懷疑，就是王朝的第一塊磚。",
            chapter="熊博士觀點 1", bgm="calm/Deliberate Thought",
            note="熊博士在左下（plush v2），右側金框觀點卡：兩條時間軸 Faker 2017→2023（6 年）、Keria 2022→2023（1 年），三個紅章 2023・2024・2025")
    r.bear("b30")
    R.append(r)

    # ── Chapter 4
    r = Row("R31", "", chapter="Ch4 王朝，缺了哪一塊？", bgm="epic/Five Armies", note="章節卡 Chapter 4（背景 AI-15 模糊）")
    r.min_len = 2.4
    chap(r, 4, "王朝，缺了哪一塊？", AI(15), "2023")
    R.append(r)

    r = Row("R32", "2023 年，T1 在首爾三比零拿下世界賽。同一年，Keria 還拿到一面亞運金牌。2024 年在倫敦，三比二。2025 年在成都，又是三比二，世界賽三連霸。",
            note="v2：2023 世界賽 T1 舉盃（官方）→ AI-14＋「亞運金牌」章 → 2024 倫敦舉盃（官方）→ 2025 決賽主堡爆炸（官方）→ 卡「三連霸」",
            source_text="事實（One Esports、Korea Times、esports.gg、Inven Global）")
    r.video("W23_642_688", 682.0, 686.6, overlays=[(strip("2023"), 0),
        (ov("r32_a23", {"kind": "anchor", "text": "2023 首爾　3–0", "xy": [0.5, 0.16], "size": 96}), "@三比零")])
    r.scene(w=1, bg={"image": AI(14), "move": "in", "amount": 0.08}, layers=[
        L(strip("2023"), 0, "none"),
        L(ov("r32_ag", {"kind": "stamp", "text": "亞運金牌", "xy": [0.5, 0.42], "size": 210, "angle": -6}), "@亞運", "stamp", 0.3)])
    r.video("W24_25166_25178", 25170.0, 25175.9, overlays=[(strip("2024"), 0),
        (ov("r32_a24", {"kind": "anchor", "text": "2024 倫敦　3–2", "xy": [0.5, 0.16], "size": 96}), "@2024+0.6")])
    r.video("W25_2606_2630", 2617.2, 2621.5, overlays=[(strip("2025"), 0),
        (ov("r32_a25", {"kind": "anchor", "text": "2025 成都　3–2", "xy": [0.5, 0.16], "size": 96}), "@2025+0.6")])
    r.scene(w=1.2, bg={"card": card("r32_c25", type="data", bg=AI(14), kicker="2023・2024・2025 世界賽", big="*三連霸*", big_size=190), "move": "in", "amount": 0.05})
    r.parts[1]["split_at"] = "@同一年"
    r.parts[2]["split_at"] = "@2024"
    r.parts[3]["split_at"] = "@2025"
    r.parts[4]["split_at"] = "@世界賽三連霸"
    r.fx("whoosh", "@同一年-0.2").fx("notebook/stamp", "@亞運+0.1").fx("whoosh", "@2024-0.2").fx("whoosh", "@2025-0.2").fx("boom", "@三連霸")
    R.append(r)

    r = Row("R33", "可是有一座獎盃，他到現在都沒拿過：MSI。2022 年在釜山，二比三。2025 年在溫哥華，又是二比三。兩次走到決賽，都輸在第五局。這座獎盃，後面還會出現。",
            note="AI-15 研究室檔案櫃三座獎盃剪影＋空位 → 數據卡「缺的那一座：MSI｜2022 釜山 2–3｜2025 溫哥華 2–3」→ v2：2025 MSI 對手奪冠彩帶（官方）→ 拍立得 2022 釜山媒體日（Flickr 52101287063）＋紅「？」",
            source_text="事實（Upcomer、Sheep Esports）")
    r.scene(w=1, bg={"image": AI(15), "move": "in", "amount": 0.12}, layers=[L(strip("2025"), 0, "none")])
    r.scene(w=1.1, bg={"card": card("r33_c", type="data", bg=AI(15), kicker="缺的那一座", big="*MSI*", big_size=170,
                                    sub="2022 釜山　2–3\n2025 溫哥華　2–3", sub_size=64), "move": "in", "amount": 0.04})
    r.video("M25_3798_3822", 3807.0, 3815.0, overlays=[(strip("2025"), 0),
        (ov("r33_a", {"kind": "anchor", "text": "2025 溫哥華　2–3", "xy": [0.5, 0.16], "size": 96}), "@又是二比三")])
    pol33 = card("r33_pol", type="polaroid", bg="desk", paper_page=True,
                 photos=[{"path": PH(52101287063), "box": [0.42, 0.5, 0.40], "ratio": 0.75, "focus": [0.3, 0.42], "caption": "2022．釜山", "angle": 3}],
                 notes=[{"kind": "hand", "text": "*？*", "xy": [0.76, 0.42], "size": 260, "color": "red"}])
    r.scene(w=0.6, bg={"card": pol33, "move": "in", "amount": 0.05})
    r.parts[1]["split_at"] = "@2022 年在釜山"
    r.parts[2]["split_at"] = "@2025 年在溫哥華"
    r.parts[3]["split_at"] = "@這座獎盃"
    r.fx("boom", "@二比三").fx("boom", "@又是二比三")
    R.append(r)

    # ── Chapter 5
    r = Row("R34", "", chapter="Ch5 可以走，為什麼留下？", bgm="calm/Inspired", note="章節卡 Chapter 5（背景 AI-16 模糊）")
    r.min_len = 2.4
    chap(r, 5, "可以走，為什麼留下？", AI(16), "2026")
    R.append(r)

    r = Row("R35", "2025 年底，世界賽三連霸之後，下路搭檔 Gumayusi 去了 HLE。T1 簽下 Peyz，Keria 有了新搭檔。",
            note="兩張拍立得並排：Keria 進場（Flickr 55637385165）、Peyz 進場（Flickr 55637172774）；鏡頭從 Keria 平移到 Peyz，中間手寫「＋」",
            source_text="事實（Inven Global）")
    r.scene(bg={"card": POL_DUO, "move": "right", "amount": 0.10}, layers=[L(strip("2026"), 0, "none")])
    R.append(r)

    r = Row("R36", "可以走的那一年，Keria 選擇留下。他的合約原本只到 2026 年 11 月。那年 4 月，T1 在仁川的主場活動放出一支影片，開頭寫著：Thank you。",
            note="AI-16 海邊大型室內場館夜景慢推；後半手寫紙條「Thank you」浮現", source_text="事實（Inven、GosuGamers）")
    r.scene(bg={"image": AI(16), "move": "in", "amount": 0.10}, layers=[
        L(strip("2026"), 0, "none"),
        L(ov("r36_c", {"kind": "tag", "text": "合約：到 2026．11", "xy": [0.5, 0.14], "size": 48}), "@合約", "fade"),
        L(ov("r36_ty", {"kind": "sticky", "text": "Thank you", "xy": [0.5, 0.52], "w": 520, "size": 92}), "@Thank", "fade", 0.6)])
    r.fx("notebook/pen_write", "@Thank")
    R.append(r)

    r = Row("R37", "看起來像告別。結果是續約三年，到 2029。從 2021 年加入算起，他要在 T1 待九個賽季。",
            note="數據卡大紅字「2029」＋小字「T1 第 9 個賽季」→ AI-16 拉遠，紙條被紅筆改成「Thank you, 2029」",
            source_text="事實（Inven Global、Inven、GosuGamers）")
    r.scene(w=1.2, bg={"card": card("r37_c", type="data", bg=AI(16), kicker="續約三年", big="*2029*", big_size=210, sub="T1 第 9 個賽季"),
                       "move": "in", "amount": 0.05})
    r.scene(w=1, bg={"image": AI(16), "move": "out", "amount": 0.10}, layers=[
        L(strip("2026"), 0, "none"),
        L(ov("r37_ty", {"kind": "sticky", "text": "Thank you, *2029*", "xy": [0.5, 0.52], "w": 640, "size": 84}), 0.1, "none")])
    r.parts[1]["split_at"] = "@從 2021"
    r.fx("boom", "@2029")
    R.append(r)

    r = Row("R38", "T1 是最好的，沒有離開的理由。他從小就覺得，一輩子待在一支隊伍的人很帥。",
            note="拍立得：Keria 官方照＋手寫引言兩行，「一輩子」紅字", source_text="本人受訪（스포츠서울，轉述）")
    r.scene(bg={"card": POL_KERIA, "move": "in", "amount": 0.06}, layers=[
        L(card("r38_q", type="quote", bg="none", text="T1 是最好的，沒有離開的理由。\n*一輩子*待在一支隊伍的人很帥。", who="Keria", tag="轉述",
               box=[0.66, 0.50, 0.56], size=56), 0.4, "up")])
    R.append(r)

    r = Row("R39", "6 月，他的 LCK 生涯助攻來到 6191 次，超過 Faker，歷史第一。8 月，他第七次入選 All-LCK 一隊，超過 Canyon，又是紀錄。選擇留下的人，把紀錄一個一個留在了 T1。",
            note="AI-17 暗場觀眾席、大螢幕空白光，紅字錨點「6,191」→ 數據卡「All-LCK 一隊 第 7 次」→ 拍立得（R38 同一張）推近",
            source_text="事實（스포츠서울、Inven Global）")
    r.scene(w=1.2, bg={"image": AI(17), "move": "in", "amount": 0.08}, layers=[
        L(strip("2026"), 0, "none"),
        L(ov("r39_a", {"kind": "anchor", "text": "6,191", "xy": [0.5, 0.36], "size": 180}), "@6191", "stamp", 0.3),
        L(ov("r39_h", {"kind": "hand", "text": "LCK 生涯助攻　歷史第一", "xy": [0.5, 0.60], "size": 70, "color": "paper"}), "@歷史第一", "wipe", 0.5)])
    r.scene(w=1, bg={"card": card("r39_c", type="data", bg=AI(17), kicker="2026 夏季", big="All-LCK 一隊\n第 *7* 次", big_size=130), "move": "in", "amount": 0.04})
    r.scene(w=0.7, bg={"card": POL_KERIA, "move": "zoomto", "amount": 0.25, "focus": [0.3, 0.45]})
    r.parts[1]["split_at"] = "@8 月"
    r.parts[2]["split_at"] = "@選擇留下"
    r.fx("ding", "@6191").fx("boom", "@第七次")
    R.append(r)

    r = Row("R40", "MSI 還是沒拿到。7 月在大田，T1 在敗部一比三輸給 G2，提前出局。世界賽、亞運都拿過了，MSI 還沒有，他真的很想拿一次。",
            note="v2：2026 MSI G2 勝利擁抱 → G2 VICTORY 3–1 握手 → T1 選手背影（KERIA 外套）走下舞台（官方轉播）；錨點、引言",
            source_text="事實（Dot Esports）；本人受訪（스포츠서울 Daum，轉述）")
    r.video("M26_3480_3542", 3485.75, 3490.0, overlays=[(strip("2026"), 0)])
    r.video("M26_3480_3542", 3500.2, 3504.2, overlays=[(strip("2026"), 0),
        (ov("r40_a", {"kind": "anchor", "text": "MSI 敗部 1–3", "xy": [0.5, 0.18], "size": 96}), "@一比三")])
    r.video("M26_3480_3542", 3530.0, 3536.3, overlays=[(strip("2026"), 0),
        (card("r40_q", type="quote", bg="none", text="世界賽、亞運都拿過了，*MSI* 還沒有，\n真的很想拿一次", who="Keria", tag="轉述",
              box=[0.30, 0.30, 0.50], size=50), "@世界賽、亞運")])
    R.append(r)

    r = Row("R41", "Keria 換了新搭檔，合不合？看一波團戰就知道。世界賽八強，T1 對 KC，第四局最後一波。先看原速。",
            bgm="epic/Volatile Reaction", note="R35 兩張拍立得 → 2026 世界賽八強 T1 vs KC 第四局最後一波原速（靜音），AIRBORNE、Peyz is legendary",
            source_text="無對白（轉播靜音）")
    r.scene(secs=4.5, bg={"card": POL_DUO, "move": "in", "amount": 0.05})
    r.video("K_17648_17664", 17652, 17661.5)
    R.append(r)

    r = Row("R42", "倒回來看。先手的是 Keria，他一進場，KC 好幾個人同時被控住。負責收割的，是 Peyz 的好運姐。",
            note="倒帶雜訊（自製，不倒放原片）→ 官方重播近景 → 開團那一格定格推近，紅圈 Keria 的英雄、箭頭指向 Peyz 的好運姐 → 繼續播",
            source_text="無對白（轉播靜音）")
    for p in R42_PARTS:
        r.add(**p)
    r.fx("notebook/rewind", 0.0).fx("boom", R42_FREEZE_AT).fx("notebook/pen_circle", R42_FREEZE_AT + 0.7)
    R.append(r)

    r = Row("R43", "這一局，Peyz 的好運姐十一殺、零死、五助攻，T1 三比一晉級四強。",
            note="賽後 T1 選手起身互碰拳、下方官方條「T1 VICTORY! 3-1」（靜音；腳本原寫推主堡，實際畫面是賽後），紅字錨點「11 / 0 / 5」", source_text="事實（Inven Global）")
    r.video("K_17822_17836", 17826, 17833.6,
            overlays=[(ov("r43_a", {"kind": "anchor", "text": "11 / 0 / 5", "xy": [0.80, 0.11], "size": 100}), 0.4)])
    r.fx("ding", 0.4).fx("whoosh", "@晉級")
    R.append(r)

    r = Row("R44", "一個開，一個收。輔助把門打開，射手走進去，這就是 Keria 和 Peyz。",
            note="兩張拍立得膠帶貼在一起，手寫「開／收」紅線連起", source_text="無（旁白觀點）")
    r.scene(bg={"card": POL_DUO, "move": "in", "amount": 0.07}, layers=[
        L(ov("r44_o", {"kind": "hand", "font": "h", "text": "開", "xy": [0.30, 0.17], "size": 120, "color": "red"}), "@一個開", "stamp", 0.3),
        L(ov("r44_s", {"kind": "hand", "font": "h", "text": "收", "xy": [0.70, 0.17], "size": 120, "color": "red"}), "@一個收", "stamp", 0.3),
        L(ov("r44_l", {"kind": "line", "pts": [[0.36, 0.17], [0.64, 0.17]], "width": 10}), "@輔助", "wipe", 0.6)])
    r.fx("notebook/stamp", "@一個開").fx("notebook/stamp", "@一個收")
    R.append(r)

    r = Row("R45", "可是四強，T1 一比三輸給 BLG，三連霸停在這裡。在世界賽的五戰三勝制裡，BLG 是第一支擊敗 T1 的 LPL 隊伍。",
            bgm="calm/Deliberate Thought", note="v2：2026 世界賽四強第 4 局片頭 → BLG 擁抱、BLG VICTORY 3–1 → 賽後數據 T1 LOSS（官方精華）；紅字錨點「四強 1–3」", source_text="事實（Inven Global）")
    r.video("S26_full", 1019.1, 1020.9, overlays=[(strip("2026"), 0)])
    r.video("S26_full", 1326.0, 1329.9, overlays=[(strip("2026"), 0),
        (ov("r45_a", {"kind": "anchor", "text": "四強 1–3", "xy": [0.5, 0.13], "size": 100}), "@一比三")])
    r.video("S26_full", 1330.5, 1337.0, overlays=[(strip("2026"), 0)])   # v3 試過推近：左右數字會被裁，不推，字幕壓 BAN 列保留
    r.fx("boom", "@一比三")
    R.append(r)

    r = Row("R46", "賽後 Keria 說：今年沒能和他一起贏，我很抱歉，那是我真的很想要的。那個人，是 Peyz。",
            note="拍立得 Peyz 四強日進場（Flickr 55640090857）＋手寫引言「很抱歉」紅字（英譯），不配音效",
            source_text="本人受訪（Strafe，英譯）")
    pol46 = card("r46_pol", type="polaroid", bg="desk", paper_page=True,
                  photos=[{"path": PH(55640090857), "box": [0.27, 0.50, 0.30], "ratio": 1.2, "focus": [0.5, 0.35], "caption": "Peyz．2026", "angle": -3}])
    r.scene(bg={"card": pol46, "move": "in", "amount": 0.05}, layers=[
        L(card("r46_q", type="quote", bg="none", text="今年沒能和他一起贏，*我很抱歉*。\n那是我真的很想要的。", who="Keria", tag="英譯",
               box=[0.68, 0.48, 0.54], size=56), 0.3, "up")])
    R.append(r)

    names27 = ["Zeus", "Oner", "Faker", "Peyz", "Keria"]
    r = Row("R47", "11 月底，T1 公布 2027 年陣容：Zeus 回來了，和 Oner、Faker、Peyz、Keria 一起。",
            note="時間軸條推進到 2027 → v2：T1 官方 Welcome Back Home 影片 Zeus 回歸畫面 → 陣容卡五張名字便條依序貼上，Zeus 紅字", source_text="事實（Strafe）")
    big_strip = card("r47_strip", type="overlay", bg="desk", items=[{"kind": "hand", "font": "h", "text": "*2027*", "xy": [0.5, 0.42], "size": 260, "color": "paper"},
                                                                    {"kind": "strip", "year": "2027"}])
    r.scene(secs=2.0, bg={"card": big_strip, "move": "none"})   # 時間軸條在最上緣，不推近免得被裁
    r.video("Z27_full", 63.0, 65.8, overlays=[(strip("2027"), 0)])
    page = card("r47_page", type="lineup", bg="desk", paper_page=True, names=[], title="")
    lay = [L(ov("r47_t", {"kind": "hand", "text": "2027　T1", "xy": [0.5, 0.20], "size": 80, "color": "ink"}), 0.0, "fade")]
    for k, nm in enumerate(names27):
        lay.append(L(card(f"r47_n{k}", type="lineup", bg="none", names=names27, red=["Zeus"], only=k), f"@{nm}", "pop"))
        r.fx("pop", f"@{nm}")
    r.scene(w=1, bg={"card": page, "move": "in", "amount": 0.03}, layers=lay)
    R.append(r)

    # ── 熊博士觀點 2＋收尾
    r = Row("R48", "熊博士觀點，一樣直接講：Keria 不用再證明自己有多強，數字已經說完了。2022 年，是 Deft 說 Keria 答應過他；2026 年，換 Keria 對 Peyz 說抱歉。"
                   "我的推論是：四年前，他是被期待的人；現在，他是想替搭檔兌現的人。那座還沒拿到的 MSI，大概就是他下一個要兌現的東西。",
            chapter="熊博士觀點 2", note="熊博士在右下，左側金框觀點卡：兩張剪報（2022 Deft、2026 Keria）＋紅箭頭＋空白勾選框「□ MSI ？」")
    r.bear("b48")
    R.append(r)
    r = Row("R49", "一句話總結：他輸掉過最痛的一場決賽，然後用三年，把它寫成了開頭。", chapter="一句話總結", bgm="warm/Dreamer",
            note="熊在右，左頁紅框「一句話總結」卡，手寫字寫出")
    r.bear("b49")
    R.append(r)
    r = Row("R50", "換你了。2027 年，Zeus 回來，T1 補得上那座 MSI 嗎？留言告訴熊博士。",
            note="熊在左，右側留言框「補得上／補不上」兩個選項")
    r.bear("b50")
    R.append(r)
    r = Row("R51", "下一本研究筆記，翻開他現在的搭檔：Peyz。", note="熊 think；筆記本闔上，封面「No.02 Peyz」（不放人像）")
    r.bear("b51")
    R.append(r)
    r = Row("R52", "", chapter="片尾", bgm="none", note="8 秒熊熊片尾（自帶音樂）")
    r.add(kind="outro", secs=8.0)
    R.append(r)
    return R


def chap(r: Row, n: int, text: str, bg: str, year: str):
    c = card(f"chap{n}", type="chapter", bg="none", num=f"Chapter {n}", text=text)
    r.scene(w=1, bg={"image": bg, "move": "in", "amount": 0.05, "blur": 12, "dim": 0.5},
            layers=[L(c, 0.05, "up", 0.4), L(strip(year), 0.2, "fade")])
    r.fx("notebook/page_flip", 0.0)


# 需要逐格確認後才填的設定（看完 peek 後更新）
MAGNIFIER_R26: dict = {}
R42_PARTS: list = []
R42_FREEZE_AT = 0.0
POL_2024 = POL_DUO = POL_KERIA = ""


def setup_assets():
    """照片拍立得與定格放大鏡（依 peek 結果）。"""
    global MAGNIFIER_R26, R42_PARTS, POL_2024, POL_DUO, POL_KERIA, R42_FREEZE_AT
    if not (WK / "picks.json").exists():
        return
    cfg = json.loads((WK / "picks.json").read_text(encoding="utf-8"))
    POL_DUO = card("pol_duo", type="polaroid", bg="desk", paper_page=True,
                   photos=[{"path": PH(55637385165), "box": [0.30, 0.50, 0.31], "ratio": 1.2, "focus": [0.45, 0.72], "caption": "Keria", "angle": -4},
                           {"path": PH(55637172774), "box": [0.70, 0.50, 0.31], "ratio": 1.2, "focus": [0.45, 0.35], "caption": "Peyz", "angle": 3}],
                   notes=[{"kind": "hand", "font": "h", "text": "＋", "xy": [0.5, 0.48], "size": 150, "color": "red"}])
    POL_KERIA = card("pol_keria", type="polaroid", bg="desk", paper_page=True,
                     photos=[{"path": PH(cfg["keria_photo"]), "box": [0.27, 0.50, 0.31], "ratio": 1.2, "focus": cfg.get("keria_focus", [0.5, 0.35]),
                              "caption": "Keria．2026", "angle": -3}])
    POL_2024 = card("pol_2024", type="polaroid", bg="desk", paper_page=True,
                    photos=[{"path": PH(cfg["photo_2024"]), "box": [0.5, 0.5, 0.48], "ratio": 0.66, "focus": cfg.get("focus_2024", [0.5, 0.45]),
                             "caption": "2024．倫敦", "angle": 2}])
    m = cfg["r26"]   # 名牌列放大鏡：把下緣選手鏡頭列裁出來放大，貼在模糊定格上
    fr = grab("T_3538_3582", m["t"], "r26")
    strip_png = CARD / "r26_strip.png"
    if (ROOT / fr).exists():
        from PIL import Image, ImageDraw
        x0, y0, x1, y1 = m["strip"]
        crop = Image.open(ROOT / fr).convert("RGBA").crop((x0, y0, x1, y1))
        sc = 1876 / crop.width
        crop = crop.resize((1876, int(crop.height * sc)), Image.LANCZOS)
        frame = Image.new("RGBA", (crop.width + 24, crop.height + 24), NC.PAPER + (255,))
        frame.alpha_composite(crop, (12, 12))
        full = NC.canvas()
        NC.place(full, frame, NC.W / 2, NC.H * 0.44, 0)
        full.save(strip_png)
    MAGNIFIER_R26 = {"bg": {"image": fr, "move": "in", "amount": 0.03, "blur": 10, "dim": 0.55},
                     "layers": [L(str(strip_png.relative_to(ROOT)).replace("\\", "/"), 0.1, "pop", 0.4)] +
                               [L(ov(f"r26_c{k}", {"kind": "circle", "box": b, "width": 10}), 0.9 + 0.5 * k, "wipe", 0.5)
                                for k, b in enumerate(m["circles"])] +
                               [L(ov("r26_h", {"kind": "hand", "text": "*重逢*", "xy": m.get("note_xy", [0.5, 0.2]), "size": 110, "color": "red"}), 1.9, "stamp", 0.3)]}
    k = cfg["r42"]   # {"t_freeze": 原片秒, "focus": [], "amount": , "circle": [...], "arrow": [[x,y],[x,y]], "keria_xy":[], "peyz_xy":[]}
    fr42 = grab("K_17732_17748", k["t_freeze"], "r42")
    R42_FREEZE_AT = 1.0 + (k["t_freeze"] - 17736)
    R42_PARTS = [
        {"kind": "scene", "secs": 1.0, "spec": {"bg": {"image": grab("K_17732_17748", 17736.0, "r42v"), "move": "none"}, "vhs": [0, 1.0]}},
        {"kind": "video", "secs": k["t_freeze"] - 17736, "src": "K_17732_17748", "a": 17736, "b": k["t_freeze"]},
        {"kind": "scene", "secs": 3.2, "spec": {"bg": {"image": fr42, "move": "zoomto", "amount": k["amount"], "focus": k["focus"]},
                                                "layers": [L(ov("r42_c", {"kind": "circle", "box": k["circle"], "width": 11}), 0.7, "wipe", 0.5),
                                                           L(ov("r42_k", {"kind": "anchor", "text": "Keria 先手", "xy": k["keria_xy"], "size": 76}), 0.9, "pop"),
                                                           L(ov("r42_ar", {"kind": "line", "pts": k["arrow"], "width": 10, "arrow": True}), 1.6, "wipe", 0.5),
                                                           L(ov("r42_p", {"kind": "anchor", "text": "Peyz 收割", "xy": k["peyz_xy"], "size": 76}), 1.9, "pop")]}},
        {"kind": "video", "secs": 17744.3 - k["t_freeze"], "src": "K_17732_17748", "a": k["t_freeze"], "b": 17744.3},
    ]


# ───────────────────────── 熊博士段（anim_bear）

def bear_specs(rowmap):
    desk = card("bear_desk", type="overlay", bg="desk", items=[])
    page = card("bear_page", type="overlay", bg="desk", paper_page=False, items=[])
    full = [0, 0, 1, 1]

    def img(path, start, how="fade", sfx=None, end=None, layer="world"):
        e = {"type": "image", "path": path, "box": full, "start": start, "in": how, "layer": layer}
        if end is not None:
            e["end"] = end
            e["out"] = "fade"
        if sfx:
            e["sfx"] = sfx
            e["sfx_volume"] = 0.55
        return e

    def scene(row, bear, elements, extra=None):
        r = rowmap[row]
        sc = {"background": "gradient", "realistic_bg": False, "say": r.say, "say_delay": 0.15, "tail": 0.6,
              "transition": "cut", "subtitles": False, "bear": bear, "elements": [img(desk, 0, "none")] + elements}
        sc.update(extra or {})
        return sc

    def kwt(row, key):   # anim_bear 的場景時間＝make_short 片段時間（都從 0.15 開始念）
        return rowmap[row].kw(key)

    out = {}
    # R03 片頭章（3.2 秒，無旁白）
    closed = card("b03_closed", type="closed", bg="none", no="No.01", subject="Keria")
    page1 = card("b03_page", type="cover", bg="none", parts=["page"])
    stamp1 = card("b03_stamp", type="cover", bg="none", parts=["stamp"])
    sc03 = {"background": "gradient", "realistic_bg": False, "duration": 3.3, "transition": "cut",
            "bear": {"plush": {"x": 0.16, "y": 0.80, "height": 0.66}, "x": 0.16, "y": 0.86, "height": 0.6,
                     "poses": [{"t": 0, "pose": "point"}, {"t": 2.2, "pose": "explain"}]},
            "elements": [img(desk, 0, "none"),
                         {"type": "image", "path": closed, "box": [0.30, 0.04, 0.68, 0.92], "start": 0, "end": 1.05, "in": "none", "out": "fade"},
                         {"type": "image", "path": page1, "box": [0.30, 0.04, 0.68, 0.92], "start": 0.9, "in": "left", "sfx": "notebook/page_flip"},
                         {"type": "image", "path": stamp1, "box": [0.30, 0.04, 0.68, 0.92], "start": 1.9, "in": "pop", "sfx": "notebook/stamp",
                          "sfx_volume": 0.8}]}
    out["b03"] = [sc03]

    # R04 開場：熊在左，右頁貼三張小圖
    pg = card("b04_page", type="overlay", bg="none", items=[])
    icons = []
    for k, (ic, key, xy) in enumerate((("crt", "一間網咖", [0.52, 0.30]), ("envelope", "一個承諾", [0.70, 0.30]),
                                       ("trophy", "一座到現在", [0.88, 0.30]))):
        icons.append({"type": "image", "path": ov(f"b04_i{k}", {"kind": "icon", "icon": ic, "xy": xy, "size": 220},
                                                  {"kind": "hand", "text": key if k < 2 else "缺的獎盃", "xy": [xy[0], xy[1] + 0.20], "size": 46, "color": "paper"}),
                      "box": full, "start": kwt("R04", key), "in": "pop", "sfx": "pop", "layer": "overlay"})
    q = ov("b04_q", {"kind": "icon", "icon": "question", "xy": [0.70, 0.68], "size": 260})
    qc = ov("b04_qc", {"kind": "circle", "box": [0.60, 0.53, 0.80, 0.83], "width": 10})
    sub = ov("b04_title", {"kind": "hand", "text": "研究對象：Keria", "xy": [0.70, 0.10], "size": 64, "color": "paper"})
    sc04 = scene("R04", {"plush": {"x": 0.22, "y": 0.80, "height": 0.80}, "x": 0.22, "y": 0.86, "height": 0.8, "enter": "none",
                         "poses": [{"t": 0, "pose": "wave"}, {"t": 2.5, "pose": "explain"}, {"t": kwt("R04", "三條線索"), "pose": "point"},
                                   {"t": kwt("R04", "還有"), "pose": "think"}]},
                 [{"type": "image", "path": sub, "box": full, "start": kwt("R04", "這本筆記"), "in": "fade", "layer": "overlay"}] + icons +
                 [{"type": "image", "path": q, "box": full, "start": kwt("R04", "有人看著"), "in": "pop", "sfx": "pop", "layer": "overlay"},
                  {"type": "image", "path": qc, "box": full, "start": kwt("R04", "2017"), "in": "wipe", "sfx": "notebook/pen_circle", "layer": "overlay"}])
    out["b04"] = [sc04]

    # R30 觀點 1：熊左下，右側金框卡
    o1 = {p: card(f"b30_{p}", type="opinion1", bg="none", head="等了多久？", parts=[p]) for p in ("frame", "faker", "keria", "s1", "s2", "s3")}
    t_st = kwt("R30", "拿了三屆")
    el = [{"type": "image", "path": o1["frame"], "box": full, "start": 0.3, "in": "fade", "layer": "overlay", "sfx": "notebook/page_flip"},
          {"type": "image", "path": o1["faker"], "box": full, "start": kwt("R30", "Faker 在"), "in": "wipe", "layer": "overlay", "sfx": "notebook/pen_write"},
          {"type": "image", "path": o1["keria"], "box": full, "start": kwt("R30", "Keria 只等了"), "in": "wipe", "layer": "overlay", "sfx": "ding"},
          {"type": "image", "path": o1["s1"], "box": full, "start": kwt("R30", "隔年"), "in": "pop", "layer": "overlay", "sfx": "notebook/stamp"},
          {"type": "image", "path": o1["s2"], "box": full, "start": t_st, "in": "pop", "layer": "overlay", "sfx": "notebook/stamp"},
          {"type": "image", "path": o1["s3"], "box": full, "start": t_st + 0.5, "in": "pop", "layer": "overlay", "sfx": "notebook/stamp"}]
    out["b30"] = [scene("R30", {"plush": {"x": 0.17, "y": 0.84, "height": 0.62}, "x": 0.17, "y": 0.9, "height": 0.6, "facing": "right",
                                "enter": "slide_left", "poses": [{"t": 0, "pose": "think"}, {"t": 8, "pose": "point"}, {"t": 18, "pose": "explain"},
                                                                 {"t": 25, "pose": "rest"}]}, el)]

    # R48 觀點 2：熊右下（翻轉），左側金框卡
    o2 = {p: card(f"b48_{p}", type="opinion2", bg="none", parts=[p]) for p in ("frame", "clip1", "clip2", "arrow", "check")}
    el = [{"type": "image", "path": o2["frame"], "box": full, "start": 0.3, "in": "fade", "layer": "overlay", "sfx": "notebook/page_flip"},
          {"type": "image", "path": o2["clip1"], "box": full, "start": kwt("R48", "2022 年"), "in": "left", "layer": "overlay", "sfx": "whoosh"},
          {"type": "image", "path": o2["clip2"], "box": full, "start": kwt("R48", "2026 年"), "in": "left", "layer": "overlay", "sfx": "whoosh"},
          {"type": "image", "path": o2["arrow"], "box": full, "start": kwt("R48", "我的推論"), "in": "wipe", "layer": "overlay", "sfx": "notebook/pen_write"},
          {"type": "image", "path": o2["check"], "box": full, "start": kwt("R48", "那座還沒"), "in": "pop", "layer": "overlay", "sfx": "ding"}]
    out["b48"] = [scene("R48", {"plush": {"x": 0.83, "y": 0.84, "height": 0.62}, "x": 0.83, "y": 0.9, "height": 0.6, "facing": "left",
                                "enter": "slide_right", "poses": [{"t": 0, "pose": "explain"}, {"t": 10, "pose": "point"}, {"t": 22, "pose": "think"}]}, el)]

    # R49 一句話總結
    sm = {p: card(f"b49_{p}", type="summary", bg="none", parts=[p], text="他輸掉過最痛的一場決賽，\n然後用三年，\n把它寫成了*開頭*。")
          for p in ("frame", "text")}
    out["b49"] = [scene("R49", {"plush": {"x": 0.78, "y": 0.82, "height": 0.70}, "x": 0.78, "y": 0.88, "height": 0.66, "facing": "left",
                                "poses": [{"t": 0, "pose": "rest"}]},
                        [{"type": "image", "path": sm["frame"], "box": full, "start": 0.1, "in": "fade", "layer": "overlay"},
                         {"type": "image", "path": sm["text"], "box": full, "start": 0.4, "in": "wipe", "layer": "overlay", "sfx": "notebook/pen_write"}])]

    # R50 提問
    cm = {p: card(f"b50_{p}", type="comment", bg="none", parts=[p], question="2027 年，Zeus 回來，\nT1 補得上那座 MSI 嗎？", options=["補得上", "補不上"])
          for p in ("frame", "opt1", "opt2")}
    out["b50"] = [scene("R50", {"plush": {"x": 0.30, "y": 0.82, "height": 0.78}, "x": 0.30, "y": 0.88, "height": 0.74,
                                "poses": [{"t": 0, "pose": "explain"}, {"t": kwt("R50", "留言"), "pose": "wave"}]},
                        [{"type": "image", "path": cm["frame"], "box": full, "start": 0.2, "in": "pop", "layer": "overlay", "sfx": "pop"},
                         {"type": "image", "path": cm["opt1"], "box": full, "start": kwt("R50", "補得上"), "in": "pop", "layer": "overlay", "sfx": "pop"},
                         {"type": "image", "path": cm["opt2"], "box": full, "start": kwt("R50", "補得上") + 0.35, "in": "pop", "layer": "overlay", "sfx": "pop"}])]

    # R51 下一本：闔書
    nb = card("b51_closed", type="closed", bg="none", no="No.02", subject="Peyz")
    out["b51"] = [scene("R51", {"plush": {"x": 0.20, "y": 0.80, "height": 0.70}, "x": 0.20, "y": 0.86, "height": 0.66, "poses": [{"t": 0, "pose": "think"}]},
                        [{"type": "image", "path": nb, "box": [0.32, 0.04, 0.66, 0.92], "start": 0.3, "in": "up", "layer": "overlay",
                          "sfx": "notebook/book_close", "sfx_volume": 0.8},
                         {"type": "image", "path": ov("b51_stamp", {"kind": "stamp", "text": "下一本", "xy": [0.80, 0.78], "size": 180, "angle": -10}),
                          "box": full, "start": kwt("R51", "Peyz"), "in": "pop", "layer": "overlay", "sfx": "notebook/stamp", "sfx_volume": 0.8}],
                        {"tail": 0.9})]
    # 熊段在 make_short 裡是靜音的：元件音效搬到 plan（anim 場景時間＝片段時間）
    for name, scs in out.items():
        row = rowmap["R" + name[1:]]
        row.sfx = [x for x in row.sfx if not x[0].startswith("_bear")]
        for e in scs[0].get("elements", []):
            if e.get("sfx"):
                row.sfx.append((e["sfx"], round(float(e.get("start", 0)) + 0.05, 2)))
    return out


def render_bears(specs, only=None):
    for name, scenes in specs.items():
        if only and name not in only:
            continue
        proj = {"title": name, "character": "plush", "voice": VOICE, "rate": RATE, "bgm": False, "loudness": None,
                "transition_sfx": False, "scenes": scenes}
        js = BEAR / f"{name}.json"
        st = BEAR / f"{name}.sig"   # 簽章另存（json 本身要給 anim_bear 讀，不能放簽章）
        sig = json.dumps([proj, PRON_HASH], sort_keys=True, ensure_ascii=False)
        mp4 = BEAR / f"{name}_16x9.mp4"
        if mp4.exists() and st.exists() and st.read_text(encoding="utf-8") == sig:
            continue
        js.write_text(json.dumps(proj, ensure_ascii=False, indent=1), encoding="utf-8")
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "anim_bear.py"), "render", str(js), "--aspect", "16:9",
                            "--out", str(mp4), "--workers", "6"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(name, r.returncode, (r.stdout + r.stderr)[-600:], flush=True)
        if r.returncode == 0:
            st.write_text(sig, encoding="utf-8")
        else:
            raise SystemExit(f"熊段 {name} 算圖失敗")


# ───────────────────────── 組合

def vcomp(name, src, a, b, overlays, keep_audio=False, push=None):
    """原片片段＋疊加 PNG（淡入）→ 本機 mp4。push=(倍率, 左右 0–1, 上下 0–1)：推近，把原片下緣圖文裁出畫面、讓字幕不壓字（v3）。"""
    out = CLIP / f"{name}.mp4"
    sig = h([src, a, b, overlays, keep_audio, [Path(ROOT / p).stat().st_mtime for p, _ in overlays]] + ([list(push)] if push else []))
    stamp = out.with_suffix(".sig")
    if out.exists() and stamp.exists() and stamp.read_text() == sig:
        return out
    base = SRCS[src][1]
    args = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a - base:.3f}", "-t", f"{b - a:.3f}", "-i", str(SRC / f"{src}.mp4")]
    pre = ""
    if push:
        z, fx_, fy_ = push
        pre = f"scale=1920:1080,crop=iw/{z}:ih/{z}:(iw-iw/{z})*{fx_}:(ih-ih/{z})*{fy_},"
    fc, last = [f"[0:v]{pre}scale=1920:1080,setsar=1,fps=30[v0]"], "v0"
    for k, (png, at) in enumerate(overlays):
        args += ["-loop", "1", "-t", f"{b - a:.3f}", "-i", str(ROOT / png)]
        fc.append(f"[{k + 1}:v]format=rgba,fade=t=in:st={at:.2f}:d=0.35:alpha=1[o{k}]")
        fc.append(f"[{last}][o{k}]overlay=0:0:shortest=1[v{k + 1}]")
        last = f"v{k + 1}"
    args += ["-filter_complex", ";".join(fc), "-map", f"[{last}]"]
    if keep_audio:
        args += ["-map", "0:a:0", "-c:a", "aac", "-b:a", "192k"]
    args += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-t", f"{b - a:.3f}", str(out)]
    subprocess.run(args, check=True)
    stamp.write_text(sig)
    return out


def build(stage="all"):
    setup_assets()
    R = rows()
    rowmap = {r.id: r for r in R}
    bears = bear_specs(rowmap)
    if stage in ("tts",):
        tot = 0
        for r in R:
            print(f"{r.id}  旁白 {r.d:5.1f}s  {r.say[:24]}")
            tot += r.d
        print("旁白合計", round(tot, 1))
        return
    draw_cards()
    if stage == "cards":
        return
    if stage in ("bears", "all"):
        render_bears(bears)
    # 熊段長度＝anim_bear 輸出長度
    from make_short import probe
    for r in R:
        for p in r.parts:
            if p["kind"] == "bear":
                p["secs"] = probe(BEAR / f"{p['name']}_16x9.mp4")["duration"]
    # split_at：這一段從某個關鍵詞開始（前一段的長度被它決定）
    for r in R:
        need = r.layout()
        splits = [(i, r.at(p["split_at"])) for i, p in enumerate(r.parts) if p.get("split_at")]
        if splits:
            fixed_t = {}
            for i, t in splits:
                fixed_t[i] = t - 0.15   # 新畫面比關鍵詞早一點點出現
            t = 0.0
            for i, p in enumerate(r.parts):
                nxt = fixed_t.get(i + 1)
                p["_t0"] = t
                if nxt is not None:
                    p["_len"] = round((nxt - t) * 30) / 30
                elif i == len(r.parts) - 1:
                    p["_len"] = round(max(need - t, 1.2) * 30) / 30
                t += p["_len"]
            r.length = t
    # 動態片段
    scenes = []
    for r in R:
        for k, p in enumerate(r.parts):
            if p["kind"] != "scene":
                continue
            spec = dict(p["spec"])
            spec["seconds"] = p["_len"]
            lay = []
            for Lr in spec.get("layers") or []:
                Lr = dict(Lr)
                Lr["at"] = max(r.at(Lr["at"]) - p["_t0"], 0.0) if isinstance(Lr["at"], str) else Lr["at"]
                if Lr.get("until") is not None:
                    Lr["until"] = r.at(Lr["until"]) - p["_t0"]
                lay.append(Lr)
            spec["layers"] = lay
            name = f"{r.id}_{k}"
            spec["name"] = name
            spec["out"] = str(CLIP / f"{name}.mp4")
            sig = h([spec, _deps(spec)])
            p["_mp4"] = spec["out"]
            st = CLIP / f"{name}.sig"
            miss = [d[0] for d in _deps(spec) if not d[1]]
            if miss and stage in ("scenes", "all"):
                print("SKIP scene", name, "缺圖", miss)
                continue
            if stage in ("scenes", "all") and not (Path(spec["out"]).exists() and st.exists() and st.read_text() == sig):
                scenes.append((spec, st, sig))
    if scenes:
        print("合成", len(scenes), "段")
        with ProcessPoolExecutor(max_workers=6) as ex:
            for (spec, st, sig), msg in zip(scenes, ex.map(NC.render_scene, [s for s, _, _ in scenes])):
                st.write_text(sig)
                print(msg, flush=True)
    write_plan(R)


def write_plan(R):
    segs, t = [], 0.0
    for r in R:
        first = True
        for k, p in enumerate(r.parts):
            seg = {"layout": "zoom", "zoom": 1.0, "transition": "cut", "mute": True}
            if p["kind"] == "scene":
                seg.update({"url": str(Path(p["_mp4"]).relative_to(ROOT)).replace("\\", "/"), "start": 0, "end": p["_len"], "credit": "熊博士自製"})
            elif p["kind"] == "bear":
                seg.update({"url": f"data/work/2026-12-09_keria/bear/{p['name']}_16x9.mp4", "start": 0, "end": round(p["secs"] - 0.02, 3),
                            "credit": "熊博士自製"})
            elif p["kind"] == "outro":
                seg.update({"url": "assets/outro/bear_outro_16x9.mp4", "start": 0, "end": 8.0, "mute": False, "credit": "熊博士自製"})
            elif p["kind"] == "video":
                url, base, cred = SRCS[p["src"]]
                pb = round(p["a"] + p.get("_len", p["b"] - p["a"]), 3)   # split_at 改過長度就跟著改出點
                ovl = [(png, max(r.at(t) - p["_t0"], 0.0) if isinstance(t, str) else t) for png, t in (p.get("overlays") or [])]
                if ovl or p.get("keep_audio") or p.get("push"):
                    mp4 = vcomp(f"{r.id}_{k}v", p["src"], p["a"], pb, ovl, p.get("keep_audio", False), p.get("push"))
                    seg.update({"url": str(mp4.relative_to(ROOT)).replace("\\", "/"), "start": 0, "end": round(pb - p["a"], 3)})
                else:
                    seg.update({"url": f"data/work/2026-12-09_keria/src/{p['src']}.mp4", "start": round(p["a"] - base, 3), "end": round(pb - base, 3)})
                seg["credit"] = cred
                seg["source_ref"] = f"{url}&t={int(p['a'])} （原片 {p['a']}–{pb} 秒）"
                if p.get("keep_audio"):
                    seg["mute"] = False
                if p.get("fx"):
                    seg["fx"] = p["fx"]
            if first:
                if r.say:
                    seg["say"] = r.say
                if r.chapter:
                    seg["chapter"] = r.chapter
                if r.bgm:
                    seg["bgm"] = r.bgm
                if r.sfx:
                    seg["sfx"] = [{"name": n, "at": round(max(r.at(a), 0.0), 2)} for n, a in r.sfx]
                seg["note"] = f"{r.id}｜{r.note}"
                seg["source_text"] = r.source_text
                first = False
            else:
                seg["note"] = f"{r.id}（續）"
            seg["_row"] = r.id
            segs.append(seg)
            t += seg["end"] - seg["start"]
    item = {
        "aspect": "16:9", "mode": "narrated", "style": "gaming", "look": "classic",
        "title": "他答應過|熊博士研究筆記 No.01", "title_seconds": 0.01,
        "url": "https://www.youtube.com/watch?v=TzsCRtzIhDE", "credit": "LoL Esports 官方（出處見說明欄）",
        "voice": VOICE, "rate": RATE, "orig_volume": 1.0, "bgm": "none", "bgm_volume": 0.9, "auto_sfx": False,
        "layout": "zoom", "zoom": 1.0, "transition": "cut", "max_seconds": 720, "loudness": -14, "sub_font": "rounded",
        "yt_title": "Deft 說：「Keria 答應過要幫我拿世界冠軍。」後來呢？｜熊博士研究筆記 No.01",
        "id": "keria-notebook-01",
        "description": DESCRIPTION,
        "hashtags": ["熊博士研究筆記", "Keria", "T1", "英雄聯盟", "LCK", "Worlds", "Peyz", "Deft"],
        "facts": FACTS,
        "segments": segs,
    }
    PLAN.write_text(json.dumps([item], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"plan → {PLAN}  片段 {len(segs)}  估計長度 {t:.1f}s ({int(t // 60)}:{t % 60:04.1f})")


FACTS = [
    ["Keria 本名 Ryu Min-seok", "https://x.com/T1LoL/status/1328895706887688193", "official"],
    ["Keria 釜山人、「釜山火拳」玩笑", "https://gall.dcinside.com/dailyesports/11374", "report"],
    ["4 歲被奶奶暫放網咖、哥哥給他看 MadLife 精華影片、去 T1 的感受、2022 春季奪冠的話（本人原話）", "https://www.youtube.com/watch?v=-dyK1IYdbMo", "official"],
    ["2019 年 12 月和 Pyosik 一起由練習生升上 DragonX 一軍", "https://dotesports.com/league-of-legends/news/dragonx-promotes-two-trainee-players-to-its-main-roster", "report"],
    ["2020 DRX 陣容 Doran、Pyosik、Chovy、Deft、Keria", "https://www.espn.ph/esports/story/_/id/28226535/chovy-doran-help-round-dragonx-roster", "report"],
    ["2020 春季 All-LCK 一隊、新人獎；春季季後賽第二輪 DRX 1–3 T1；世界賽八強 0–3 DWG；11/18 T1 官宣", "https://www.invenglobal.com/articles/12748/official-t1-acquires-keria", "report"],
    ["Esports Awards 2020 年度 PC 新人", "https://deadline.com/2020/11/2020-esports-awards-honors-riot-games-team-secret-michal-nisha-jankowski-1234620028/", "report"],
    ["11/16 DRX 宣布合意解約", "https://x.com/DRXGlobal/status/1328517614369341440", "official"],
    ["2022 春季 18–0、決賽 3–1 奪冠", "https://www.invenglobal.com/articles/16886/t1-defeat-geng-3-1-and-becomes-2022-lck-spring-champions-will-represent-the-lck-at-msi-2022", "report"],
    ["LCK 史上第一位輔助 MVP", "https://dotesports.com/league-of-legends/news/keria-makes-lck-history-first-support-crowned-korean-mvp", "report"],
    ["2022 MSI 決賽在釜山，T1 2–3 RNG，RNG 因防疫遠端比賽", "https://upcomer.com/rng-defeat-t1-to-win-msi-2022", "report"],
    ["2022 夏季決賽 0–3", "https://invenglobal.com/articles/17784/curse-finally-broken-geng-finally-captures-their-first-lck-championship-victory-since-samsung-blue-era", "report"],
    ["Deft：Keria 答應過要幫我拿世界冠軍、是他兌現承諾的時候了", "https://www.invenglobal.com/articles/18018/drx-deft-keria-once-promised-me-that-hell-help-me-win-worlds-its-time-for-him-to-keep-his-promise", "report"],
    ["2022/11/5 舊金山大通中心決賽 DRX 3–2 T1", "https://www.koreatimes.co.kr/amp/sports/20221106/koreas-drx-crowned-league-of-legends-world-champions", "report"],
    ["Keria：最懷疑自己的一個系列賽、賽後靠在老隊友身上哭", "https://www.oneesports.gg/league-of-legends/t1-keria-doubt-worlds-2022/", "report"],
    ["2017 世界賽決賽 Faker 被 Ruler 法洛士大招抓到", "https://www.redbull.com/int-en/lol-worlds-2017-mvp", "report"],
    ["Faker 父親：看到 Keria 哭想到 2017 年的兒子（Hall of Legends: Faker 紀錄片）", "https://www.youtube.com/watch?v=xdfVomq3lAc", "official"],
    ["2023 世界賽首爾 3–0；亞運金牌", "https://www.oneesports.gg/league-of-legends/t1-worlds-2023-champion/", "report"],
    ["2023 亞運金牌", "https://www.koreatimes.co.kr/amp/sports/20230929/korea-wins-gold-in-league-of-legends-competition-faker-tops-podium", "report"],
    ["2024 世界賽倫敦 3–2", "https://www.oneesports.gg/league-of-legends/faker-worlds-2024-final-mvp/", "report"],
    ["2025 MSI 溫哥華 2–3", "https://www.sheepesports.com/en/all/articles/lol-gen-g-are-the-2025-msi-champions/en", "report"],
    ["2025 世界賽成都 3–2 三連霸", "https://www.invenglobal.com/articles/19880/t1-makes-esports-history-with-third-straight-lol-worlds-championship-win", "report"],
    ["Gumayusi 去 HLE、T1 簽 Peyz", "https://www.invenglobal.com/datalab/articles/19914/t1-signs-former-geng-ad-carry-peyz-as-kerias-new-bot-lane-partner", "report"],
    ["合約原到 2026/11、4 月仁川主場活動影片 Thank you、續約到 2029", "https://www.invenglobal.com/articles/21320/keria-signs-3-year-extension-with-t1-staying-through-2029", "report"],
    ["T1 是最好的、一輩子待一隊很帥；LCK 生涯助攻 6,191 超過 Faker", "https://www.sportsseoul.com/news/read/1612810", "report"],
    ["第 7 次 All-LCK 一隊超過 Canyon", "https://www.invenglobal.com/articles/25233/msi-champions-hanwha-life-esports-put-entire-starting-roster-on-all-lck-teams", "report"],
    ["2026 MSI 大田敗部 1–3 G2 出局", "https://dotesports.com/league-of-legends/news/g2-esports-eliminate-t1-from-msi-2026-ending-legendary-international-top-four-streak", "report"],
    ["MSI 還沒拿過，很想拿一次（本人）", "https://v.daum.net/v/20260705104835925", "report"],
    ["2026 世界賽八強 T1 3–1 KC，Peyz 好運姐 11-0-5", "https://www.invenglobal.com/articles/28298/impregnable-peyz-keria-duo-t1-beats-kc-3-1-to-face-blg-in-semifinals", "report"],
    ["2026 世界賽四強 T1 1–3 BLG", "https://www.invenglobal.com/articles/28331/t1-stopped-short-of-3-peat-end-of-a-three-year-red-dynasty", "report"],
    ["Keria 賽後：今年沒能和他一起贏，很抱歉", "https://www.strafe.com/news/read/t1-keria-reflects-on-worlds-2026-exit-interview/", "report"],
    ["2027 陣容 Zeus 回歸", "https://www.strafe.com/news/read/t1-officially-announces-zeus-return-for-2027-lck-season/", "report"],
]


DESCRIPTION = """他答應過，要幫老搭檔拿下世界冠軍——後來那座獎盃，是在對面拿到的。
熊博士研究筆記 No.01：Keria。從釜山、網咖、DRX 新人年，到 2022 年最痛的決賽、T1 王朝，以及選擇留下的那一年。
旁白與熊博士觀點為本頻道自行撰寫；觀點段是我們的推論，會明說是推論。選手原話一律為轉述或英譯，出處如下。

【影片素材】（畫面上不打來源，全部列在這裡；轉播與官方影片全程靜音）
・2022 世界賽決賽 DRX vs T1（LoL Esports 官方 VOD）https://www.youtube.com/watch?v=TzsCRtzIhDE
・2026 世界賽八強 T1 vs KC（LoL Esports 官方轉播）https://www.youtube.com/watch?v=3bjMhxxyc-4
・2020 LCK 春季季後賽 T1 vs DRX 精華（LCK 官方）https://www.youtube.com/watch?v=QsHEsYUYa6E
・Esports Awards 2020 PC Rookie of the Year（Esports Awards）https://www.youtube.com/watch?v=V3RGFtD2DFQ
・Case Files: Keria, The Genius Monster（LCK 官方紀錄片）：釜山空拍、童年照片、DRX 時期、2022 春季 18–0 與冠軍、受訪畫面 https://www.youtube.com/watch?v=-dyK1IYdbMo
・2017 世界賽決賽第 3 局 Ruler 法洛士大招抓到 Faker（YouTube Shorts，頻道 LoL Esports Moments，非 Riot 官方頻道；畫面為官方轉播）https://www.youtube.com/shorts/FJq9dyhTiJ0
・2017 世界賽決賽 SSG vs SKT 第 3 局賽後 Faker 在座位（LoL Esports）https://www.youtube.com/watch?v=REFARlys_6A
・2020 世界賽八強 DWG vs DRX（LoL Esports 官方）https://www.youtube.com/watch?v=CTxK2tDyWkU
・2022 MSI 決賽 RNG vs T1 頒獎（LoL Esports VODs and Highlights）https://www.youtube.com/watch?v=Ptk_SEOqjps
・2023 世界賽決賽 WBG vs T1 精華（LoL Esports 官方）https://www.youtube.com/watch?v=g3NcF5Uv-w4
・2024 世界賽決賽 BLG vs T1 頒獎（LoL Esports 官方 VOD）https://www.youtube.com/watch?v=jWjrdz-lLdU
・2025 MSI 決賽 GEN vs T1（LoL Esports 官方）https://www.youtube.com/watch?v=TQiYG-tKakY
・2025 世界賽決賽 KT vs T1（LoL Esports 官方）https://www.youtube.com/watch?v=AXp6hL8MuDE
・2026 MSI 敗部 G2 vs T1（LoL Esports 官方）https://www.youtube.com/watch?v=8y6Stw9O8J8
・2026 世界賽四強 T1 vs BLG 精華（LoL Esports 官方）https://www.youtube.com/watch?v=LgiefI3GNbw
・Welcome Back Home, Zeus（T1 官方）https://www.youtube.com/watch?v=gfVF1LRvluY

【照片】LoL Esports Photos（Riot Games），All Rights Reserved
・2022 MSI 釜山決賽媒體日（Colin Young-Wolff/Riot Games）https://www.flickr.com/photos/lolesports/52101496459/ 、https://www.flickr.com/photos/lolesports/52101287063/
・2024 世界賽決賽，倫敦（Adela Sznajder/Riot Games）https://www.flickr.com/photos/lolesports/54111819428/
・2026 世界賽八強、四強（Colin Young-Wolff/Riot Games）https://www.flickr.com/photos/lolesports/55637385165/ 、https://www.flickr.com/photos/lolesports/55637172774/ 、https://www.flickr.com/photos/lolesports/55640090857/

【本人與相關人士的話（旁白轉述／字卡翻譯）】
・Keria 官方人物訪談（LoL Esports）：網咖、MadLife、去 T1 的感受、2022 春季的話 https://www.youtube.com/watch?v=-dyK1IYdbMo
・Hall of Legends: Faker（Riot Games）：只引用 Faker 父親的話，不使用畫面 https://www.youtube.com/watch?v=xdfVomq3lAc
・Inven Global：Deft「Keria 答應過要幫我拿世界冠軍」https://www.invenglobal.com/articles/18018/drx-deft-keria-once-promised-me-that-hell-help-me-win-worlds-its-time-for-him-to-keep-his-promise
・One Esports：Keria「最懷疑自己的系列賽」https://www.oneesports.gg/league-of-legends/t1-keria-doubt-worlds-2022/
・Daily Esports（轉貼）「釜山火拳」https://gall.dcinside.com/dailyesports/11374
・스포츠서울：T1 是最好的、助攻 6,191 https://www.sportsseoul.com/news/read/1612810
・스포츠서울（Daum）：MSI 還沒拿過 https://v.daum.net/v/20260705104835925
・Strafe：2026 世界賽出局受訪 https://www.strafe.com/news/read/t1-keria-reflects-on-worlds-2026-exit-interview/

【事實出處】
・本名：T1 官宣 https://x.com/T1LoL/status/1328895706887688193
・練習生升一軍：Dot Esports https://dotesports.com/league-of-legends/news/dragonx-promotes-two-trainee-players-to-its-main-roster
・2020 DRX 陣容：ESPN https://www.espn.ph/esports/story/_/id/28226535/chovy-doran-help-round-dragonx-roster
・2020 新人獎、All-LCK、世界賽八強、轉 T1：Inven Global https://www.invenglobal.com/articles/12748/official-t1-acquires-keria
・Esports Awards 2020：Deadline https://deadline.com/2020/11/2020-esports-awards-honors-riot-games-team-secret-michal-nisha-jankowski-1234620028/
・DRX 解約：https://x.com/DRXGlobal/status/1328517614369341440 ；One Esports https://www.oneesports.gg/lol/drx-release-chovy-deft-doran-and-keria/
・2022 春季 18–0 與冠軍：Inven Global https://www.invenglobal.com/articles/16886/t1-defeat-geng-3-1-and-becomes-2022-lck-spring-champions-will-represent-the-lck-at-msi-2022
・第一位輔助 MVP：Dot Esports https://dotesports.com/league-of-legends/news/keria-makes-lck-history-first-support-crowned-korean-mvp
・2022 MSI 釜山：Upcomer https://upcomer.com/rng-defeat-t1-to-win-msi-2022 ；Yahoo https://news.yahoo.com/league-of-legends-rng-win-third-straight-msi-title-t1-132031008.html
・2022 夏季決賽：Inven Global https://invenglobal.com/articles/17784/curse-finally-broken-geng-finally-captures-their-first-lck-championship-victory-since-samsung-blue-era
・2022 世界賽決賽：Korea Times https://www.koreatimes.co.kr/amp/sports/20221106/koreas-drx-crowned-league-of-legends-world-champions
・2017 世界賽決賽：Red Bull https://www.redbull.com/int-en/lol-worlds-2017-mvp ；GosuGamers https://gosugamers.net/lol/news/45599-worlds-samsung-stuns-skt-wins-3-0
・2023 世界賽：One Esports https://www.oneesports.gg/league-of-legends/t1-worlds-2023-champion/ ；2023 亞運：Korea Times https://www.koreatimes.co.kr/amp/sports/20230929/korea-wins-gold-in-league-of-legends-competition-faker-tops-podium
・2024 世界賽：One Esports https://www.oneesports.gg/league-of-legends/faker-worlds-2024-final-mvp/
・2025 MSI：Sheep Esports https://www.sheepesports.com/en/all/articles/lol-gen-g-are-the-2025-msi-champions/en
・2025 世界賽三連霸：esports.gg https://cache.esports.gg/news/league-of-legends/kt-t1-worlds-2025-grand-final ；Inven Global https://www.invenglobal.com/articles/19880/t1-makes-esports-history-with-third-straight-lol-worlds-championship-win
・Peyz 加入：Inven Global https://www.invenglobal.com/datalab/articles/19914/t1-signs-former-geng-ad-carry-peyz-as-kerias-new-bot-lane-partner
・續約到 2029：Inven Global https://www.invenglobal.com/articles/21320/keria-signs-3-year-extension-with-t1-staying-through-2029 ；Inven https://www.inven.co.kr/webzine/news/?news=316053 ；GosuGamers https://www.gosugamers.net/lol/news/78340-keria-signs-new-contract-with-t1-through-2029
・第 7 次 All-LCK 一隊：Inven Global https://www.invenglobal.com/articles/25233/msi-champions-hanwha-life-esports-put-entire-starting-roster-on-all-lck-teams
・2026 MSI 出局：Dot Esports https://dotesports.com/league-of-legends/news/g2-esports-eliminate-t1-from-msi-2026-ending-legendary-international-top-four-streak
・2026 世界賽八強與 11-0-5：Inven Global https://www.invenglobal.com/articles/28298/impregnable-peyz-keria-duo-t1-beats-kc-3-1-to-face-blg-in-semifinals
・2026 世界賽四強：Inven Global https://www.invenglobal.com/articles/28331/t1-stopped-short-of-3-peat-end-of-a-three-year-red-dynasty
・2027 陣容：Strafe https://www.strafe.com/news/read/t1-officially-announces-zeus-return-for-2027-lck-season/

【配樂】Kevin MacLeod (incompetech.com)，Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
・Lightless Dawn、Inspired、Dreamer、Wallpaper、Deliberate Thought、Heroic Age、Crossing the Chasm、Touching Moments Three - Deeper、Five Armies、Volatile Reaction；片尾 Happy Bee

【其他】
・部分場景為 AI 生成影像（FLUX.1-schnell），不是真實照片，也沒有畫出任何選手。
・熊博士動畫、研究手帳卡片、時間軸、音效為本頻道自製（音效為程式合成）。
・旁白為 AI 語音合成（講稿自行撰寫）。
・"熊博士研究筆記 No.01 Keria" was created under Riot Games' "Legal Jibber Jabber" policy using assets owned by Riot Games. Riot Games does not endorse or sponsor this project."""


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "all")
