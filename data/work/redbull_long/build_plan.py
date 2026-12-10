"""W49 紅牛盃長片（v3 畫面重做版）：
產生 data/plans/2026-12-06_redbull-recap-long.json（#1 賽前段落試算版、#2 完整長片含賽後占位骨架）
與四欄分鏡腳本 data/work/redbull_long/腳本_賽前已知與賽後待補.md。

依領導者 2026-12-02 晚驗收 5 點修改：
1. 數據卡全部改用 bg_frame 對口背景（零黑底簡報感）
2. 全片（含跨段／跨章）卡片不連續超過 2 張，每張卡間穿插 3–6 秒實景
3. 合併重複卡，全片每張數據卡只出現 1 次（零重複）
4. 套用更新後詞典（Hans Sama／Rekkles／Los Ratones／Leaguepedia），重測 TTS 長度並先跑 say_check
5. 實景比例 ≥45%、Red Bull 官方轉播 ≤30%，並自動統計輸出「卡片 vs 實景」秒數比例。

用法（專案根目錄）：
  .venv\\Scripts\\python.exe data\\work\\redbull_long\\build_plan.py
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
CACHE = WORK / "tts_len.json"
CARD_DIR = "data/cards/2026-12-06_redbull-recap"
PAD = 0.65  # 每句旁白後留白（秒）

# ── 已核查事實清單（F1–F14，全附網址與分級；依領導者核准 #2 不寫場館名） ──
FACTS = [
    {
        "id": "F1",
        "level": "official",
        "text": "Red Bull Gaming 2026-11-27 官方 X 公布 2026 紅牛盃 T1 名單：Untara、Oner、Faker、Peyz、Rekkles；Zeus（加入 T1 前排定）、Keria（比賽日期確定前排定）因個人行程缺席；稱 Untara 為「our favorite Teemo player enters the top lane」，貼文標明 Barcelona, 05.12.2026（12/02 實測 HTTP 200＋oEmbed 原文核對）",
        "url": "https://x.com/redbullgaming/status/2126257247974039763",
    },
    {
        "id": "F2",
        "level": "report",
        "text": "2026 Red Bull League of Its Own 將於 2026-12-05 在西班牙巴塞隆納舉行（不寫場館名，因 Red Bull 活動頁回 403 且 Leaguepedia 無場館名），參賽隊伍含 T1、G2 Esports、Karmine Corp（KC）、Movistar KOI（12/02 Leaguepedia cargo API＋F1 官方 X 雙核）",
        "url": "https://lol.fandom.com/wiki/2026_Red_Bull_League_of_Its_Own",
    },
    {
        "id": "F3",
        "level": "report",
        "text": "Leaguepedia 2026 紅牛盃條目（TournamentPlayers 已核）列 T1 名單：Untara（上）、Oner（野）、Faker（中）、Peyz（下）、Rekkles（輔）",
        "url": "https://lol.fandom.com/wiki/2026_Red_Bull_League_of_Its_Own",
    },
    {
        "id": "F4",
        "level": "report",
        "text": "Leaguepedia MatchSchedule 歷屆 T1 紅牛盃戰績：2023 柏林 4 勝 1 敗（勝 BIG、NNO、KC、Heretics，負 G2）；2024 巴黎 2 勝 3 敗（勝 G2、KC，負 NNO、Gentle Mates、Los Ratones）；2025 慕尼黑 1 勝 2 敗（勝 NNO，負 G2、Los Ratones），連兩年敗給老鼠隊 Los Ratones",
        "url": "https://lol.fandom.com/wiki/2025_Red_Bull_League_of_Its_Own",
    },
    {
        "id": "F5",
        "level": "official",
        "text": "Red Bull Esports 官方 YouTube 2025-11-29《The Rats vs The World Champions｜Los Ratones vs T1》（2025 慕尼黑官方轉播精華）",
        "url": "https://www.youtube.com/watch?v=olS4OEviBLA",
    },
    {
        "id": "F6",
        "level": "official",
        "text": "Red Bull Esports 官方 YouTube 2024-12-15 巴黎 Accor Arena 紅牛盃全場直播 VOD（含 Rekkles 進場與 T1 出賽）",
        "url": "https://www.youtube.com/watch?v=81lnMlAp_NM",
    },
    {
        "id": "F7",
        "level": "report",
        "text": "Leaguepedia 2024 紅牛盃條目記載 Untara 與 Rekkles 均列於 T1 名單（該屆含換位玩法；11-28 抽格已確認 2024 T1 vs G2 場上 Rekkles 打希維爾下路、Faker 打巴德輔助）",
        "url": "https://lol.fandom.com/wiki/2024_Red_Bull_League_of_Its_Own",
    },
    {
        "id": "F8",
        "level": "report",
        "text": "Untara 履歷：2017-05 至 2018-11 效力 SKT 上路；2021-08 至 2022-06 任 T1 Rookies 教練；2023-12 起以實況主身分加入 T1",
        "url": "https://lol.fandom.com/wiki/Untara",
    },
    {
        "id": "F9",
        "level": "official",
        "text": "Untara 本人頻道常態上傳提摩影片，例〈페이커 상대로 \"지면 티모 접음\"〉（公開 146 萬觀看）",
        "url": "https://www.youtube.com/watch?v=9RuODM44Kpc",
    },
    {
        "id": "F10",
        "level": "official",
        "text": "T1 官方 YouTube 2023-12 發布〈Welcome, Rekkles〉，Rekkles 以輔助身分加入 T1 Esports Academy",
        "url": "https://www.youtube.com/watch?v=aHQkoccinj0",
    },
    {
        "id": "F11",
        "level": "report",
        "text": "據外媒報導，Rekkles 2024 世界賽列入 T1 一軍替補（未上場），2024 年 11 月離開 T1 Academy",
        "url": "https://cache.esports.gg/news/league-of-legends/t1-rekkles-worlds-2024",
    },
    {
        "id": "F11b",
        "level": "report",
        "text": "Rekkles 2024-11 離開 T1 Academy 報導",
        "url": "https://www.esports.net/news/lol/rekkles-leaving-t1-ahead-of-2025-season",
    },
    {
        "id": "F12",
        "level": "official",
        "text": "G2 約 2026-11-28 公布紅牛盃名單時僅寫 Caps 與 Hans Sama，其餘三格只寫位置未寫名字（Red Bull Gaming 官方 X 轉推；12/02 實測 HTTP 200＋oEmbed，且 Leaguepedia 2026 TournamentPlayers 亦只列 G2 Caps、Hans Sama 兩人）",
        "url": "https://x.com/redbullgaming/status/2126677851218837669",
    },
    {
        "id": "F13",
        "level": "report",
        "text": "Leaguepedia 賽事紀錄（cargo TournamentPlayers）：Rekkles 2021 年 LEC 春夏季效力 G2 打下路，同年 Caps 亦在 G2，兩人曾為隊友",
        "url": "https://lol.fandom.com/api.php?action=cargoquery&format=json&tables=TournamentPlayers&fields=Link,Team,OverviewPage,Role&where=Link%3D%27Rekkles%27%20AND%20Team%3D%27G2%20Esports%27",
    },
    {
        "id": "F14",
        "level": "official",
        "text": "T1 於 2026-11-25 官方 YouTube 官宣 Zeus 回歸（合約 2027–2029 三年），2027 正式陣容 Zeus、Oner、Faker、Peyz、Keria",
        "url": "https://www.youtube.com/watch?v=gfVF1LRvluY",
    },
]

# ── 本機快取素材（皆自官方 YouTube 下載並逐格 peek 確認；說明欄附全部官方原網址） ──
# 非轉播官方／實況主素材（中風險）
L_ZEUS = "data/cache/kr_20261127/t1_zeus_home.mp4"          # https://www.youtube.com/watch?v=gfVF1LRvluY
L_REKKLES = "data/cache/redbull_long/welcome_rekkles.mp4"   # https://www.youtube.com/watch?v=aHQkoccinj0
L_UNTARA1 = "data/cache/redbull_long/untara_0_60.mp4"       # https://www.youtube.com/watch?v=9RuODM44Kpc (0-60s)
L_UNTARA2 = "data/cache/redbull_long/untara_780_830.mp4"    # https://www.youtube.com/watch?v=9RuODM44Kpc (780-830s)

# Red Bull 官方轉播素材（高風險；全靜音、標年份、合計嚴控 ≤30%）
L_RBLOIO = "data/cache/kr_20261127/redbull_loio.mp4"        # https://www.youtube.com/watch?v=DZDsrh-inWY
L_RB25_NEXUS = "data/cache/redbull_long/rb25_nexus.mkv"     # olS4OEviBLA 1635.0–1638.65
L_RB25_OPEN = "data/cache/redbull_long/rb25_stage_open.mkv" # olS4OEviBLA 0.5–4.5
L_RB25_VSLR = "data/cache/redbull_long/rb25_vs_lr.mkv"      # olS4OEviBLA 21.5–23.6
L_RB25_LRWIN = "data/cache/redbull_long/rb25_lr_win.mkv"    # olS4OEviBLA 1644.0–1647.5
L_RB25_FIST = "data/cache/redbull_long/rb25_fistbump.mkv"   # olS4OEviBLA 1654.0–1656.96
L_RB24_STAGE = "data/cache/redbull_long/rb24_stage_rekkles.mkv"  # 81lnMlAp_NM 25991.0–25994.2
L_RB24_ROSTER = "data/cache/redbull_long/rb24_t1_roster.mkv"     # 81lnMlAp_NM 26018.0–26022.4
L_RB24_TALK = "data/cache/redbull_long/rb24_rekkles_talk.mkv"    # 81lnMlAp_NM 26035.0–26038.5
L_RB24_DESK = "data/cache/redbull_long/rb24_rekkles_desk.mkv"    # 81lnMlAp_NM 26050.5–26053.5
L_RB24_G2 = "data/cache/redbull_long/rb24_g2_closeup.mkv"        # 81lnMlAp_NM 26105.0–26108.4
L_RB24_CROWD = "data/cache/redbull_long/rb24_faker_crowd.mkv"    # 81lnMlAp_NM 26009.8–26013.08

RB_BROADCAST_FILES = {
    L_RBLOIO, L_RB25_NEXUS, L_RB25_OPEN, L_RB25_VSLR, L_RB25_LRWIN, L_RB25_FIST,
    L_RB24_STAGE, L_RB24_ROSTER, L_RB24_TALK, L_RB24_DESK, L_RB24_G2, L_RB24_CROWD,
}
NON_RB_REAL_FILES = {L_ZEUS, L_REKKLES, L_UNTARA1, L_UNTARA2}

# 原創動畫與固定片尾
U_INTRO = "data/anim/redbull_long_intro_16x9.mp4"
U_OUTRO = "assets/outro/bear_outro_16x9.mp4"
U_RB25_URL = "https://www.youtube.com/watch?v=olS4OEviBLA"


def tts_len(text: str, cache: dict) -> float:
    key = f"{VOICE}|{RATE}|{text}"
    if key in cache:
        return cache[key]
    tmp = WORK / "_tts_tmp.mp3"
    words = tts(text, tmp, VOICE, RATE)
    d = probe(tmp)["duration"]
    if words:
        d = min(d, words[-1][1] + 0.15)
    tmp.unlink(missing_ok=True)
    cache[key] = round(d, 2)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    return cache[key]


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


# ── 賽前已知段落分鏡定義（v3：全部對口背景卡、零重複卡、絕不連超 2 卡、實景 ≥45%） ──
PREMATCH_CHAPTERS = [
    {
        "name": "開頭鉤子（賽前骨架＋賽後補 8s）",
        "chapter": "開頭",
        "target": 30,
        "status": "賽前骨架（首段 3.8s 占位卡於 12/05 賽後替換為巴塞隆納現場 8s 畫面）",
        "groups": [
            {
                "fact": "[F14][F1][F2]",
                "say": "剛把Zeus簽到2029，卻少了Zeus和Keria。這支T1在西班牙巴塞隆納，到底打成什麼樣？",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/p00_hook_tbd.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "chapter": "開頭",
                        "bgm": "epic/Killers",
                        "sfx": [{"name": "boom", "at": 0.05}],
                        "note": "【賽後替換占位】紅牛舞台背景卡；12/05 賽後換巴塞隆納現場高潮（靜音轉播 ≤8s）",
                        "source_text": "無對白",
                        "_status": "TBD_REPLACE_POSTMATCH_HOOK_8S",
                        "_len": 3.8,
                        "_cue": "boom 0.05s；【賽後替換】",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 66.2,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "合約簽到 2029", "at": 0.4, "dur": 2.4, "color": "official", "y": 0.16},
                        "sfx": [{"name": "ding", "at": 0.4}],
                        "note": "T1 官方回歸片：霓虹紅字 2027 → 2028 → 2029（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 73.5,
                        "_cue": "綠標「合約簽到 2029」＋ding",
                    },
                ],
            },
            {
                "fact": "[F4][F5]",
                "say": "三年紅牛盃，T1從四勝一敗滑到兩勝三敗，去年在慕尼黑更只拿到一勝兩敗，連兩年輸給老鼠隊Los Ratones。",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c00_slide.png",
                        "fx": "zoomin",
                        "transition": "flash",
                        "sfx": [{"name": "whoosh", "at": -0.15}, {"name": "ding", "at": 0.2}],
                        "note": "開頭三年走勢合併卡（2023 4-1 → 2024 2-3 → 2025 1-2，墊慕尼黑舞台背景）",
                        "source_text": "無對白",
                        "_len": 5.5,
                        "_cue": "白閃 #1＋whoosh＋ding",
                    },
                    {
                        "url": L_RB25_NEXUS,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2025 慕尼黑）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2025 慕尼黑", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "sfx": [{"name": "boom", "at": 0.1}],
                        "note": "2025 慕尼黑紅牛盃：Los Ratones 攻破 T1 主堡爆破瞬間（olS4OEviBLA 1635s，靜音）",
                        "source_text": "英文賽評（靜音）",
                        "_len": 3.55,
                        "_max": 3.60,
                        "_cue": "黃標「2025 慕尼黑」＋boom",
                    },
                    {
                        "url": L_RBLOIO,
                        "start": 4.2,
                        "credit": "Red Bull Esports（歷屆紅牛盃）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "歷屆紅牛盃：藍紅燈光滿場大舞台全景（DZDsrh-inWY 4.2s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_max": 6.4,
                        "_cue": "紅牛大舞台收鉤子",
                    },
                ],
            },
            {
                "fact": "[F1][F2]",
                "say": "",
                "shots": [
                    {
                        "url": U_INTRO,
                        "start": 0.0,
                        "end": 12.47,
                        "volume": 0.7,
                        "credit": "熊博士（頻道原創動畫）",
                        "transition": "cut",
                        "note": "熊博士三問串場動畫 data/anim/redbull_long_intro_16x9.mp4（實測 12.47s）",
                        "source_text": "我是熊博士。今天只拆三個問題：剛簽回Zeus，為什麼兩大主力都不打？補位的兩人是誰？巴塞隆納三場硬仗又打成什麼樣？",
                        "_len": 12.47,
                        "_orig": "（熊博士動畫口白）我是熊博士。今天只拆三個問題……",
                        "_cue": "原創串場動畫（保留原聲）",
                    }
                ],
            },
        ],
    },
    {
        "name": "第 1 段：剛簽回 Zeus，為什麼他跟 Keria 都不打紅牛盃？",
        "chapter": "為何 Zeus、Keria 缺席？",
        "target": 90,
        "status": "賽前已知完整段",
        "groups": [
            {
                "fact": "",
                "say": "",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/ch1.png",
                        "fx": "zoomin",
                        "transition": "dip",
                        "bgm": "calm/Deliberate Thought",
                        "chapter": "為何 Zeus、Keria 缺席？",
                        "sfx": [{"name": "whoosh", "at": 0.0}],
                        "note": "章名卡：第 1 章 剛簽回 Zeus，為何缺席？（墊 T1 世界冠軍巨幕背景）",
                        "source_text": "無對白",
                        "_len": 2.2,
                        "_cue": "黑場淡入＋切配樂 Deliberate Thought",
                    }
                ],
            },
            {
                "fact": "[F14][F1]",
                "say": "T1才在11月25日官宣Zeus回歸，合約一簽就是三年到2029。沒想到兩天後，Red Bull Gaming在11月27日公布巴塞隆納紅牛盃名單，Zeus和Keria雙雙缺席。",
                "shots": [
                    {
                        "url": L_ZEUS,
                        "start": 57.6,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方回歸片：紅 T1 標誌→Zeus 白色隊服背影（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_len": 2.25,
                        "_max": 59.85,
                        "_cue": "硬切接官宣畫面",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 63.0,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方回歸片：Zeus 比 T1 手勢特寫（避開 62s 閃白，實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_len": 2.5,
                        "_max": 65.5,
                        "_cue": "硬切特寫",
                    },
                    {
                        "image": f"{CARD_DIR}/c01b_roster_diff.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "ding", "at": 0.2}],
                        "note": "數據卡：48 小時內的反轉（11/25 回歸→11/27 缺席名單，墊 Zeus 手勢背景）",
                        "source_text": "無對白",
                        "_len": 5.2,
                        "_cue": "ding 0.2s；時間差對照卡",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 47.0,
                        "credit": "T1 官方 YouTube（2024 世界賽回顧）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "2024 世界賽畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "note": "T1 官方回歸片：2024 世界賽 Zeus 與 Keria 同框奪冠慶祝（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_len": 2.8,
                        "_max": 49.8,
                        "_cue": "Zeus×Keria 同框實景",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 76.8,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方回歸片：WELCOME BACK HOME ZEUS（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 82.0,
                        "_cue": "官宣大字收句",
                    },
                ],
            },
            {
                "fact": "[F1]",
                "say": "原因我們只看官方原文，絕不猜測行程內容：Zeus的個人行程是在加入T1前就排好的；Keria的行程，則是在比賽日期確定前就已經排定。",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c01_missing.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "數據卡（合併唯一張）：Zeus、Keria 缺席官方說明（只看原文不猜行程，墊 Zeus×Keria 背景）",
                        "source_text": "無對白",
                        "_len": 6.4,
                        "_cue": "唯一一張缺席官方原文卡",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 33.5,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方回歸片：Zeus 戴冠軍戒手按王座→走近世界冠軍巨幕（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 37.8,
                        "_cue": "實景過場",
                    },
                    {
                        "url": L_RB24_STAGE,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2024 巴黎畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "note": "2024 巴黎紅牛盃：T1 選手登台坐上選手席（81lnMlAp_NM 25991s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_len": 3.1,
                        "_max": 3.15,
                        "_cue": "黃標「2024 巴黎畫面」",
                    },
                ],
            },
            {
                "fact": "[F4]",
                "say": "而在少掉兩大主力之前，其實很多觀眾對T1打紅牛盃有個刻板印象，以為他們每年都在翻車。但打開Leaguepedia的對戰紀錄，事實並非如此。",
                "shots": [
                    {
                        "url": L_RB25_OPEN,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2025 慕尼黑）",
                        "mute": True,
                        "transition": "cut",
                        "bgm": "epic/Heroic Age",
                        "callout": {"text": "2025 慕尼黑畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "sfx": [{"name": "riser", "at": 1.0}],
                        "note": "2025 慕尼黑紅牛盃：T1 五人站上主舞台開場畫面（olS4OEviBLA 0.5s，靜音）",
                        "source_text": "開場音樂（靜音）",
                        "_len": 3.9,
                        "_max": 3.95,
                        "_cue": "切配樂 Heroic Age＋riser",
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
                        "_max": 43.2,
                        "_cue": "實景破題",
                    },
                    {
                        "image": f"{CARD_DIR}/c02_2023.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "ding", "at": 0.2}],
                        "note": "數據卡（合併唯一張）：2023 柏林 4 勝 1 敗，不是每年都翻車（墊 T1 名單舞台背景）",
                        "source_text": "無對白",
                        "_len": 6.4,
                        "_cue": "ding 0.2s；2023 戰績卡",
                    },
                ],
            },
            {
                "fact": "[F4]",
                "say": "2023年柏林首屆，T1其實打出四勝一敗，連贏BIG、NNO、KC和Heretics，只輸給G2。真正開始往下掉，是2024年巴黎站。",
                "shots": [
                    {
                        "url": L_ZEUS,
                        "start": 19.0,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方回歸片：聚光燈下紅黑王座轉折氛圍（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_len": 5.0,
                        "_max": 24.0,
                        "_cue": "實景轉折氛圍",
                    },
                    {
                        "url": L_RB24_ROSTER,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2024 巴黎", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "note": "2024 巴黎紅牛盃：官方 T1 名單圖（81lnMlAp_NM 26018s，靜音）",
                        "source_text": "賽評音（靜音）",
                        "_len": 4.3,
                        "_max": 4.35,
                        "_cue": "黃標「2024 巴黎」",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 27.5,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方回歸片：暗場王座特寫鋪陳轉折（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 32.5,
                        "_cue": "純實景收句，銜接三年下滑卡",
                    },
                ],
            },
            {
                "fact": "[F4][F5]",
                "say": "那一年T1雖然贏了G2和KC，卻拿了兩勝三敗，還首度栽在老鼠隊Los Ratones手裡。到了2025慕尼黑，更掉到一勝兩敗，連續兩年敗給老鼠隊。",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c03_3yr_trend.png",
                        "fx": "zoomin",
                        "transition": "flash",
                        "sfx": [{"name": "whoosh", "at": -0.15}, {"name": "boom", "at": 0.1}],
                        "note": "數據卡（合併唯一張）：2024 轉折到 2025 連兩年敗給老鼠隊（墊慕尼黑煙柱背景）",
                        "source_text": "無對白",
                        "_len": 5.8,
                        "_cue": "白閃 #2＋whoosh＋boom",
                    },
                    {
                        "url": L_RB25_VSLR,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2025 慕尼黑）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2025 慕尼黑", "at": 0.15, "dur": 1.8, "color": "report", "y": 0.14},
                        "note": "2025 慕尼黑紅牛盃：T1 VS LR 藍光對戰圖（olS4OEviBLA 21.5s，靜音）",
                        "source_text": "轉播音效（靜音）",
                        "_len": 2.02,
                        "_max": 2.05,
                        "_cue": "硬切接 T1 VS LR 圖卡",
                    },
                    {
                        "url": L_RB25_LRWIN,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2025 慕尼黑）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "連兩年負老鼠隊", "at": 0.2, "dur": 2.4, "color": "rumor", "y": 0.14},
                        "note": "2025 慕尼黑：Los Ratones 獲勝走過舞台煙柱（olS4OEviBLA 1644s，靜音）",
                        "source_text": "現場歡呼（靜音）",
                        "_len": 3.42,
                        "_max": 3.45,
                        "_cue": "紅標「連兩年負老鼠隊」",
                    },
                    {
                        "url": L_RB25_FIST,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2025 慕尼黑）",
                        "mute": True,
                        "transition": "cut",
                        "note": "2025 慕尼黑：賽後雙方碰拳致意（olS4OEviBLA 1654s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_len": 2.88,
                        "_max": 2.90,
                        "_cue": "賽後碰拳收段",
                    },
                ],
            },
            {
                "fact": "[F1][F2]",
                "say": "今年12月5日，紅牛盃首度移師西班牙巴塞隆納。背著三年下滑的壓力，T1單日連戰KC、G2和地主Movistar KOI，卻得靠兩張老面孔臨時救火。",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c04_2026_matchups.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "ding", "at": 0.2}],
                        "note": "數據卡（合併唯一張）：2026 巴塞隆納紅牛盃賽程與三強（KC／G2／KOI，墊紅牛大舞台背景）",
                        "source_text": "無對白",
                        "_len": 5.8,
                        "_cue": "ding 0.2s；巴塞隆納賽程卡",
                    },
                    {
                        "url": L_RBLOIO,
                        "start": 21.5,
                        "credit": "Red Bull Esports（歷屆紅牛盃）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "歷屆紅牛盃舞台", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "note": "歷屆紅牛盃：Faker 藍光主舞台與滿場歐洲觀眾（DZDsrh-inWY 21.5s，靜音）",
                        "source_text": "現場歡呼（靜音）",
                        "_len": 4.0,
                        "_max": 25.5,
                        "_cue": "黃標「歷屆紅牛盃舞台」",
                    },
                    {
                        "url": L_UNTARA1,
                        "start": 45.6,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "Faker T1 實況特寫（9RuODM44Kpc 45.6–47.7s，實景非轉播，靜音）",
                        "source_text": "實況音（靜音）",
                        "_len": 2.1,
                        "_max": 47.75,
                        "_cue": "Faker 實景特寫",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 7.0,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方回歸片：推門踏入場館過場（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 12.2,
                        "_cue": "推門實景收第 1 章",
                    },
                ],
            },
        ],
    },
    {
        "name": "第 2 段：補位的 Untara 和 Rekkles 是誰？藏了哪些情懷與恩怨？",
        "chapter": "Untara 與 Rekkles 是誰？",
        "target": 105,
        "status": "賽前已知完整段",
        "groups": [
            {
                "fact": "",
                "say": "",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/ch2.png",
                        "fx": "zoomin",
                        "transition": "dip",
                        "bgm": "upbeat/Carefree",
                        "chapter": "Untara 與 Rekkles 是誰？",
                        "sfx": [{"name": "whoosh", "at": 0.0}],
                        "note": "章名卡：第 2 章 Untara 與 Rekkles 是誰？（墊 2024 巴黎 T1 選手席背景）",
                        "source_text": "無對白",
                        "_len": 2.2,
                        "_cue": "黑場淡入＋切配樂 Carefree",
                    }
                ],
            },
            {
                "fact": "[F1][F8][F9]",
                "say": "先看補上路的Untara。Red Bull Gaming官方貼文形容他，是我們最愛的提摩玩家。很多人現在從實況認識他，但據Leaguepedia紀錄，他和T1的淵源其實很深。",
                "shots": [
                    {
                        "url": L_UNTARA1,
                        "start": 1.8,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "官方稱：最愛的提摩玩家", "at": 0.3, "dur": 2.6, "color": "official", "y": 0.14},
                        "sfx": [{"name": "ding", "at": 0.3}],
                        "note": "Untara 頻道實況（非轉播）：戴提摩帽與 Faker 同框操作（9RuODM44Kpc 1.8s，靜音）",
                        "source_text": "實況對話（靜音）",
                        "_len": 4.5,
                        "_max": 6.4,
                        "_cue": "綠標＋ding（非轉播實景）",
                    },
                    {
                        "url": L_UNTARA2,
                        "start": 40.0,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "cover_subs": 0.30,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "Untara 頻道實況（非轉播）：Untara 戴提摩帽與 Faker 大臉同框笑談（原片 820s，cover_subs 0.30 完整霧化下方聊天室，靜音）",
                        "source_text": "實況對話（靜音）",
                        "_max": 43.9,
                        "_cue": "Untara×Faker 同框實景",
                    },
                    {
                        "image": f"{CARD_DIR}/c05_untara.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "數據卡（合併唯一張）：Untara 的 T1 淵源與提摩招牌（墊 Untara×Faker 同框背景）",
                        "source_text": "無對白",
                        "_len": 6.6,
                        "_cue": "唯一一張 Untara 合併卡",
                    },
                ],
            },
            {
                "fact": "[F8][F9]",
                "say": "他從2017到2018年效力過SKT上路，2021到2022年當過T1 Rookies教練，2023年底再以實況主身分回到T1，頻道裡和Faker單挑提摩的影片，更是破了百萬觀看。",
                "shots": [
                    {
                        "url": L_UNTARA2,
                        "start": 0.5,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "Untara 頻道實況（非轉播）：提摩上路實戰畫面（原片 780.5s，無韓文大字，靜音）",
                        "source_text": "實況對話（靜音）",
                        "_len": 5.2,
                        "_max": 5.8,
                        "_cue": "純實景（無重複卡）",
                    },
                    {
                        "url": L_UNTARA2,
                        "start": 14.0,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "Untara 頻道實況（非轉播）：提摩與 Faker 對線實戰（原片 794s，靜音）",
                        "source_text": "實況對話（靜音）",
                        "_len": 5.5,
                        "_max": 19.6,
                        "_cue": "硬切接對線畫面",
                    },
                    {
                        "url": L_UNTARA2,
                        "start": 44.5,
                        "credit": "YouTube @Untara",
                        "mute": True,
                        "cover_subs": 0.30,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "單挑破 146 萬觀看", "at": 0.2, "dur": 2.4, "color": "official", "y": 0.08},
                        "note": "Untara 頻道實況（非轉播）：Untara 戴提摩帽與 Faker 同框大笑（原片 824.5s，cover_subs 0.30 完整霧化下方聊天室，靜音）",
                        "source_text": "實況對話（靜音）",
                        "_max": 49.5,
                        "_cue": "綠標「單挑破 146 萬觀看」",
                    },
                ],
            },
            {
                "fact": "[F10][F11][F11b]",
                "say": "另一位補位輔助Rekkles，則是歐洲傳奇老將。2023年12月，T1官方釋出歡迎影片，他轉型輔助加入T1二隊；據外媒報導，2024世界賽他還列名一軍替補，雖未上場，但同年11月才離開二隊。",
                "shots": [
                    {
                        "url": L_REKKLES,
                        "start": 44.0,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "cover_subs": 0.16,
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "whoosh", "at": -0.15}],
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：Rekkles 走進首爾 T1 紅色總部大樓（cover_subs 0.16，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_len": 4.9,
                        "_max": 49.0,
                        "_cue": "whoosh＋首爾 T1 總部實景",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 100.2,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：訓練室與二隊隊友互動（無字幕，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_len": 3.5,
                        "_max": 103.8,
                        "_cue": "訓練室實景",
                    },
                    {
                        "image": f"{CARD_DIR}/c06_rekkles.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "ding", "at": 0.2}],
                        "note": "數據卡（合併唯一張）：Rekkles 的 T1 淵源（二隊／2024 替補／離隊，墊 T1 紅牆正面照背景）",
                        "source_text": "無對白",
                        "_len": 6.4,
                        "_cue": "ding 0.2s；唯一一張 Rekkles 淵源卡",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 115.3,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "cover_subs": 0.16,
                        "fx": "zoomout",
                        "transition": "cut",
                        "callout": {"text": "2023-12 加入 T1 二隊", "at": 0.2, "dur": 2.4, "color": "official", "y": 0.14},
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：T1 紅牆正面鏡頭（cover_subs 0.16，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_max": 120.2,
                        "_cue": "綠標＋Rekkles 正面實景",
                    },
                ],
            },
            {
                "fact": "[F6][F7]",
                "say": "其實2024巴黎紅牛盃，Untara和Rekkles都已經披過T1戰袍。不過當年有換位玩法，對G2那場其實是Rekkles打希維爾下路、Faker打巴德輔助；這一次，Rekkles正式列在輔助位。",
                "shots": [
                    {
                        "url": L_RB24_TALK,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2024 巴黎同台出賽", "at": 0.2, "dur": 2.4, "color": "report", "y": 0.14},
                        "note": "2024 巴黎紅牛盃：Rekkles 穿 T1 隊服坐選手席與隊友交談（81lnMlAp_NM 26035s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_len": 3.4,
                        "_max": 3.45,
                        "_cue": "黃標「2024 巴黎同台出賽」",
                    },
                    {
                        "url": L_RB24_DESK,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "note": "2024 巴黎紅牛盃：Rekkles 戴耳機在 T1 比賽席備戰（81lnMlAp_NM 26050.5s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_len": 2.9,
                        "_max": 2.95,
                        "_cue": "硬切接備戰畫面",
                    },
                    {
                        "image": f"{CARD_DIR}/c06b_2024_swap.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "數據卡：事實釐清 2024 巴黎換位玩法（希維爾／巴德台灣官方中文名，墊 Rekkles 巴黎背景）",
                        "source_text": "無對白",
                        "_len": 6.4,
                        "_cue": "換位事實釐清卡",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 68.0,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：T1 二隊訓練室實景（無字幕，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_len": 2.8,
                        "_max": 71.2,
                        "_cue": "訓練室實景",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 107.8,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：Rekkles 在 T1 訓練室座位（無字幕，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_max": 111.5,
                        "_cue": "實景收句",
                    },
                ],
            },
            {
                "fact": "[F12][F13]",
                "say": "更有意思的是對手G2。G2賽前名單只寫了Caps和Hans Sama，另外三格只標位置、完全沒寫名字，我們也不亂猜；光看已確定的Caps，他和Rekkles在2021年正是G2隊友，這次隔網重逢。",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c07_g2_caps.png",
                        "fx": "zoomin",
                        "transition": "flash",
                        "bgm": "epic/Five Armies",
                        "sfx": [{"name": "whoosh", "at": -0.15}, {"name": "boom", "at": 0.1}],
                        "note": "數據卡（合併唯一張）：G2 賽前懸念（只寫兩人不亂猜）＋2021 老隊友重逢（墊 G2 選手特寫背景）",
                        "source_text": "無對白",
                        "_len": 6.6,
                        "_cue": "白閃 #3＋切配樂 Five Armies＋boom",
                    },
                    {
                        "url": L_RB24_G2,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2024 巴黎 G2 畫面", "at": 0.2, "dur": 2.0, "color": "report", "y": 0.14},
                        "note": "2024 巴黎紅牛盃：G2 選手特寫（81lnMlAp_NM 26105s，靜音）",
                        "source_text": "現場音（靜音）",
                        "_len": 3.3,
                        "_max": 3.35,
                        "_cue": "黃標年份",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 79.8,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：T1 二隊訓練室備戰（無字幕，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_len": 4.7,
                        "_max": 85.0,
                        "_cue": "實景銜接",
                    },
                    {
                        "url": L_RBLOIO,
                        "start": 35.5,
                        "credit": "Red Bull Esports（歷屆紅牛盃）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "cut",
                        "callout": {"text": "Rekkles 再碰老隊友 Caps", "at": 0.2, "dur": 2.4, "color": "report", "y": 0.14},
                        "note": "歷屆紅牛盃官方對戰圖卡「T1 VS G2 ESPORTS」（DZDsrh-inWY 35.5s，靜音）",
                        "source_text": "無對白",
                        "_max": 39.8,
                        "_cue": "黃標老隊友重逢",
                    },
                ],
            },
            {
                "fact": "[F1][F3][F14]",
                "say": "再加上Faker、Oner和新下路Peyz這組2027核心先發，首度帶隊出征西班牙。究竟這套臨時陣容，在巴塞隆納能不能止住連敗？",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/c08_t1_lineup.png",
                        "fx": "zoomin",
                        "transition": "cut",
                        "sfx": [{"name": "ding", "at": 0.2}],
                        "note": "數據卡（合併唯一張）：2026 巴塞隆納 T1 名單與 2027 新核心（墊 Faker 紅牛舞台背景）",
                        "source_text": "無對白",
                        "_len": 6.2,
                        "_cue": "ding 0.2s；T1 名單合併卡",
                    },
                    {
                        "url": L_ZEUS,
                        "start": 12.8,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方回歸片：走向紅黑王座暗場剪影（實景非轉播，靜音）",
                        "source_text": "宣傳片音軌（靜音）",
                        "_max": 18.5,
                        "_cue": "T1 王座實景",
                    },
                    {
                        "url": L_RB24_CROWD,
                        "start": 0.0,
                        "credit": "Red Bull Esports（2024 巴黎）",
                        "mute": True,
                        "transition": "cut",
                        "callout": {"text": "2024 巴黎應援畫面", "at": 0.2, "dur": 2.2, "color": "report", "y": 0.14},
                        "sfx": [{"name": "riser", "at": 0.8}],
                        "note": "2024 巴黎紅牛盃：滿場歐洲觀眾高舉 Faker 頭像應援（81lnMlAp_NM 26009.8s，靜音）",
                        "source_text": "現場歡呼（靜音）",
                        "_len": 3.2,
                        "_max": 3.25,
                        "_cue": "riser 鋪墊進入第 3 章",
                    },
                ],
            },
        ],
    },
]

# ── 試算版收尾（Item #1 用：不連超 2 張卡＋實景間隔＋固定口播＋8 秒熊熊片尾） ──
PREVIEW_TAIL_CHAPTER = {
    "name": "賽後待補占位＋固定片尾（試算版收束）",
    "chapter": "賽後待補與片尾",
    "target": 28,
    "status": "賽前試算過場＋固定熊熊片尾（12/05 賽後替換為第 3–4 段與結論）",
    "groups": [
        {
            "fact": "[F2]",
            "say": "接下來巴塞隆納三場硬仗復盤，以及2027 T1的訊號觀察，我們將在12月5日賽後依官方賽果第一時間補齊。",
            "shots": [
                {
                    "image": f"{CARD_DIR}/p01_ch3_tbd.png",
                    "fx": "zoomin",
                    "transition": "dip",
                    "bgm": "calm/Inspired",
                    "chapter": "賽後待補（第 3–4 章）",
                    "note": "【賽後占位】第 3 章 巴塞隆納三場硬仗（墊 T1 VS G2 背景，預計 03:45–06:15）",
                    "source_text": "無對白",
                    "_status": "TBD_AFTER_2026-12-05",
                    "_len": 4.8,
                    "_cue": "黑場淡入；賽後占位卡 #1",
                },
                {
                    "image": f"{CARD_DIR}/p02_ch4_tbd.png",
                    "fx": "zoomout",
                    "transition": "cut",
                    "note": "【賽後占位】第 4 章 2027 訊號與賽後訪談（墊 Faker 應援背景，預計 06:15–07:20）",
                    "source_text": "無對白",
                    "_status": "TBD_AFTER_2026-12-05",
                    "_w": 1.0,
                    "_cue": "賽後占位卡 #2（最多連 2 卡）",
                },
            ],
        },
        {
            "fact": "",
            "say": "下週還會帶來Viper轉會大結局與2027 LCK四強深評。點旁邊看下一支，訂閱熊博士追2027 LCK。",
            "shots": [
                {
                    "url": L_ZEUS,
                    "start": 53.2,
                    "credit": "T1 官方 YouTube（2026-11-25）",
                    "mute": True,
                    "fx": "zoomin",
                    "transition": "cut",
                    "note": "T1 官方回歸片：紅電特效實景隔開占位卡，確保全片不連超 2 張卡（非轉播，靜音）",
                    "source_text": "宣傳片音軌（靜音）",
                    "_len": 2.8,
                    "_max": 56.2,
                    "_cue": "實景間隔（斷開連卡）",
                },
                {
                    "url": L_REKKLES,
                    "start": 27.5,
                    "credit": "T1 官方 YouTube（2023-12）",
                    "mute": True,
                    "fx": "zoomout",
                    "transition": "cut",
                    "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：首爾城市空鏡過場（無字幕，靜音）",
                    "source_text": "宣傳片（靜音）",
                    "_len": 3.0,
                    "_max": 31.0,
                    "_cue": "實景過場（控收尾卡 ≤6s）",
                },
                {
                    "image": f"{CARD_DIR}/p03_end_cta.png",
                    "fx": "zoomout",
                    "transition": "cut",
                    "sfx": [{"name": "ding", "at": 0.2}],
                    "note": "合併收尾卡：下週 W50 預告＋固定口播「點旁邊看下一支，訂閱熊博士追 2027 LCK。」（墊冠軍舞台背景）",
                    "source_text": "無對白",
                    "_status": "TBD_TUNE_AFTER_2026-12-05",
                    "_w": 1.0,
                    "_cue": "下週預告與固定口播 → 接 8 秒熊熊片尾",
                },
            ],
        },
        {
            "fact": "",
            "say": "",
            "shots": [
                {
                    "url": U_OUTRO,
                    "start": 0.0,
                    "end": 8.0,
                    "mute": False,
                    "volume": 0.6,
                    "bgm": "none",
                    "transition": "cut",
                    "chapter": "片尾",
                    "credit": "熊博士",
                    "note": "固定 8 秒動動熊熊片尾 assets/outro/bear_outro_16x9.mp4（mute false、volume 0.6 防線性增益後 True Peak 破表、bgm none）",
                    "source_text": "熊熊片尾原音（8.0 秒）",
                    "_len": 8.0,
                    "_orig": "（8 秒熊熊片尾原音）",
                    "_cue": "bgm none；Studio 疊加下一支長片＋紅牛導流 Short＋訂閱",
                }
            ],
        },
    ],
}

# ── 完整長片骨架（Item #2 用：賽後第 3–4 段＋結論完整占位，不捏造任何賽果） ──
FULL_POSTMATCH_PLACEHOLDERS = [
    {
        "name": "第 3 段：巴塞隆納三場硬仗怎麼打？KC、G2、KOI 逐場復盤【12/05 賽後補齊】",
        "chapter": "巴塞隆納三場硬仗復盤（賽後補）",
        "target": 150,
        "status": "TBD_AFTER_2026-12-05（賽後補：單場轉播 ≤20s、單段 ≤10s 靜音、英雄查台灣官網中文名）",
        "groups": [
            {
                "fact": "[P1][P2][P3][P4]",
                "say": "",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/p01_ch3_tbd.png",
                        "fx": "zoomin",
                        "transition": "dip",
                        "bgm": "epic/Volatile Reaction",
                        "chapter": "巴塞隆納三場硬仗復盤（賽後補）",
                        "note": "【12/05 賽後補齊｜預計 150s】對戰 1 T1 vs KC（50s）／對戰 2 T1 vs G2（50s，回收 G2 三格名單懸念＋Rekkles 碰 Caps）／對戰 3 T1 vs Movistar KOI（50s，揭曉當日最終戰績）；每段轉播 ≤10s 靜音、三場轉播合計 ≤58s",
                        "source_text": "無對白（賽後待補）",
                        "_status": "TBD_AFTER_2026-12-05",
                        "_len": 6.0,
                        "_cue": "【賽後展開為 ~150s】",
                    }
                ],
            }
        ],
    },
    {
        "name": "第 4 段：表演賽背後，這趟巴塞隆納透露了 2027 T1 什麼訊號？【12/05 賽後補齊】",
        "chapter": "透露了 2027 什麼訊號？（賽後補）",
        "target": 65,
        "status": "TBD_AFTER_2026-12-05（賽後補：四年戰績曲線卡＋明標推論觀察＋場邊訪談原聲 8–12s）",
        "groups": [
            {
                "fact": "[P1][P5]",
                "say": "",
                "shots": [
                    {
                        "image": f"{CARD_DIR}/p02_ch4_tbd.png",
                        "fx": "zoomin",
                        "transition": "dip",
                        "bgm": "calm/Deliberate Thought",
                        "chapter": "透露了 2027 什麼訊號？（賽後補）",
                        "note": "【12/05 賽後補齊｜預計 65s】四年紅牛盃曲線卡（≤7s）＋Peyz/Oner/Faker 配合觀察（明標為推論）＋賽後官方場邊訪問原聲 8–12s（以聲音波形＋listen.py 定位切點）",
                        "source_text": "無對白（賽後待補）",
                        "_status": "TBD_AFTER_2026-12-05",
                        "_len": 6.0,
                        "_cue": "【賽後展開為 ~65s】",
                    }
                ],
            }
        ],
    },
    {
        "name": "結論＋下集預告＋固定熊熊片尾【賽後微調結論＋固定 8s 片尾】",
        "chapter": "結論與下週預告",
        "target": 40,
        "status": "賽後微調結論（依情境 A/B 選標題與縮圖）＋固定 8 秒熊熊片尾",
        "groups": [
            {
                "fact": "",
                "say": "下週還會帶來Viper轉會大結局與2027 LCK四強深評。點旁邊看下一支，訂閱熊博士追2027 LCK。",
                "shots": [
                    {
                        "url": L_ZEUS,
                        "start": 53.2,
                        "credit": "T1 官方 YouTube（2026-11-25）",
                        "mute": True,
                        "fx": "zoomin",
                        "transition": "dip",
                        "bgm": "calm/Inspired",
                        "chapter": "結論與下週預告",
                        "note": "【12/05 賽後補 20s 結論與三選一留言投票】目前保留實景過場",
                        "source_text": "宣傳片音軌（靜音）",
                        "_status": "TBD_TUNE_AFTER_2026-12-05",
                        "_len": 2.8,
                        "_max": 56.2,
                        "_cue": "賽後補結論與投票",
                    },
                    {
                        "url": L_REKKLES,
                        "start": 27.5,
                        "credit": "T1 官方 YouTube（2023-12）",
                        "mute": True,
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "T1 官方〈Welcome, Rekkles〉（非轉播）：首爾城市空鏡過場（無字幕，靜音）",
                        "source_text": "宣傳片（靜音）",
                        "_len": 3.0,
                        "_max": 31.0,
                        "_cue": "實景過場",
                    },
                    {
                        "image": f"{CARD_DIR}/p03_end_cta.png",
                        "fx": "zoomout",
                        "transition": "cut",
                        "note": "合併收尾卡：下週預告＋固定片尾前口播",
                        "source_text": "無對白",
                        "_w": 1.0,
                        "_cue": "固定口播 → 接 8 秒熊熊片尾",
                    },
                ],
            },
            {
                "fact": "",
                "say": "",
                "shots": [
                    {
                        "url": U_OUTRO,
                        "start": 0.0,
                        "end": 8.0,
                        "mute": False,
                        "volume": 0.6,
                        "bgm": "none",
                        "transition": "cut",
                        "chapter": "片尾",
                        "credit": "熊博士",
                        "note": "固定 8 秒動動熊熊片尾 assets/outro/bear_outro_16x9.mp4（mute false、volume 0.6 防線性增益後 True Peak 破表、bgm none）",
                        "source_text": "熊熊片尾原音（8.0 秒）",
                        "_len": 8.0,
                        "_orig": "（8 秒熊熊片尾原音）",
                        "_cue": "bgm none；Studio 疊加下一支長片＋紅牛導流 Short＋訂閱",
                    }
                ],
            },
        ],
    },
]


def compile_chapters(chapters: list[dict], cache: dict) -> tuple[list[dict], list[dict], list[tuple], list[str], float]:
    segs, rows, chap_times, warns = [], [], [], []
    t = 0.0
    for ch in chapters:
        chap_times.append((ch["name"], t, ch["target"], ch["status"]))
        for g in ch["groups"]:
            shots = g["shots"]
            say = g.get("say", "")
            fixed = sum(s["_len"] for s in shots if "_len" in s)
            weights = sum(s.get("_w", 1.0) for s in shots if "_len" not in s)
            if say:
                d = tts_len(say, cache)
                total = max(d + PAD, fixed + (0.6 if weights else 0.0))
            else:
                d, total = 0.0, fixed
            free = max(total - fixed, 0.0)
            for k, raw in enumerate(shots):
                s = dict(raw)
                ln = s.pop("_len", None)
                w = s.pop("_w", 1.0)
                mx = s.pop("_max", None)
                cue = s.pop("_cue", "")
                orig = s.pop("_orig", "")
                if ln is None:
                    ln = free * w / weights if weights else 0.0
                ln = round(ln, 2)
                if "image" in s:
                    s["seconds"] = ln
                    if ln > 7.0:
                        warns.append(f"靜態卡超 7 秒：{Path(s['image']).name} = {ln}s（{say[:20]}）")
                elif s.get("url") in (U_INTRO, U_OUTRO):
                    pass
                else:
                    st = float(s["start"])
                    s["end"] = round(st + ln, 2)
                    if mx is not None and s["end"] > mx + 0.01:
                        warns.append(f"片段超出已 peek 範圍：{Path(s['url']).name} {st}–{s['end']} > {mx}")
                    if s["url"] in RB_BROADCAST_FILES and ln > 15.0:
                        warns.append(f"轉播片段超 15 秒：{ln}s")
                if k == 0 and say:
                    s["say"] = say
                segs.append(s)
                if "image" in s:
                    sid = f"卡 `{Path(s['image']).name}`（{ln:.1f}s）"
                elif s.get("url") == U_INTRO:
                    sid = f"熊博士串場 `{Path(U_INTRO).name}`（{ln:.1f}s）"
                elif s.get("url") == U_OUTRO:
                    sid = f"固定熊熊片尾 `{Path(U_OUTRO).name}`（{ln:.1f}s）"
                else:
                    sid = f"`{Path(s['url']).name}` {float(s['start']):g}–{float(s['end']):g}s（{ln:.1f}s，靜音）"
                rows.append({
                    "t0": t, "t1": t + ln,
                    "say": say if k == 0 else "",
                    "cont": "（接上句）" if (say and k > 0) else "",
                    "orig": orig,
                    "fact": g.get("fact", "") if k == 0 else "",
                    "sid": sid,
                    "view": s.get("note", ""),
                    "cue": cue,
                    "status": s.get("_status", "PREMATCH_READY"),
                })
                t += ln
            if say and d + 0.2 > total:
                warns.append(f"旁白放不下：{say[:18]}…（{d}s > {total}s）")
    return segs, rows, chap_times, warns, t


def analyze_mix(segs: list[dict]) -> dict:
    card_s = real_non_rb_s = rb_s = anim_s = 0.0
    consec = max_consec = 0
    card_names: list[str] = []
    for s in segs:
        if "image" in s:
            d = float(s["seconds"])
            card_s += d
            consec += 1
            max_consec = max(max_consec, consec)
            card_names.append(Path(s["image"]).name)
        else:
            consec = 0
            u = s.get("url", "")
            d = round(float(s["end"]) - float(s["start"]), 2)
            if u in (U_INTRO, U_OUTRO):
                anim_s += d
            elif u in RB_BROADCAST_FILES:
                rb_s += d
            else:
                real_non_rb_s += d
    total = card_s + real_non_rb_s + rb_s + anim_s
    real_s = real_non_rb_s + rb_s
    dups = sorted({n for n in card_names if card_names.count(n) > 1})
    return {
        "total": round(total, 2),
        "card_s": round(card_s, 2),
        "real_s": round(real_s, 2),
        "real_non_rb_s": round(real_non_rb_s, 2),
        "rb_s": round(rb_s, 2),
        "anim_s": round(anim_s, 2),
        "card_pct": round(card_s / total * 100, 1) if total else 0.0,
        "real_pct": round(real_s / total * 100, 1) if total else 0.0,
        "rb_pct": round(rb_s / total * 100, 1) if total else 0.0,
        "anim_pct": round(anim_s / total * 100, 1) if total else 0.0,
        "real_vs_card_pct": round(real_s / (real_s + card_s) * 100, 1) if (real_s + card_s) else 0.0,
        "max_consec_cards": max_consec,
        "card_count": len(card_names),
        "dup_cards": dups,
    }


def main() -> None:
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}

    segs_preview, rows_preview, chaps_preview, warns_p, dur_p = compile_chapters(
        PREMATCH_CHAPTERS + [PREVIEW_TAIL_CHAPTER], cache
    )
    segs_full, rows_full, chaps_full, warns_f, dur_f = compile_chapters(
        PREMATCH_CHAPTERS + FULL_POSTMATCH_PLACEHOLDERS, cache
    )

    mix = analyze_mix(segs_preview)
    card_max = max((float(s["seconds"]) for s in segs_preview if "image" in s), default=0.0)
    flash_cnt = sum(1 for s in segs_preview if s.get("transition") == "flash")

    # ── 嚴格核驗 5 項驗收紅線 ──
    cards_cfg = json.loads((WORK / "cards.json").read_text(encoding="utf-8"))
    no_bg = [Path(c["out"]).name for c in cards_cfg if not (c.get("bg_frame") or c.get("bg_image"))]
    if no_bg:
        warns_p.append(f"數據卡缺 bg_frame：{no_bg}")
    if mix["max_consec_cards"] > 2:
        warns_p.append(f"連續卡片超過 2 張：{mix['max_consec_cards']}")
    if mix["dup_cards"]:
        warns_p.append(f"存在重複數據卡：{mix['dup_cards']}")
    if mix["real_pct"] < 45.0:
        warns_p.append(f"實景比例低於 45%：{mix['real_pct']}%")
    if mix["rb_pct"] > 30.0:
        warns_p.append(f"Red Bull 轉播比例超過 30%：{mix['rb_pct']}%")

    base_head = {
        "aspect": "16:9",
        "max_seconds": 600,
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
            "Untara", "Rekkles", "提摩", "SKT", "Caps", "Hans Sama",
            "Faker", "Oner", "Peyz", "G2", "KC", "KOI", "Los Ratones",
            "希維爾", "巴德", "四勝一敗", "兩勝三敗", "一勝兩敗", "2027",
        ],
        "hashtags": [
            "T1", "Faker", "紅牛盃", "Rekkles", "Untara", "Peyz", "LCK", "英雄聯盟",
        ],
        "facts": FACTS,
    }

    item_preview = {
        **base_head,
        "_role": "PREMATCH_PREVIEW_BUILD_V3（用 --only 1 試算賽前已知段落：全部 bg_frame 背景卡、零重複卡、不連超 2 卡、實景 ≥45%）",
        "title": "巴塞隆納紅牛盃賽前試算|少了Zeus與Keria",
        "yt_title": "【賽前試算版 v3｜待12/05賽後補第3–4段】為什麼少了 Zeus 和 Keria，T1 紅牛盃還是全場焦點？",
        "design": (
            "16:9 長片賽前已知段落試算版 v3（依領導者驗收 5 點重做）：全部 17 張數據卡皆採對口 bg_frame 模糊壓暗背景、零黑底簡報、零重複卡、"
            f"全片最長連續卡片 {mix['max_consec_cards']} 張（主文第 0–2 章最長 1 張）；"
            f"實景 {mix['real_s']:.1f}s（{mix['real_pct']}%，其中非轉播官方/實況 {mix['real_non_rb_s']:.1f}s＋Red Bull 轉播 {mix['rb_s']:.1f}s＝{mix['rb_pct']}%）"
            f" vs 數據卡 {mix['card_s']:.1f}s（{mix['card_pct']}%）＋熊博士動畫與片尾 {mix['anim_s']:.1f}s（{mix['anim_pct']}%）；"
            f"白閃 {flash_cnt} 次；套用更新後詞典（Hans Sama／Rekkles／Los Ratones／Leaguepedia）。"
        ),
        "description": (
            "【賽前試算版 v3｜第 3–4 段與真實戰果將於 2026-12-05 賽後補齊，不捏造賽果】\n"
            "2026 年 12 月 5 日西班牙巴塞隆納紅牛盃（Red Bull League of Its Own），剛把 Zeus 簽到 2029 的 T1，"
            "為何少了 Zeus 與 Keria 兩大主力？補位的 Untara 與 Rekkles 和 T1 有什麼淵源？\n\n"
            "主要來源與畫面出處：\n"
            "- Red Bull Gaming 官方 X（T1 名單與缺席原因）：https://x.com/redbullgaming/status/2126257247974039763\n"
            "- Red Bull Gaming 官方 X（G2 賽前名單）：https://x.com/redbullgaming/status/2126677851218837669\n"
            "- Leaguepedia（2023–2026 紅牛盃與選手履歷）：https://lol.fandom.com/wiki/2026_Red_Bull_League_of_Its_Own\n"
            "- T1 官方 YouTube（Zeus 回歸）：https://www.youtube.com/watch?v=gfVF1LRvluY\n"
            "- T1 官方 YouTube（Welcome, Rekkles）：https://www.youtube.com/watch?v=aHQkoccinj0\n"
            "- YouTube @Untara（提摩單挑 Faker）：https://www.youtube.com/watch?v=9RuODM44Kpc\n"
            "- Red Bull Esports 官方轉播（2024 巴黎／2025 慕尼黑）：https://www.youtube.com/watch?v=81lnMlAp_NM ／ https://www.youtube.com/watch?v=olS4OEviBLA ／ https://www.youtube.com/watch?v=DZDsrh-inWY\n\n"
            "訂閱熊博士，每週一支 LCK／T1 深度長片，追 2027 LCK 不迷路！"
        ),
        "segments": segs_preview,
    }

    item_full = {
        **base_head,
        "_role": "FULL_EPISODE_SKELETON_V3（完整長片骨架，含第 3–4 段賽後占位，12/05 賽後補齊再算圖，切勿於賽前整支渲染）",
        "_title_options_postmatch": {
            "scenario_A_win": {
                "yt_title": "少了 Zeus 和 Keria 反而贏了？T1 巴塞隆納紅牛盃完整復盤：Untara 與 Rekkles 怎麼撐住歐洲三強",
                "thumb_text": "少了兩人｜反而贏了？",
            },
            "scenario_B_loss": {
                "yt_title": "少了 Zeus 和 Keria 真的不行？T1 紅牛盃連續翻車復盤：從 4 勝 1 敗到巴塞隆納發生了什麼",
                "thumb_text": "少了兩人｜真的不行？",
            },
        },
        "title": "巴塞隆納紅牛盃完整復盤|少了Zeus與Keria",
        "yt_title": "【賽後依情境 A/B 擇一】少了 Zeus 和 Keria，T1 巴塞隆納紅牛盃完整復盤",
        "design": "W49 完整長片骨架 v3（目標 8:00）：目前 00:00 骨架、第 1–2 段（全部對口背景卡、實景 ≥45%）、固定 8 秒熊熊片尾已就緒；00:00 首 8s、第 3 章（03:45–06:15）、第 4 章（06:15–07:20）與結論投票為賽後占位，等 12/05 賽後補齊。",
        "description": (
            "【12/05 賽後補齊實際比分與三戰亮點】\n"
            "2026 年 12 月 5 日西班牙巴塞隆納紅牛盃（Red Bull League of Its Own），少了 Zeus 與 Keria 的 T1，"
            "由 Untara、Rekkles 救火聯手 Faker、Oner、Peyz 迎戰 KC、G2 與地主 Movistar KOI。\n\n"
            "主要來源：\n"
            "- Red Bull Gaming 官方 X（T1 名單與缺席原因）：https://x.com/redbullgaming/status/2126257247974039763\n"
            "- Red Bull Gaming 官方 X（G2 賽前名單）：https://x.com/redbullgaming/status/2126677851218837669\n"
            "- Leaguepedia：https://lol.fandom.com/wiki/2026_Red_Bull_League_of_Its_Own\n"
            "- T1 官方 YouTube／YouTube @Untara／Red Bull Esports 官方轉播。\n"
            "- 賽後補：Red Bull Esports 2026 巴塞隆納官方轉播與訪談網址。\n"
            "訂閱熊博士，每週一支 LCK／T1 深度長片，追 2027 LCK 不迷路！"
        ),
        "segments": segs_full,
    }

    plan_path = ROOT / "data" / "plans" / "2026-12-06_redbull-recap-long.json"
    plan_path.write_text(json.dumps([item_preview, item_full], ensure_ascii=False, indent=1), encoding="utf-8")

    # ── 產出四欄分鏡腳本與賽後待補清單 ──
    md = [
        "# W49 長片分鏡腳本 v3：12/5 巴塞隆納紅牛盃 T1 完整復盤（賽前已知重做＋賽後占位）",
        "",
        f"- **Plan 路徑**：`data/plans/2026-12-06_redbull-recap-long.json`（`#1` 為 `--only 1` 賽前段落試算版 v3，`#2` 為含第 3–4 段占位的完整骨架）",
        f"- **試算版總長**：`{fmt(dur_p)}`（`{dur_p:.1f}s`，共 `{len(segs_preview)}` 段）｜**最長靜態數據卡**：`{card_max:.2f}s`（嚴格 ≤7.0s）｜**最長連續卡片**：`{mix['max_consec_cards']}` 張（嚴格 ≤2）｜**重複卡**：`0` 張｜**白閃**：`{flash_cnt}` 次",
        f"- **畫面配比（卡片 vs 實景）**：**實景 `{mix['real_s']:.1f}s`（`{mix['real_pct']}%`，目標 ≥45% ✅）**〔含非轉播 T1／Untara 實景 `{mix['real_non_rb_s']:.1f}s`＋Red Bull 官方靜音轉播 `{mix['rb_s']:.1f}s`（`{mix['rb_pct']}%`，嚴格 ≤30% ✅）〕 vs **對口背景數據卡 `{mix['card_s']:.1f}s`（`{mix['card_pct']}%`，17 張全部 bg_frame 零黑底）** ＋ **熊博士動畫與片尾 `{mix['anim_s']:.1f}s`（`{mix['anim_pct']}%`）**〔純實景 vs 卡片比＝`{mix['real_vs_card_pct']}%` : `{100 - mix['real_vs_card_pct']:.1f}%`〕",
        "- **配音與字幕**：`zh-CN-YunxiNeural`（`-5%`）、套用更新詞典（Hans Sama→Hans 薩瑪、Rekkles→Reckless、Los Ratones→洛斯拉托內斯、Leaguepedia→電競資料庫，字幕顯示原文）；霞鶩文楷白字黑框無黑底字幕；英雄名皆台灣官方中文（提摩、希維爾、巴德）；未動任何🔒鎖定念法。",
        "- **事實合規**：不寫場館名（只寫西班牙巴塞隆納）、不猜測 Zeus／Keria 行程細節、不猜測 G2 未公布三人、不說每年都輸、明確交代 2024 巴黎換位事實。",
        "",
        "## 賽前試算版 v3（#1）四欄分鏡表",
        "",
        "| 時間軸 | 口播逐字稿 | 畫面素材與運鏡指令 | 字卡／特效與音效提示 |",
        "|---|---|---|---|",
    ]
    for r in rows_preview:
        say_cell = (r["say"] + (f" {r['fact']}" if r["fact"] else "")) if r["say"] else (r["orig"] or r["cont"] or "（無旁白）")
        md.append(f"| {fmt(r['t0'])}–{fmt(r['t1'])} | {say_cell} | {r['sid']}：{r['view']} | {r['cue']} |")

    script_path = WORK / "腳本_賽前已知與賽後待補.md"
    script_path.write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"OK plan -> {plan_path}")
    print(f"OK script -> {script_path}")
    print(f"Preview (#1): {fmt(dur_p)} ({dur_p:.1f}s), {len(segs_preview)} segs, max_card={card_max:.2f}s, flashes={flash_cnt}")
    print(f"MIX: real={mix['real_s']}s ({mix['real_pct']}%) [non-RB={mix['real_non_rb_s']}s, RB={mix['rb_s']}s ({mix['rb_pct']}%)] | cards={mix['card_s']}s ({mix['card_pct']}%, {mix['card_count']} unique, max_consec={mix['max_consec_cards']}) | bear_anim_outro={mix['anim_s']}s ({mix['anim_pct']}%) | real_vs_card={mix['real_vs_card_pct']}%")
    print(f"Full skeleton (#2): {fmt(dur_f)} ({dur_f:.1f}s with placeholders), {len(segs_full)} segs")
    if warns_p or warns_f:
        print("WARNINGS:")
        for w in warns_p + warns_f:
            print("  !", w)
        sys.exit(2)


if __name__ == "__main__":
    main()
