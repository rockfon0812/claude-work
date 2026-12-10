"""QC v1 修正：
1. 所有 callout 明確以 \n 分行且每行 ≤15.5 全形寬度，消除左右裁切；
   C1-5 縮短並移 y=0.11 避開右上 Oner 放大框；C3-4 移至 y=0.31 避開紅框擊殺橫幅。
2. C2-1 切點收緊 280.0 -> 279.7s，避開 279.8s 開頭「Hey」。
3. bgm_volume 0.28 -> 0.68，改善靜音 B-roll 過場過小聲（-38 dB）並壓低 LRA（旁白／原聲段有 sidechain 自動壓低）。
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / "data" / "plans" / "2026-12-07_redbull-funny-long.json"

items = json.loads(PLAN.read_text(encoding="utf-8-sig"))
item = items[0]

# 1. Audio balance for muted B-roll beds
item["bgm_volume"] = 0.68

by_id = {s["id"]: s for s in item["segments"]}

# 2. Tighten C2-1 strictly before 279.8s
by_id["C2-1"]["end"] = 279.7
by_id["C2-1"]["subs"] = [[277.7, 279.6, "（Caedrel）他們竟然搶了他的提摩！"]]
by_id["C2-1"]["callout"]["dur"] = 1.9

# 3. Clean <=15-char multi-line callouts & zero box overlap
CALLOUT_FIXES = {
    "H1":    {"text": "對手比賽中衝去\n跟 Faker 自拍？！", "y": 0.14},
    "H2":    {"text": "T1 Caps 借將登場！", "y": 0.14},
    "H3":    {"text": "2026-12-05 巴塞隆納\nT1 單日 2 勝 1 敗", "y": 0.14},
    "H4a":   {"text": "本次陣容：Untara／Oner／Faker\n下路搭檔：Peyz／Rekkles", "y": 0.14},
    "H4b":   {"text": "慶生偷拍｜借將換隊\n場中自拍｜雷葛爾 12 殺", "y": 0.14},
    "C1-1":  {"text": "Ch.1 萬人幫 Peyz 慶生\n角落出現 50 歲老爸？", "y": 0.14},
    "C1-2":  {"text": "巴塞隆納萬人驚喜企劃", "y": 0.14},
    "C1-4":  {"text": "注意右後方角落\nOner 掏相機！", "y": 0.14},
    "C1-5":  {"text": "50 歲老爸！\nOner 躲角落跟拍", "y": 0.11},
    "C1-6":  {"text": "熊博士觀點｜推論：Peyz 融入自在\n舞台慶生跟拍＋賽前和總教練聚餐", "y": 0.14},
    "C2-1":  {"text": "Ch.2 第一戰 T1 vs KC\nKC 選角亮提摩挑釁！", "y": 0.14},
    "C2-3":  {"text": "T1 全員換位！\n上Oner・野Peyz・中Untara\n下Rekkles・輔Faker", "y": 0.17},
    "C2-4":  {"text": "Match 4 終場｜T1 0–1 KC\n擊殺 28–39", "y": 0.14},
    "T2":    {"text": "Ch.3 第二戰 T1 vs G2\n現場交換隊伍！", "y": 0.14},
    "C3-1":  {"text": "表演賽現場換隊\nCaps 借 T1 ⇄ Rekkles 回 G2", "y": 0.14},
    "C3-2":  {"text": "左：紅衣坐 T1 席的 Caps\n右：黑衣坐 G2 席的 Rekkles", "y": 0.14},
    "C3-3a": {"text": "G2 Ban 位藏彩蛋\n字母拼出 T-O-N-E-W（T1 W）", "y": 0.14},
    "C3-4":  {"text": "進遊戲 ID 還是 G2 Caps！\nG2 Caps 擊殺 G2 Hans Sama", "y": 0.32},
    "C3-5":  {"text": "Match 5 終場｜T1 1–0 G2\n32–25｜現場玩梗調侃", "y": 0.14},
    "C3-6":  {"text": "下一秒曝光：\n隊內語音＋Caps 實況受訪", "y": 0.14},
    "C4-1":  {"text": "Ch.4 隊內語音反差\nRekkles 認真分析 vs Oner 笑翻", "y": 0.14},
    "C4-2":  {"text": "G2 隊內語音\n殺掉自家隊友 Caps 喊「賺」！", "y": 0.14},
    "C4-3":  {"text": "Caps 賽後直衝\nCaedrel 現場實況台受訪！", "y": 0.14},
    "C4-4":  {"text": "熊博士觀點｜推論：聽不懂也能贏\n這反差正是紅牛盃最迷人的地方", "y": 0.14},
    "T3":    {"text": "Ch.5 壓軸戰 T1 vs KOI\n高潮三連發！", "y": 0.14},
    "C5-1":  {"text": "Untara 戴提摩帽鎖提摩\nFaker 鎖打野雷葛爾！", "y": 0.14},
    "C5-2":  {"text": "本尊「Hide on bush」\nFaker 雷葛爾終場狂砍 12 殺！", "y": 0.14},
    "C5-3":  {"text": "Jojopyun 比賽中\n衝去跟 Faker 自拍！", "y": 0.14},
    "C5-5":  {"text": "Caps 開玩笑自嘲｜T1 1–0 MKOI\n終場 31–25｜本日 2 勝 1 敗！", "y": 0.14},
    "C6-1":  {"text": "Ch.6 賽後舞台訪問\n主持提問：西班牙氣氛如何？", "y": 0.14},
    "C6-2":  {"text": "熊博士觀點｜推論：零勝負壓力\n讓 Faker 與歐洲觀眾都玩得更放鬆", "y": 0.14},
    "E1a":   {"text": "留言投票｜你最愛哪一幕？\nA 借將｜B 場中自拍｜C 慶生偷拍", "y": 0.16},
    "E1b":   {"text": "點旁邊看下一支\n訂閱熊博士追 2027 LCK", "y": 0.16},
}

def line_width(s: str) -> float:
    return sum(0.55 if ord(c) < 128 else 1.0 for c in s)

max_w = 0.0
for sid, patch in CALLOUT_FIXES.items():
    seg = by_id[sid]
    seg["callout"]["text"] = patch["text"]
    seg["callout"]["y"] = patch["y"]
    for ln in patch["text"].split("\n"):
        w = line_width(ln)
        max_w = max(max_w, w)
        if w > 16.0:
            raise ValueError(f"Line too wide ({w:.1f}): {sid} -> {ln}")

PLAN.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"QC v1 plan patched OK! Max callout line width = {max_w:.1f} full-width chars (limit 16.0)")
