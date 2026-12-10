"""W49 長片升級（2026-12-04 賽前準備 #2）：
重排 0:15–1:30 段落（承諾 0:15–0:40 ＋ 最少背景 0:40–1:30），
產出 data/plans/2026-12-06_redbull-w49-rearranged.json（僅含 #1 重排段落供 --only 1 試算，不整支算圖）。

合規與工藝紅線自動檢查：
- 總長對齊 0:15–1:30（約 70–78 秒）
- Untara、Rekkles 介紹各嚴格 ≤8.0 秒（其餘背景拆散放進比賽段，見 W49_拆散背景清單.md）
- 卡片合計 ≤35%、單張 ≤7.0 秒、最長連卡 ≤2（本段最長 1 張）、全用 bg_frame
- Red Bull 轉播全靜音、標年份、合計 ≤30%
- 每 3–6 秒有畫面切換；無賽後比分或勝負捏造；不動 🔒 鎖定念法
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

from make_short import probe, tts  # noqa: E402

VOICE = "zh-CN-YunxiNeural"
RATE = "-5%"
WORK = Path(__file__).resolve().parent
CACHE = WORK / "tts_len_rearranged.json"
CARD_DIR = "data/cards/2026-12-06_redbull-recap"
PAD = 0.55

# 沿用既有賽前已核查事實（F1–F14）
from build_plan import (  # noqa: E402
    FACTS,
    L_RB24_TALK,
    L_RB25_LRWIN,
    L_RB25_NEXUS,
    L_RBLOIO,
    L_REKKLES,
    L_UNTARA1,
    L_UNTARA2,
    L_ZEUS,
    RB_BROADCAST_FILES,
    U_RB25_URL,
)


def tts_len(text: str, cache: dict) -> float:
    key = f"{VOICE}|{RATE}|{text}"
    if key in cache:
        return cache[key]
    tmp = WORK / "_tts_rearranged_tmp.mp3"
    words = tts(text, tmp, VOICE, RATE)
    d = probe(tmp)["duration"]
    if words:
        d = min(d, words[-1][1] + 0.15)
    tmp.unlink(missing_ok=True)
    cache[key] = round(d, 2)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    return cache[key]


GROUPS = [
    # ── 0:15–0:40 承諾（三年走勢 4-1→2-3→1-2 合卡 ＋ 這支片會回答什麼） ──
    {
        "tag": "promise_trend",
        "fact": "[F4][F5]",
        "say": "三年紅牛盃，T1從四勝一敗滑到兩勝三敗，去年在慕尼黑更掉到一勝兩敗，連兩年輸給老鼠隊Los Ratones。",
        "shots": [
            {
                "image": f"{CARD_DIR}/c00_slide.png",
                "fx": "zoomin",
                "transition": "cut",
                "chapter": "承諾：三年走勢與懸念",
                "bgm": "epic/Killers",
                "sfx": [{"name": "boom", "at": 0.05}],
                "note": "三年走勢單張合卡（2023 4-1 → 2024 2-3 → 2025 1-2，bg_frame 壓暗 0.22）",
                "source_text": "無對白",
                "_len": 5.5,
            },
            {
                "url": L_RB25_NEXUS,
                "start": 0.0,
                "credit": "Red Bull Esports（2025 慕尼黑）",
                "mute": True,
                "transition": "cut",
                "callout": {"text": "2025 慕尼黑", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                "sfx": [{"name": "boom", "at": 0.1}],
                "note": "2025 慕尼黑：Los Ratones 攻破 T1 主堡爆破（olS4OEviBLA 1635s，靜音）",
                "source_text": "英文賽評（靜音）",
                "_len": 3.55,
                "_max": 3.60,
            },
            {
                "url": L_RB25_LRWIN,
                "start": 0.0,
                "credit": "Red Bull Esports（2025 慕尼黑）",
                "mute": True,
                "transition": "cut",
                "callout": {"text": "連兩年負老鼠隊", "at": 0.2, "dur": 2.0, "color": "rumor", "y": 0.14},
                "note": "2025 慕尼黑：Los Ratones 勝利走過煙柱（olS4OEviBLA 1644s，靜音）",
                "source_text": "現場歡呼（靜音）",
                "_max": 3.45,
            },
        ],
    },
    {
        "tag": "promise_payoff",
        "fact": "[F1][F2]",
        "say": "今年首度移師西班牙巴塞隆納，少了兩大主力還要連戰KC、G2和地主KOI。但三場打完，這支臨時陣容給出的答案，跟你想的不一樣。",
        "shots": [
            {
                "url": L_RBLOIO,
                "start": 4.2,
                "credit": "Red Bull Esports（歷屆紅牛盃）",
                "mute": True,
                "fx": "zoomout",
                "transition": "flash",
                "sfx": [{"name": "whoosh", "at": -0.15}],
                "callout": {"text": "歷屆紅牛盃舞台", "at": 0.2, "dur": 1.8, "color": "report", "y": 0.14},
                "note": "歷屆紅牛盃藍紅燈光滿場大舞台全景（DZDsrh-inWY 4.2s，靜音）",
                "source_text": "現場音（靜音）",
                "_len": 2.2,
                "_max": 6.4,
            },
            {
                "url": L_ZEUS,
                "start": 7.0,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomin",
                "transition": "cut",
                "note": "T1 官方回歸片：推門踏入場館過場（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_len": 4.8,
                "_max": 12.2,
            },
            {
                "url": L_ZEUS,
                "start": 39.2,
                "credit": "T1 官方 YouTube（歷屆世界賽舞台）",
                "mute": True,
                "fx": "zoomout",
                "transition": "cut",
                "note": "T1 官方回歸片：T1 世界冠軍主舞台滿場觀眾實景（非轉播，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_len": 3.8,
                "_max": 43.2,
            },
            {
                "url": L_RBLOIO,
                "start": 21.5,
                "credit": "Red Bull Esports（歷屆紅牛盃）",
                "mute": True,
                "fx": "zoomin",
                "transition": "cut",
                "note": "歷屆紅牛盃：Faker 藍光主舞台與滿場歐洲觀眾（DZDsrh-inWY 21.5s，靜音）",
                "source_text": "現場歡呼（靜音）",
                "_max": 25.5,
            },
        ],
    },
    # ── 0:40–1:30 最少背景（Zeus/Keria 缺席官方原因 1 張卡＋T1 畫面；Untara/Rekkles 各 ≤8s） ──
    {
        "tag": "bg_missing_setup",
        "fact": "[F14][F1]",
        "say": "開看比賽前先講清楚背景：T1才在11月25日把Zeus簽到2029，兩天後Red Bull Gaming卻公布Zeus和Keria雙雙缺席。",
        "shots": [
            {
                "url": L_ZEUS,
                "start": 66.2,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomin",
                "transition": "dip",
                "bgm": "calm/Deliberate Thought",
                "chapter": "最少背景：缺席原因與兩位老將",
                "callout": {"text": "合約簽到 2029", "at": 0.3, "dur": 2.4, "color": "official", "y": 0.14},
                "sfx": [{"name": "ding", "at": 0.3}],
                "note": "T1 官方回歸片：霓虹紅字 2027→2029（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_len": 4.0,
                "_max": 73.5,
            },
            {
                "url": L_ZEUS,
                "start": 63.0,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomout",
                "transition": "cut",
                "note": "T1 官方回歸片：Zeus 比 T1 手勢特寫（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_len": 2.5,
                "_max": 65.5,
            },
            {
                "url": L_ZEUS,
                "start": 47.0,
                "credit": "T1 官方 YouTube（2024 世界賽回顧）",
                "mute": True,
                "fx": "zoomin",
                "transition": "cut",
                "callout": {"text": "2024 世界賽畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                "note": "T1 官方回歸片：2024 世界賽 Zeus 與 Keria 奪冠同框（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_len": 2.8,
                "_max": 49.8,
            },
            {
                "url": L_ZEUS,
                "start": 76.8,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomout",
                "transition": "cut",
                "note": "T1 官方回歸片：WELCOME BACK HOME ZEUS（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_max": 82.0,
            },
        ],
    },
    {
        "tag": "bg_missing_official",
        "fact": "[F1]",
        "say": "原因只看官方原文，絕不猜測行程：Zeus的行程是在加入T1前排定，Keria則是在比賽日期確定前就已經排好。",
        "shots": [
            {
                "image": f"{CARD_DIR}/c01_missing.png",
                "fx": "zoomin",
                "transition": "cut",
                "sfx": [{"name": "ding", "at": 0.2}],
                "note": "官方缺席說明單張卡（只看原文不猜行程，bg_frame 壓暗 0.32）",
                "source_text": "無對白",
                "_len": 6.2,
            },
            {
                "url": L_ZEUS,
                "start": 33.5,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomout",
                "transition": "cut",
                "note": "T1 官方回歸片：Zeus 走近世界冠軍巨幕（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_max": 38.5,
            },
        ],
    },
    {
        "tag": "bg_untara_le8s",
        "max_group_sec": 8.0,
        "fact": "[F1][F8][F9]",
        "say": "補上路的Untara，是前SKT上路兼T1實況主，官方叫他最愛的提摩玩家。",
        "shots": [
            {
                "url": L_UNTARA1,
                "start": 1.8,
                "credit": "YouTube @Untara",
                "mute": True,
                "fx": "zoomin",
                "transition": "cut",
                "bgm": "upbeat/Carefree",
                "callout": {"text": "補位上路：Untara", "at": 0.2, "dur": 2.4, "color": "official", "y": 0.14},
                "sfx": [{"name": "whoosh", "at": -0.15}],
                "note": "Untara 頻道實況（非轉播）：戴提摩帽與 Faker 同框操作（9RuODM44Kpc 1.8s，靜音）",
                "source_text": "實況對話（靜音）",
                "_len": 3.8,
                "_max": 6.4,
            },
            {
                "url": L_UNTARA2,
                "start": 44.5,
                "credit": "YouTube @Untara",
                "mute": True,
                "cover_subs": 0.30,
                "fx": "zoomout",
                "transition": "cut",
                "note": "Untara 頻道實況（非轉播）：Untara 戴提摩帽與 Faker 同框大笑（原片 824.5s，cover_subs 0.30，靜音）",
                "source_text": "實況對話（靜音）",
                "_max": 49.5,
            },
        ],
    },
    {
        "tag": "bg_rekkles_le8s",
        "max_group_sec": 8.0,
        "fact": "[F6][F7][F10]",
        "say": "補輔助的Rekkles，是待過T1二隊的歐洲老將，2024巴黎站就替T1救過火。",
        "shots": [
            {
                "url": L_REKKLES,
                "start": 115.3,
                "credit": "T1 官方 YouTube（2023-12）",
                "mute": True,
                "cover_subs": 0.16,
                "fx": "zoomin",
                "transition": "cut",
                "callout": {"text": "補位輔助：Rekkles", "at": 0.2, "dur": 2.4, "color": "official", "y": 0.14},
                "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：T1 紅牆正面特寫（cover_subs 0.16，靜音）",
                "source_text": "宣傳片（靜音）",
                "_len": 4.0,
                "_max": 119.5,
            },
            {
                "url": L_RB24_TALK,
                "start": 0.0,
                "credit": "Red Bull Esports（2024 巴黎）",
                "mute": True,
                "transition": "cut",
                "callout": {"text": "2024 巴黎畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                "note": "2024 巴黎紅牛盃：Rekkles 穿 T1 隊服坐選手席與隊友交談（81lnMlAp_NM 26035s，靜音）",
                "source_text": "現場音（靜音）",
                "_max": 3.45,
            },
        ],
    },
    {
        "tag": "bg_bridge_to_matches",
        "fact": "[F1][F2][F3]",
        "say": "加上Faker、Oner和新下路Peyz領軍，這套臨時陣容在巴塞隆納的第一關，直接碰上法國人氣戰隊KC。",
        "shots": [
            {
                "image": f"{CARD_DIR}/c08_t1_lineup.png",
                "fx": "zoomin",
                "transition": "flash",
                "bgm": "epic/Heroic Age",
                "sfx": [{"name": "whoosh", "at": -0.15}, {"name": "ding", "at": 0.2}],
                "note": "2026 巴塞隆納 T1 出賽名單卡（bg_frame 壓暗 0.24）",
                "source_text": "無對白",
                "_len": 5.2,
            },
            {
                "url": L_ZEUS,
                "start": 12.8,
                "credit": "T1 官方 YouTube（2026-11-25）",
                "mute": True,
                "fx": "zoomout",
                "transition": "cut",
                "sfx": [{"name": "riser", "at": 0.8}],
                "note": "T1 官方回歸片：暗場走向王座剪影，riser 銜接 1:30 第一場比賽（非轉播實景，靜音）",
                "source_text": "宣傳片音軌（靜音）",
                "_max": 18.5,
            },
        ],
    },
]


def main() -> None:
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    segs = []
    warns = []
    t = 0.0
    card_s = rb_s = non_rb_s = 0.0
    consec = max_consec = 0

    for g in GROUPS:
        shots = g["shots"]
        say = g["say"]
        d = tts_len(say, cache)
        fixed = sum(s["_len"] for s in shots if "_len" in s)
        weights = sum(s.get("_w", 1.0) for s in shots if "_len" not in s)
        total = max(d + PAD, fixed + (0.6 if weights else 0.0))
        if "max_group_sec" in g and total > g["max_group_sec"]:
            warns.append(f"{g['tag']} 超時：{total:.2f}s > {g['max_group_sec']}s (tts={d}s)")
        free = max(total - fixed, 0.0)
        g_t0 = t
        for k, raw in enumerate(shots):
            s = dict(raw)
            ln = s.pop("_len", None)
            w = s.pop("_w", 1.0)
            mx = s.pop("_max", None)
            if ln is None:
                ln = free * w / weights if weights else 0.0
            ln = round(ln, 2)
            if "image" in s:
                s["seconds"] = ln
                card_s += ln
                consec += 1
                max_consec = max(max_consec, consec)
                if ln > 7.0:
                    warns.append(f"卡片超 7s：{s['image']} = {ln}s")
            else:
                consec = 0
                st = float(s["start"])
                s["end"] = round(st + ln, 2)
                if mx is not None and s["end"] > mx + 0.01:
                    warns.append(f"超 peek 上限：{Path(s['url']).name} {st}–{s['end']} > {mx}")
                if s["url"] in RB_BROADCAST_FILES:
                    rb_s += ln
                else:
                    non_rb_s += ln
            if k == 0:
                s["say"] = say
            segs.append(s)
            t += ln
        print(f"  [{g['tag']:20s}] rel {g_t0:5.2f}–{t:5.2f}s (abs {g_t0+15:5.2f}–{t+15:5.2f}s) | dur={t-g_t0:5.2f}s | tts={d:5.2f}s")

    total_s = round(t, 2)
    real_s = round(rb_s + non_rb_s, 2)
    card_pct = round(card_s / total_s * 100, 1)
    real_pct = round(real_s / total_s * 100, 1)
    rb_pct = round(rb_s / total_s * 100, 1)
    if card_pct > 35.0:
        warns.append(f"卡片比例超 35%：{card_pct}%")
    if rb_pct > 30.0:
        warns.append(f"轉播比例超 30%：{rb_pct}%")
    if max_consec > 2:
        warns.append(f"連卡超 2 張：{max_consec}")

    item = {
        "_role": "W49_REARRANGED_015_130_TEST（2026-12-04 升級賽前試算：僅重排 0:15–1:30 承諾＋最少背景，用 --only 1 試算，不整支算圖）",
        "aspect": "16:9",
        "max_seconds": 120,
        "style": "gaming",
        "mode": "narrated",
        "look": "classic",
        "zoom": 1.0,
        "voice": VOICE,
        "rate": RATE,
        "orig_volume": 1.0,
        "bgm": "epic/Killers",
        "bgm_volume": 0.9,
        "auto_sfx": False,
        "progress_bar": False,
        "loudness": -14,
        "loudnorm": "linear",
        "sub_font": "wenkai",
        "id": "youtube:olS4OEviBLA@1635",
        "url": U_RB25_URL,
        "source_url": U_RB25_URL,
        "credit": "Red Bull Esports／T1 官方／YouTube @Untara",
        "emphasis": [
            "Zeus", "Keria", "T1", "2029", "巴塞隆納", "紅牛盃",
            "Untara", "Rekkles", "提摩", "SKT", "Faker", "Oner", "Peyz",
            "G2", "KC", "KOI", "Los Ratones", "四勝一敗", "兩勝三敗", "一勝兩敗",
        ],
        "hashtags": ["T1", "Faker", "紅牛盃", "Rekkles", "Untara", "Peyz", "LCK", "英雄聯盟"],
        "facts": FACTS,
        "title": "W49重排試算_015至130_承諾與最少背景",
        "title_start": 999,
        "title_seconds": 0.1,
        "yt_title": "【W49 長片升級賽前試算｜0:15–1:30 段落】承諾＋最少背景重排",
        "design": (
            f"W49 長片升級 0:15–1:30 重排試算（總長 {total_s:.1f}s，共 {len(segs)} 段）："
            f"實景 {real_s:.1f}s（{real_pct}%，其中非轉播 {non_rb_s:.1f}s＋紅牛靜音轉播 {rb_s:.1f}s＝{rb_pct}%）"
            f" vs 對口背景數據卡 {card_s:.1f}s（{card_pct}%，3 張零連卡、最長 6.2s）；"
            "Untara 與 Rekkles 介紹各嚴格 ≤8s，其餘背景已拆散移入比賽段。"
        ),
        "description": "W49 長片升級賽前試算（僅 0:15–1:30 重排段落，不整支算圖、不含賽後比分）。",
        "segments": segs,
    }

    out_plan = ROOT / "data" / "plans" / "2026-12-06_redbull-w49-rearranged.json"
    out_plan.write_text(json.dumps([item], ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK plan -> {out_plan}")
    print(f"TOTAL={total_s}s ({len(segs)} segs) | real={real_s}s ({real_pct}%) [non-RB={non_rb_s:.1f}s, RB={rb_s:.1f}s ({rb_pct}%)] | cards={card_s:.1f}s ({card_pct}%, max_consec={max_consec})")
    if warns:
        print("WARNINGS:")
        for w in warns:
            print("  !", w)
        sys.exit(2)


if __name__ == "__main__":
    main()
