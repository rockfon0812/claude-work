"""套用 data/pipeline_kr/2026-12-06/fix_W49_long_1.md 修改單，將 W49 長片 plan 升級為 v2。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / "data" / "plans" / "2026-12-07_redbull-funny-long.json"
BACKUP = ROOT / "data" / "work" / "redbull_funny_long" / "plan_v1_backup.json"

assert BACKUP.exists(), "必須先備份 v1 plan 至 plan_v1_backup.json！"

items = json.loads(BACKUP.read_text(encoding="utf-8-sig"))
item = items[0]

# 更新縮圖標記：V2 主推、V1 字移下不壓 Caps 下巴、V3 保留
for tv in item.get("_thumbnail_variants", []):
    if tv["id"] == "V1":
        tv["visual"] = "備選：舞台左右分割畫面，下方純暗帶＋亮黃頂線，亮黃大字「借將贏球」移至暗帶內完全不壓 Caps 下巴。"
    elif tv["id"] == "V2":
        tv["visual"] = "主推（thumbnail.png）：左半放大 45.5s 曝光的 Jojopyun 與 Faker 戴耳機比讚自拍貼文，右半放大 58.0s Caedrel 目瞪口呆張嘴震驚表情；白字配警戒紅粗外框置下方暗紅帶不壓臉。"

# 必修 4：全片 bgm_volume 0.68 -> 0.45
item["bgm_volume"] = 0.45

# 必修 6：全域確認「萬人」改「全場」（保留「幫 Faker 打輔助」不採用刪除）
item["description"] = item["description"].replace("萬人", "全場")
item["_role"] = item["_role"] + "｜v2（依 fix_W49_long_1.md 修改單：刪開頭冷段 H4a/C1-1＋H4b 4s、H1 第 0 格疊自拍、C4-3/C4-4/C5-5/C6-2b 視訊框 2.4x 子母畫面、C3-4 7 條新字幕、C6-2 拆兩段 Faker 韓文 vol 2.0＋bgm 0.45、C3-6 縮 5s 加 whoosh、無出處人數改全場、C5-5 僅寫打假賽、Ban 位跳字改 T-ONE-W＝T1 贏？、縮圖 V2 主推＋V1 不壓下巴）"

old_segs = item["segments"]
new_segs: list[dict] = []

for seg in old_segs:
    sid = seg["id"]

    # 必修 1：刪掉 H4a 與 C1-1
    if sid in ("H4a", "C1-1"):
        continue

    # 必修 6：H1 改用第 0 格先疊自拍的預合成檔
    if sid == "H1":
        seg["url"] = "data/work/redbull_funny_long/h1_selfie_first.mp4"
        seg["start"] = 0.0
        seg["end"] = 5.0
        seg["subs"] = [
            [0.2, 1.7, "（Caedrel）等等！"],
            [2.0, 3.7, "他跟 Faker 自拍了？！"],
            [3.7, 4.9, "啥？！"],
        ]
        seg["note"] = "【冷開場 0:00–0:05｜5.0s 原聲＋加工】第 0 格即疊 Jojopyun×Faker 自拍貼文＋boom 音效，2.1s 接原片滑入自拍（埋 Loop 1）"
        new_segs.append(seg)
        continue

    # 必修 1：H4b 只留 4 秒，陣容跳字移到此，刪全片地圖條
    if sid == "H4b":
        seg["start"] = 388.0
        seg["end"] = 392.0
        seg["note"] = "【極簡背景 4.0s 非轉播實景】機場保母車旁微笑的 Faker，純視覺跳字標本次陣容（0:24.5 進第 1 章）"
        seg["callout"] = {
            "text": "本次陣容：Untara／Oner／Faker\n下路搭檔：Peyz／Rekkles",
            "at": 0.3,
            "dur": 3.4,
            "color": "22C55E",
            "y": 0.14,
        }
        seg["sfx"] = [{"name": "riser", "at": 2.4}]
        new_segs.append(seg)
        continue

    # 必修 1 & 6：Ch.1 的 chapter 與章節跳字移到 C1-2；「萬人」改「全場」
    if sid == "C1-2":
        seg["chapter"] = "全場幫 Peyz 慶生，Oner 在角落幹嘛？"
        seg["callout"] = {
            "text": "Ch.1 全場幫 Peyz 慶生\n角落出現 50 歲老爸？",
            "at": 0.4,
            "dur": 5.5,
            "color": "22C55E",
            "y": 0.14,
        }
        new_segs.append(seg)
        continue

    # 必修 6：3:00 Ban 位跳字改更好懂
    if sid == "C3-3a":
        seg["callout"]["text"] = "G2 Ban 位藏彩蛋：\nT-ONE-W＝T1 贏？"
        new_segs.append(seg)
        continue

    # 必修 3：C3-4 依複審紀錄 7 條新字幕與時間碼重寫（紅框與跳字不動）
    if sid == "C3-4":
        seg["subs"] = [
            [0.4, 5.3, "（主播）對面衝進來，Caps 看起來要被秒了……"],
            [5.4, 7.3, "一個！Hans Sama 也倒了！"],
            [7.4, 10.3, "兩個！Caps！嘿 Caps！"],
            [10.4, 12.3, "牛頭拿下雙殺！牛奶好喝嗎？"],
            [12.4, 13.7, "他隨時可以轉打輔助欸！"],
            [13.8, 16.8, "（Caedrel）我覺得 G2 搞混了，因為頭上寫著 G2 Caps"],
            [16.8, 19.0, "還以為是自己人，想把人頭讓給他！"],
        ]
        new_segs.append(seg)
        continue

    # 必修 5：C3-6 縮短為 5 秒，跳字出現時加 whoosh
    if sid == "C3-6":
        seg["start"] = 182.0
        seg["end"] = 187.0
        seg["callout"]["at"] = 0.6
        seg["callout"]["dur"] = 4.0
        seg["sfx"] = [{"name": "whoosh", "at": 0.6}]
        seg["note"] = "【第 3 章緩衝 5.0s 靜音進場實景】Rekkles 巴塞隆納登場受全場歡呼，縮至 5s 並加 whoosh 銜接第 4 章"
        new_segs.append(seg)
        continue

    # 必修 2：C4-3 改用 2.4x 視訊框子母畫面預合成檔
    if sid == "C4-3":
        seg["url"] = "data/work/redbull_funny_long/c4_3_cam_pip.mp4"
        seg["start"] = 0.0
        seg["end"] = 27.5
        seg["subs"] = [
            [0.3, 5.7, "（Caedrel）哎喲喂看看誰來了！這不是 T1 的新輔助嗎！"],
            [8.1, 12.7, "等一下我調小音量，聽得到嗎？遊戲聲會太大嗎？"],
            [13.4, 16.3, "兄弟，跟 T1 一起打是什麼感覺？語音都在講什麼？你會韓文嗎？"],
            [16.4, 24.0, "（Caps）不會啊！賽前我還有問幾句，像是「我有線權」怎麼講……"],
            [24.1, 27.3, "（Caedrel）結果上場全忘了？（Caps）對哈哈哈！"],
        ]
        seg["callout"]["y"] = 0.13
        seg["note"] = "【第 4 章 27.5s 原聲＋2.3x 子母畫面加工】Caps 坐上 Caedrel 實況台受訪，左下雙人視訊框放大 2.3x 置中主位（不鏡像、不改速、保留原浮水印）"
        new_segs.append(seg)
        continue

    # 必修 2：C4-4 改用 2.4x 視訊框子母畫面預合成檔
    if sid == "C4-4":
        seg["url"] = "data/work/redbull_funny_long/c4_4_cam_pip.mp4"
        seg["start"] = 0.0
        seg["end"] = 23.5
        seg["subs"] = [
            [1.0, 6.3, "（Caps）老實說大部分時候有點難懂，我根本不知道要不要打小龍"],
            [6.5, 10.7, "大家位置散來散去，就只能跟著感覺走……"],
            [10.8, 15.3, "完全就是純粹靠感覺（pure vibes）在玩！"],
            [15.7, 23.0, "不過 Faker 英文其實滿不錯的，特別是賽前討論選角的時候。"],
        ]
        seg["callout"]["y"] = 0.13
        seg["note"] = "【第 4 章 23.5s 原聲＋2.3x 子母畫面加工】Caps 笑認純粹靠感覺（pure vibes），左下雙人視訊框放大 2.3x 置中主位＋熊博士觀點 #2"
        new_segs.append(seg)
        continue

    # 必修 2 & 6：C5-5 前 22.5s (222.5–245.0s) 加 2.4x 子母畫面；刪「（買分）」；末句改「我的天啊！」
    if sid == "C5-5":
        seg["url"] = "data/work/redbull_funny_long/c5_5_cam_pip.mp4"
        seg["start"] = 0.0
        seg["end"] = 38.5
        seg["subs"] = [
            [0.5, 3.7, "（Caedrel）Faker 的雷葛爾也太扯了吧！"],
            [4.3, 11.0, "（Caps 開玩笑自嘲）我剛剛就在想，要是我幫 T1 打 10 分鐘 0/5 才 3 等"],
            [11.1, 16.0, "大家會不會以為我在打假賽啊！"],
            [16.1, 22.0, "「我加入 T1 然後開始瘋狂送頭」，經典歐洲體驗！"],
            [25.5, 33.3, "（Caedrel 開玩笑）在主堡前跳舞會被 Riot 永久封鎖喔，新規定啦！"],
            [36.0, 38.3, "我的天啊！"],
        ]
        seg["note"] = "【第 5 章 38.5s 原聲＋前 22.5s 2.4x 子母畫面加工】Caps 自嘲打假賽時放大雙人視訊框，22.5s 後還原主堡跳舞與 31–25 拆爆主堡（回收 Loop 4）"
        new_segs.append(seg)
        continue

    # 必修 2 & 4：C6-2 拆成 C6-2a（297.5–304.6s，vol 2.0）＋C6-2b（304.6–312.5s，vol 1.0＋Caedrel 2.4x 放大）
    if sid == "C6-2":
        c6_2a = {
            "id": "C6-2a",
            "url": "data/cache/redbull_1206/Glj5DQ5jNOY.mp4",
            "source_url": "https://www.youtube.com/watch?v=Glj5DQ5jNOY",
            "start": 297.5,
            "end": 304.6,
            "volume": 2.0,
            "credit": "Caedrel Clips / Red Bull Esports",
            "transition": "cut",
            "note": "【第 6 章 7.1s 原聲｜volume 2.0】Faker 韓文原聲「월즈 때보다 좋은 것 같습니다」＋官方翻譯「I feel like this is better than Worlds.」，拉高音量不被配樂蓋過",
            "source_text": "Faker (ko): '월즈 때보다 좋은 것 같습니다.' Translator: 'I feel like this is better than Worlds.'",
            "subs": [
                [298.8, 301.8, "（Faker 韓文原聲）感覺比世界賽的時候還要好。"],
                [302.1, 304.2, "（官方翻譯）我覺得這裡比世界賽還棒！"],
            ],
        }
        c6_2b = {
            "id": "C6-2b",
            "url": "data/work/redbull_funny_long/c6_2b_caedrel_pip.mp4",
            "source_url": "https://www.youtube.com/watch?v=Glj5DQ5jNOY",
            "start": 0.0,
            "end": 7.9,
            "volume": 1.0,
            "credit": "Caedrel Clips / Red Bull Esports",
            "transition": "cut",
            "note": "【第 6 章 7.9s 原聲＋2.4x 子母畫面加工｜volume 1.0】Caedrel 左上視訊框放大 2.4x 置中看清嚇傻表情＋熊博士觀點 #3",
            "source_text": "Caedrel: 'Hey, what the hell?! Yo, Faker saying this is better than Worlds! Oh my god!'",
            "subs": [
                [0.2, 4.6, "（Caedrel 嚇傻）欸什麼鬼？！Faker 竟然說這比世界賽還棒？！"],
                [4.9, 7.6, "我的天啊！我的天啊！"],
            ],
            "callout": {
                "text": "熊博士觀點｜推論：零勝負壓力\n讓 Faker 與歐洲觀眾都玩得更放鬆",
                "at": 0.9,
                "dur": 6.5,
                "color": "3B82F6",
                "y": 0.13,
            },
            "sfx": [{"name": "boom", "at": 0.2}],
        }
        new_segs.extend([c6_2a, c6_2b])
        continue

    # 建議小修：N4「二零二七」改「2027」，字幕顯示數字
    if sid == "E1a":
        seg["say"] = "你最愛哪一幕？留言選A借將、B自拍、C慶生偷拍。點旁邊看下一支，訂閱熊博士追2027 LCK！"
        new_segs.append(seg)
        continue

    new_segs.append(seg)

# 全段清掃「萬人」->「全場」（含 note / callout / subs / chapter）
for seg in new_segs:
    for k in ("note", "chapter", "source_text"):
        if isinstance(seg.get(k), str):
            seg[k] = seg[k].replace("萬人", "全場")
    if isinstance(seg.get("callout"), dict) and isinstance(seg["callout"].get("text"), str):
        seg["callout"]["text"] = seg["callout"]["text"].replace("萬人", "全場")
    if isinstance(seg.get("subs"), list):
        for s in seg["subs"]:
            if isinstance(s, list) and len(s) >= 3 and isinstance(s[2], str):
                s[2] = s[2].replace("萬人", "全場")

item["segments"] = new_segs

# 檢核所有 callout 行寬 <= 16.0 全形字且零「萬人」、零「買分」
def line_width(s: str) -> float:
    return sum(0.55 if ord(c) < 128 else 1.0 for c in s)

for seg in new_segs:
    c = seg.get("callout")
    if isinstance(c, dict):
        for ln in c["text"].split("\n"):
            w = line_width(ln)
            assert w <= 16.0, f"Callout too wide ({w:.1f}): {seg['id']} -> {ln}"

raw = json.dumps(items, ensure_ascii=False, indent=1)
assert "萬人" not in raw, "殘留「萬人」！"
assert "買分" not in raw, "殘留「買分」！"
assert "幫 Faker 打輔助" in item["description"], "誤刪「幫 Faker 打輔助」！"

PLAN.write_text(raw, encoding="utf-8")

# 印出預計章節時間與總長
t = 0.0
print(f"Total segments: {len(new_segs)}")
for seg in new_segs:
    dur = float(seg["end"]) - float(seg["start"])
    if seg.get("chapter"):
        mm, ss = divmod(int(round(t)), 60)
        print(f"  CHAPTER {mm}:{ss:02d} ({t:.1f}s) [{seg['id']}] {seg['chapter']}")
    t += dur
mm, ss = divmod(int(round(t)), 60)
print(f"Estimated total length: {mm}:{ss:02d} ({t:.1f}s)")
