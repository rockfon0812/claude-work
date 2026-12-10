"""依第二十節 8 點與開剪前抽格／實聽確認結果，更新 data/plans/2026-12-07_redbull-funny-long.json。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / "data" / "plans" / "2026-12-07_redbull-funny-long.json"

items = json.loads(PLAN.read_text(encoding="utf-8-sig"))
item = items[0]

# 1. Top-level metadata & Section 20 Point 1 + title positioning
item["_role"] = (
    "W49_REDBULL_FUNNY_LONGFORM_PROD_V2（2026-12-06 依 data/growth/longform/2026-W49_方案書.md 第二十節有條件 PASS "
    "8 點指令＋開剪前實景抽格與音訊實測更新：全面套用使用者 12-06 12:30 確認之「對手比賽中衝去跟 Faker 自拍」、"
    "修正 C1-6 聚餐人選〔Untara＋T1總教練＋Peyz，無 Faker〕、修正 C2-1 為 KC 選角亮提摩挑釁並收緊 280.0s 前切點零髒話、"
    "C2-4 改用已確認乾淨音訊之 fJngvO5dr-0 1287.0-1300.5s、C3-3b 加 T-O-N-E-W 紅框標註、C3-4 紅框標註 G2 Caps 擊殺橫幅、"
    "C1-5 加角落 Oner 2.4x 放大框、C5-3 紅框標註自拍貼文、C5-5 明標 Caedrel 開玩笑、C6-2 照原話「我覺得這裡比世界賽還棒」不加氣氛）"
)
item["title_y"] = 0.10
item["title_seconds"] = 2.3
item["title_anim"] = False

MAIN_TITLE = (
    "這真的是職業比賽嗎？T1 紅牛盃 2 勝 1 敗笑點全紀錄："
    "Caps 借將幫 Faker、對手比賽中衝去跟 Faker 自拍、Faker 12 殺雷葛爾"
)
item["yt_title"] = MAIN_TITLE
item["_title_candidates"] = [
    MAIN_TITLE,
    "Faker 雷葛爾 12 殺還說這比世界賽還棒？T1 巴塞隆納紅牛盃全場爆笑名場面，Caedrel 看完當場嚇傻",
    "Caps 穿 G2 隊服幫 T1 贏球、Oner 偷拍像 50 歲老爸！沒看這場巴塞隆納紅牛盃，你錯過今年 T1 最扯整活",
]
item["_thumbnail_variants"][1]["source"] = "data/cache/redbull_1206/cPy4Am-I8Zg.mp4 @ 45.5s + 58.0s"
item["_thumbnail_variants"][1]["visual"] = (
    "左半放大 45.5s 曝光的 Jojopyun 與 Faker 戴耳機比讚自拍貼文，右半放大 58.0s Caedrel 目瞪口呆張嘴震驚表情；"
    "白字配警戒紅粗外框置下緣暗區不壓臉。"
)

item["description"] = (
    "2026 年 12 月 5 日西班牙巴塞隆納紅牛盃（Red Bull League of Its Own），"
    "T1 單日連戰 KC、G2 與地主 Movistar KOI 拿下 2 勝 1 敗，結果三場打下來徹底變成大型整活現場！\n"
    "從全場幫 Peyz 驚喜慶生、Oner 躲角落偷拍像 50 歲老爸，到 Caps 現場借將坐進 T1 席位幫 Faker 打輔助、"
    "對手比賽中衝去跟 Faker 自拍、Faker 操刀 12 殺打野雷葛爾，完整原聲＋繁中翻譯字幕一次看過癮。"
)

item["design"] = (
    "W49 紅牛盃 T1 爆笑全紀錄長片（正片＋固定 8 秒熊熊片尾，總長約 7:54）："
    "原聲佔全片約 83%（≥80%）、AI 旁白（zh-TW-HsiaoChenNeural +0%）僅 4 句約 25s（≤30s；只在開場、兩次換章、收尾，笑點中零旁白）；"
    "全螢幕靜態數據卡 0%，全部資訊條、人名標註、3 處「熊博士觀點｜推論」與 4 處視覺加工"
    "（C1-5 角落 Oner 2.4x 放大框、C3-3b G2 Ban 位 T-O-N-E-W 字母紅框、C3-4 G2 Caps 擊殺橫幅紅框、C5-3 自拍貼文紅框）採實景疊加；"
    "穿插 Untara 西班牙官方 Vlog 非轉播實景；所有髒話已依本機 listen.py 實測精準切開，全片零髒話；"
    "全面落實第二十節 8 點修改與開剪前抽格查核。"
)

# Update facts F3, F4, F7
for f in item["facts"]:
    if f["id"] == "F3":
        f["text"] = (
            "MoreCaedrel（fJngvO5dr-0，277.5–292s、338.5–357.5s、1287–1300.5s，已本機抽格與 listen.py 驗證）與 "
            "Red Bull Esports 官方 Match 4 VOD（2cPzSz7pT5A）確認：Match 4 選角 KC 中路 kyeahoo 亮出提摩挑釁惹怒 Caedrel"
            "（後改選維克特，未 Ban 提摩），Faker 打波比輔助搭檔 Rekkles 燼，終場 34:28 KC 39–28 擊敗 T1（T1 0–1 KC）。"
        )
        f["url"] = "https://www.youtube.com/watch?v=fJngvO5dr-0"
    elif f["id"] == "F4":
        f["text"] = (
            "Caedrel 主頻道（MxtI-0Q18zw，4–51s、166–197s、544–564s、1300–1315s，已本機抽格與 listen.py 驗證）確認："
            "Match 5 賽前 Caps 與 Rekkles 現場交換隊伍，主播播報 Caps 登入「T1 Caps」帳號、Rekkles 穿黑 T1 隊服回老東家 G2；"
            "G2 五個 Ban 位（Talon/Olaf/Nunu/Ekko/Warwick）拼出 T-O-N-E-W（T1 W）；"
            "實際進遊戲擊殺橫幅顯示「G2 Caps has slain G2 Hans Sama!」（與 C3-2 形成 ID 反差，Caedrel 笑虧 G2 搞混）；"
            "終場 40:11 T1 以 32–25 擊敗 G2。"
        )
    elif f["id"] == "F7":
        f["text"] = (
            "Caedrel Clips（cPy4Am-I8Zg，36.5–68.5s）＋使用者 12-06 12:30 確認：Match 6 期間 Jojopyun 比賽中衝去跟 Faker 自拍，"
            "並於遊戲 18:48 滑手機時由 Caedrel 舉機展示 @jojopyunlol 約 40 秒前發布的與 Faker 比讚自拍貼文。"
        )

# 2. Segment updates
by_id = {s["id"]: s for s in item["segments"]}

# H1: avoid overlap with top title (0-2.3s), update selfie wording
s = by_id["H1"]
s["callout"] = {"text": "對手比賽中衝去跟 Faker 自拍？！", "at": 2.4, "dur": 2.5, "color": "E11D48", "y": 0.14}

# H3: tighten 28.5-37.0 (8.5s) so no dead air after N1 (~6.2s)
s = by_id["H3"]
s["end"] = 37.0

# H4a, H4b, C1-1: point to local DK-uYJQBbbE.mp4
for sid in ("H4a", "H4b", "C1-1"):
    by_id[sid]["url"] = "data/cache/redbull_1206/DK-uYJQBbbE.mp4"

# C1-5: use visual-enhanced Oner 2.4x zoomed inset clip
s = by_id["C1-5"]
s["url"] = "data/work/redbull_funny_long/c1_5_oner_zoom.mp4"
s["start"] = 0.0
s["end"] = 13.5
s["subs"] = [
    [0.4, 3.9, "（主持）不確定蛋糕他會怎麼處理，總之再祝他生日快樂！"],
    [4.1, 7.8, "（Caedrel）快看 Oner 拍 Vlog 的樣子，超像 50 歲老爸！"],
    [7.8, 11.5, "他就這樣舉著相機，根本在看自己兒子過生日！"],
]
s["note"] = "【第 1 章 13.5s 原聲＋視覺加工】已於 3.8–12.2s 加右後方 Oner 黃框＋右上 2.4x 放大特寫子畫面（避開右上出處條）"

# C1-6: verified dk_834s.jpg -> Untara + T1 Head Coach + Peyz (NO Faker!)
s = by_id["C1-6"]
s["url"] = "data/cache/redbull_1206/DK-uYJQBbbE.mp4"
s["start"] = 830.0
s["end"] = 837.5
s["note"] = "【第 1 章收束 7.5s 非轉播實景｜已抽格查核】Untara＋T1 總教練（784s 韓字確認監督）＋Peyz 西班牙餐廳聚餐（原 856s 無 Faker，已改寫觀點並換三人同框鏡頭）"
s["callout"] = {
    "text": "熊博士觀點｜推論：從舞台慶生跟拍到賽前和 Untara、總教練聚餐，Peyz 融入團隊相當自在",
    "at": 0.4,
    "dur": 6.6,
    "color": "3B82F6",
    "y": 0.14,
}

# C2-1: local fJngvO5dr-0, 277.5-280.0s strictly before 280.0s f-word; KC hovered Teemo (NOT banned!)
s = by_id["C2-1"]
s["url"] = "data/cache/redbull_1206/fJngvO5dr-0.mp4"
s["start"] = 277.5
s["end"] = 280.0
s["chapter"] = "首戰對 KC 亮提摩挑釁，Faker 改打輔助波比？"
s["note"] = "【第 2 章 2.5s 原聲｜已抽格與 listen.py 驗證】Match 4 選角 KC 中路 kyeahoo 亮出提摩挑釁 Untara（非 Ban 提摩），Caedrel 驚呼；嚴格停 280.0s 避開 280.0–286.0s 髒話"
s["source_text"] = "Caedrel: 'They took his Teemo!'"
s["subs"] = [[277.7, 279.9, "（Caedrel）他們竟然搶了他的提摩！"]]
s["callout"] = {"text": "Ch.2 第一戰 T1 vs KC｜KC 選角亮提摩挑釁！", "at": 0.2, "dur": 2.2, "color": "E11D48", "y": 0.14}

# C2-2: local fJngvO5dr-0, 287.2-292.0s strictly after 286.0s f-word
s = by_id["C2-2"]
s["url"] = "data/cache/redbull_1206/fJngvO5dr-0.mp4"
s["start"] = 287.2
s["end"] = 292.0
s["note"] = "【第 2 章 4.8s 原聲｜已 listen.py 驗證】跳過 280.0–286.0s 髒話後接 Caedrel 替 Untara 抱不平「我要告他們！」"
s["subs"] = [[287.8, 291.8, "（Caedrel）不行，我要替我偶像討公道，我要告他們！"]]

# C2-3: local fJngvO5dr-0, faithful translation to listen.py output
s = by_id["C2-3"]
s["url"] = "data/cache/redbull_1206/fJngvO5dr-0.mp4"
s["start"] = 338.5
s["end"] = 357.5
s["source_text"] = (
    "Caedrel: 'Imagine playing AD Carry and your support is Faker... Maybe it's Jhin support, Faker AD Carry Poppy. "
    "What do you mean KC tryhard? They're all off-role. I think Rekkles can never ever ever say anything to his support "
    "this game. It's impossible. It's Faker on the support. There's nothing you can say. Impossible.'"
)
s["subs"] = [
    [339.0, 342.8, "（Caedrel）想像一下你打 AD，結果你的輔助是 Faker！"],
    [342.9, 345.7, "還是其實是燼輔助、Faker 打 AD 波比？"],
    [345.8, 348.4, "什麼叫 KC 很認真？他們也全員換位啦！"],
    [348.5, 353.5, "我覺得 Rekkles 這場一輩子都不敢對輔助說半句話"],
    [353.6, 357.4, "根本不可能，那可是 Faker 打輔助欸，完全沒話好講！"],
]

# C2-4: local fJngvO5dr-0 1287.0-1300.5s (13.5s, verified clean audio + KC 39-28 T1 Nexus explosion + Caedrel clapping)
s = by_id["C2-4"]
s["url"] = "data/cache/redbull_1206/fJngvO5dr-0.mp4"
s["source_url"] = "https://www.youtube.com/watch?v=fJngvO5dr-0"
s["credit"] = "MoreCaedrel / Red Bull Esports"
s["start"] = 1287.0
s["end"] = 1300.5
s["note"] = "【第 2 章 13.5s 原聲｜已抽格與 listen.py 驗證】Match 4 終局 34:28 KC 39–28 拆爆主堡＋Caedrel 鼓掌笑虧算國際賽勝場"
s["source_text"] = (
    "Caedrel: 'GG!' Caster: 'It's done! There we go! The first victory of Europe over T1!' "
    "Caedrel: 'I mean, we'll count that on international wins, right? Surely.'"
)
s["subs"] = [
    [1287.2, 1289.2, "（Caedrel）GG！"],
    [1289.3, 1293.0, "（主播）結束了！KC 拿下來了！"],
    [1293.2, 1297.0, "歐洲隊對 T1 的首場勝利！"],
    [1297.2, 1300.3, "（Caedrel 笑虧）這場應該算進國際賽勝場吧？一定算吧！"],
]
s["callout"] = {"text": "Match 4 終場｜T1 0–1 KC（擊殺 28–39）", "at": 1.0, "dur": 5.5, "color": "E11D48", "y": 0.14}

# C3-3a: specify T-O-N-E-W
s = by_id["C3-3a"]
s["callout"] = {"text": "G2 Ban 位藏彩蛋：字母拼出 T-O-N-E-W（T1 W）", "at": 0.8, "dur": 5.5, "color": "F59E0B", "y": 0.14}

# C3-3b: use visual-enhanced T-O-N-E-W highlighted clip
s = by_id["C3-3b"]
s["url"] = "data/work/redbull_funny_long/c3_3b_bans_t1w.mp4"
s["start"] = 0.0
s["end"] = 8.0
s["note"] = "【第 3 章 8.0s 原聲＋視覺加工】已抽格確認 G2 五 Ban（Talon/Olaf/Nunu/Ekko/Warwick）並於 0.3–7.6s 加紅框與黃字 T O N E W 標註"
s["source_text"] = "Caedrel: 'The bans from G2 spell T1 W... Look guys, I'm sorry, we're not smart enough. Oh my god.'"
s["subs"] = [
    [0.2, 2.8, "（Caedrel）G2 的 Ban 位竟然拼出 T1 W……"],
    [4.4, 7.8, "各位抱歉，是我們不夠聰明，我的天啊！"],
]

# C3-4: use visual-enhanced kill banner box clip & align with C3-2 T1 Caps
s = by_id["C3-4"]
s["url"] = "data/work/redbull_funny_long/c3_4_kill_banner.mp4"
s["start"] = 0.0
s["end"] = 19.5
s["note"] = "【第 3 章 19.5s 原聲＋視覺加工】已抽格確認畫面橫幅字樣為「G2 Caps has slain G2 Hans Sama!」（進遊戲 ID 仍為 G2 Caps，與 C3-2 賽前登入 T1 Caps 形成笑點），於 5.0–9.5s 加紅框強調"
s["subs"] = [
    [3.5, 9.0, "（主播）Hans Sama 也倒了！"],
    [9.5, 12.7, "牛頭拿下雙殺！他隨時可以轉打輔助欸！"],
    [13.5, 19.0, "（Caedrel）我覺得 G2 搞混了啦，因為頭上寫著 G2 Caps，還以為是自己人！"],
]
s["callout"] = {"text": "進遊戲 ID 還是 G2 Caps：G2 Caps 擊殺 G2 Hans Sama！", "at": 5.0, "dur": 6.0, "color": "E11D48", "y": 0.14}

# T3: Section 20 Point 1 selfie wording
s = by_id["T3"]
s["end"] = 7.0
s["chapter"] = "壓軸對 KOI：12 殺雷葛爾＋對手比賽中衝去跟 Faker 自拍！"
s["say"] = "壓軸對KOI，Faker拿出打野雷葛爾，中途對手竟然衝去跟Faker自拍！"

# C5-3: use visual-enhanced selfie box clip + Section 20 Point 1 (remove 猜測問)
s = by_id["C5-3"]
s["url"] = "data/work/redbull_funny_long/c5_3_selfie_box.mp4"
s["start"] = 0.0
s["end"] = 24.1
s["note"] = "【第 5 章 24.1s 原聲＋視覺加工】已於 8.4–11.2s 加自拍貼文紅框；依第二十節第 1 點拿掉「猜測」標籤並更新為「對手比賽中衝去跟 Faker 自拍」；嚴格停 60.6s 避開 61.0–62.0s 髒話"
s["subs"] = [
    [0.4, 3.3, "（Caedrel）Jojo 對線還在滑手機，他在滑 TikTok 嗎？"],
    [6.2, 10.7, "等等！他跟 Faker 自拍了？！啥？！"],
    [12.7, 15.0, "他殺完 Faker 後衝去找他自拍嗎？"],
    [18.2, 21.1, "不可能吧！那是上一場的吧？"],
    [21.3, 24.0, "那是 40 秒前發的欸！！"],
]
s["callout"] = {"text": "Jojopyun 比賽中衝去跟 Faker 自拍！", "at": 8.4, "dur": 6.5, "color": "E11D48", "y": 0.14}
s["sfx"] = [{"name": "boom", "at": 8.4}]

# C5-5: Section 20 Point 4 (explicitly tag Caedrel 開玩笑)
s = by_id["C5-5"]
s["subs"][4] = [248.0, 255.8, "（Caedrel 開玩笑）在主堡前跳舞會被 Riot 永久封鎖喔，新規定啦！"]

# C6-2: Section 20 Point 3 (faithful translation WITHOUT 氣氛)
s = by_id["C6-2"]
s["subs"][1] = [302.1, 304.2, "（官方翻譯）我覺得這裡比世界賽還棒！"]

PLAN.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")

# Print quick audit
tot = sum(seg["end"] - seg["start"] for seg in item["segments"])
orig = sum(seg["end"] - seg["start"] for seg in item["segments"] if not seg.get("mute") and seg["id"] != "OUTRO")
narr_chars = sum(len(seg.get("say") or "") for seg in item["segments"])
print(f"Updated plan OK! Segments={len(item['segments'])}, Total={tot:.1f}s ({int(tot//60)}:{tot%60:04.1f}), "
      f"OrigAudio={orig:.1f}s ({orig/tot*100:.1f}%), NarrChars={narr_chars}")
for seg in item["segments"]:
    p = ROOT / seg["url"]
    assert p.exists(), f"Missing local file: {seg['id']} -> {p}"
print("All 38 segment local files verified EXISTS!")
