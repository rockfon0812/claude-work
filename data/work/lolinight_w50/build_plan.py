"""W50 長片《롤리나잇》T1 名場面：產生 data/plans/2026-12-05_lolinight-long.json
改分鏡改這支再跑：.venv\\Scripts\\python.exe -X utf8 data\\work\\lolinight_w50\\build_plan.py
秒數＝原片秒數（Ep.71／Ep.59 各自的時間軸）；字幕寫在片段內（兩集秒數重疊，不能用 item 層 subs）。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
E71 = "https://www.youtube.com/watch?v=P6XNKpeJQvs"
E59 = "https://www.youtube.com/watch?v=ECnI3TT9jYA"
CR = {71: "LCK 官方節目 LoLLy night Ep.71（2026-05 播出）", 59: "LCK 官方節目 LoLLy night Ep.59（2025-08 播出）"}
NAME, RED, GREEN = "7FDBFF", "FF6B6B", "official"
COVER = 0.28   # 預錄段：霧化下緣 28%，蓋掉原片燒錄的韓文字卡，中文字幕才不會疊在韓文上


def seg(ep, s, e, subs=(), note="", src="", callout=None, **kw):
    d = {"url": E71 if ep == 71 else E59, "start": s, "end": e, "credit": CR[ep], "transition": "cut",
         "note": note, "source_text": src or "見 subs"}
    if subs:
        d["subs"] = [[a, b, t] for a, b, t in subs]
    if callout:
        text, at, dur, color, y = callout
        d["callout"] = {"text": text, "at": at, "dur": dur, "color": color, "y": y}
    d.update(kw)
    return d


S = []
# ---------------- 冷開場（全原聲 3 句）＋開場旁白 ----------------
S.append(seg(71, 2841.0, 2846.4, [(2841.1, 2843.2, "（Faker）總覺得我現在肚子好餓"),
                                  (2843.2, 2846.3, "感覺會請我吃炸雞配飯，應該會吃得很香")],
             "預錄 Faker 正面特寫（淺綠背景，左下現場子母畫面）", cover_subs=COVER, volume=2.4,
             chapter="三句原聲：T1 選手到底說了什麼？", sfx=[{"name": "boom", "at": 0.0}]))
S.append(seg(71, 3024.0, 3029.6, [(3024.2, 3027.3, "（Doran）那人數剛好，我也……"),
                                  (3028.1, 3029.5, "（主持）人數哪裡剛好啦！")],
             "現場全景：左 Doran 舉麥、右女主持笑到趴桌", zoom=1.3, focus_y=0.45,
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 3230.6, 3233.5, [(3230.7, 3232.5, "（Faker）今天感覺像在開聽證會"),
                                  (3232.5, 3233.4, "（主持）聽證會？")],
             "Ep.59 現場：雙人鏡頭切 Faker 單人特寫苦笑", sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 3255.6, 3265.0, note="Ep.59 尾聲觀眾席大全景（靜音，旁白 #1）", src="靜音（旁白）", mute=True,
             fx="zoomin", transition="flash",
             say="黃仁勳請吃炸雞，居然輸給漢江？T1兩集節目的爆笑名場面，一次看完。",
             callout=("兩集名場面", 0.4, 2.6, None, 0.2), sfx=[{"name": "riser", "at": 6.6}]))

# ---------------- 第 1 章：Ep.71 三選一 ----------------
S.append(seg(71, 2806.0, 2811.6, [(2806.1, 2809.6, "（Keria）去漢江玩、叫外送來吃的"),
                                  (2809.6, 2811.6, "張員瑛、Karina、薛侖、Yuna")],
             "三分割（Keria／Oner／Faker）→ Keria 唸選項①（右下四位女團成員頭像）", cover_subs=COVER, volume=1.2,
             transition="flash", chapter="黃仁勳炸雞 vs 漢江外送，T1 怎麼選？",
             callout=("Keria", 2.8, 2.4, NAME, 0.62)))
S.append(seg(71, 2811.6, 2816.6, [(2811.6, 2814.1, "（Oner）一起衝全世界組隊排位第一的"),
                                  (2814.1, 2816.6, "Faker、Caps、Knight、APA")],
             "預錄 Oner 唸選項②（右下四位選手頭像）", cover_subs=COVER, volume=1.2,
             callout=("Oner", 0.3, 2.2, NAME, 0.62)))
S.append(seg(71, 2816.6, 2824.6, [(2816.6, 2819.1, "（Faker）說有好消息、晚上一起吃炸雞的"),
                                  (2819.1, 2822.4, "（四位會長：李在鎔、鄭義宣、崔泰源、黃仁勳）"),
                                  (2822.4, 2824.6, "（PD）三組裡你選了哪一組？")],
             "預錄 Faker 唸選項③（右下四位會長頭像）→ PD 提問字卡", cover_subs=COVER, volume=1.2,
             callout=("Faker", 0.3, 2.2, NAME, 0.62)))
S.append(seg(71, 2824.6, 2837.2, [(2824.9, 2827.4, "（Keria）我要去「有好消息、吃炸雞」那組"),
                                  (2827.4, 2830.1, "我的人生價值觀是以成長為目標"),
                                  (2830.1, 2833.6, "會長們都是很成功的人"),
                                  (2833.6, 2837.1, "跟他們聊天，應該能學到一些東西")],
             "預錄 Keria 認真回答（2833 起右下四會長頭像）", cover_subs=COVER, volume=1.3,
             callout=("Keria：選會長組", 0.6, 2.2, None, 0.62)))
S.append(seg(71, 2837.2, 2847.0, [(2837.2, 2841.1, "（Faker）我選「有好消息、晚上吃炸雞」"),
                                  (2841.1, 2843.2, "總覺得我現在肚子好餓"),
                                  (2843.2, 2846.2, "感覺會請我吃炸雞配飯，應該會吃得很香")],
             "預錄 Faker 選炸雞組、一臉正經喊餓（留 0.8 秒）", cover_subs=COVER, volume=2.4,
             callout=("理由：肚子餓", 6.2, 2.2, RED, 0.62)))
S.append(seg(71, 2879.9, 2883.1, [(2880.1, 2883.1, "（Doran）Oner 應該會想去漢江")],
             "現場：左 Doran 拿麥回答、右 Peyz", callout=("Doran（當時 T1 上路）", 0.2, 2.8, NAME, 0.64),
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(71, 2883.1, 2888.4, [(2883.1, 2886.1, "（主持）去漢江玩、叫外送的"),
                                  (2886.1, 2888.3, "「張卡薛瑜」這組？")],
             "現場 Doran 笑 → 切兩位主持"))
S.append(seg(71, 2913.3, 2916.4, [(2913.6, 2915.6, "（主持）正解！")],
             "兩位主持喊正解、大笑", callout=("正解", 0.3, 1.6, GREEN, 0.64),
             sfx=[{"name": "ding", "at": 0.3}]))
S.append(seg(71, 2921.2, 2946.2, [(2921.5, 2923.5, "（Oner）我選……第一個"),
                                  (2924.0, 2925.6, "（PD 字卡：有什麼特別的理由嗎？）"),
                                  (2925.6, 2926.6, "（Oner）特別的理由？哈哈"),
                                  (2926.6, 2927.6, "（Oner）這什麼啦"),
                                  (2927.6, 2929.9, "（Oner）不過我是喜歡漢江啦"),
                                  (2929.9, 2932.2, "也更喜歡漢江"),
                                  (2932.2, 2936.2, "氣氛很好，壓力好像都會飛走"),
                                  (2936.2, 2939.2, "絕對只有加分，所以選漢江"),
                                  (2939.2, 2941.2, "（PD）去漢江要叫什麼外送？"),
                                  (2941.2, 2945.3, "（Oner）就……那幾位想吃的")],
             "預錄 Oner 亮答案卡「A. 장카설유」→ 被問理由笑場 → 硬拗喜歡漢江 → 笑答外送（留 0.9 秒）",
             cover_subs=COVER, transition="flash", callout=("理由：喜歡漢江", 7.6, 2.4, RED, 0.62), volume=2.0,
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(71, 2970.8, 2982.6, [(2971.2, 2973.2, "（Doran）彈性積分第一好像也不錯"),
                                  (2973.2, 2976.6, "Faker、Caps、Knight、APA"),
                                  (2977.2, 2981.4, "還能學一點中路，應該會很好玩")],
             "現場：左 Doran 拿麥選世界五排、右 Peyz 低頭笑", callout=("記住這句話", 6.6, 2.2, RED, 0.66),
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(71, 3001.2, 3014.0, [(3001.2, 3002.2, "（主持）Peyz 呢？"),
                                  (3002.2, 3005.2, "（Peyz）我應該會去漢江"),
                                  (3006.2, 3007.2, "（主持）Peyz 也喜歡漢江嗎？"),
                                  (3007.2, 3009.6, "（Peyz）對，我喜歡漢江"),
                                  (3011.2, 3013.4, "（主持）去漢江要吃什麼外送？")],
             "現場：雙人 → Peyz 單人特寫、面無表情", callout=("Peyz", 2.6, 2.2, NAME, 0.64),
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(71, 3014.0, 3021.0, [(3016.8, 3019.4, "（Peyz）那幾位想吃的吧……")],
             "Peyz 特寫：停頓、複讀 Oner 的答案、偷笑（留 0.9 秒）",
             callout=("跟 Oner 同一個答案", 3.0, 2.4, RED, 0.66)))
S.append(seg(71, 3021.0, 3034.0, [(3021.2, 3022.2, "（主持）跟 Oner 一起去就好啦"),
                                  (3024.2, 3027.3, "（Doran）那人數剛好，我也……"),
                                  (3028.1, 3029.3, "（主持）人數哪裡剛好！"),
                                  (3029.3, 3030.3, "還少一個人！"),
                                  (3031.2, 3034.0, "還要再一個，要帶誰去？")],
             "現場全景：Doran 舉麥叛變 → 女主持笑趴桌 → 男主持指他", zoom=1.3, focus_y=0.45,
             callout=("剛剛還說要學中路", 3.4, 2.4, RED, 0.7), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(71, 3034.0, 3049.0, [(3034.2, 3036.2, "（Doran）相赫哥……我們有交情嘛"),
                                  (3036.2, 3038.2, "（主持）連 Faker 都拉進來！"),
                                  (3038.2, 3040.2, "Faker、Oner，然後把 Keria 留下"),
                                  (3042.2, 3046.2, "Keria 說要去吃炸雞嘛，叫他去那邊"),
                                  (3047.2, 3048.6, "太好了！")],
             "現場全景：Doran 拉 Faker、全場大笑 → 切兩位主持（留 1.0 秒）", zoom=1.3, focus_y=0.45,
             callout=("Keria：一個人去吃炸雞", 4.4, 2.6, RED, 0.7)))

# ---------------- 第 2 章：Ep.59 競技場（2025-08） ----------------
S.append(seg(59, 2618.6, 2627.4, note="Ep.59 現場大全景（靜音，旁白 #2）", src="靜音（旁白）", mute=True,
             zoom=1.3, focus_y=0.45, fx="zoomin", transition="flash", bgm="funny/Sneaky Snitch",
             chapter="為什麼隊友不想跟 Faker 打競技場？",
             say="時間倒回2025年8月。Doran說，打競技場誰都可以，就是要避開Faker。", cover_subs=0.32,
             callout=("2025 年 8 月的節目", 2.0, 2.8, None, 0.18), sfx=[{"name": "riser", "at": 0.0}]))
S.append(seg(59, 2530.2, 2541.0, [(2530.4, 2532.4, "（PD）競技場想跟哪位隊友一起打？"),
                                  (2532.4, 2536.9, "（Doran）大家都可以，但相赫哥要避開一下"),
                                  (2536.9, 2540.9, "（現場）咦？為什麼？")],
             "預錄 Doran（藍色電競房，左下現場子母畫面）", cover_subs=COVER,
             callout=("Doran（當時 T1 上路）", 2.4, 2.8, NAME, 0.62), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2541.0, 2545.6, [(2541.0, 2545.4, "（主持）Doran 不想跟 Faker 打競技場的理由是？")],
             "現場全景：右側兩位主持出題、左 Oner 與 Faker", zoom=1.3, focus_y=0.45))
S.append(seg(59, 2555.6, 2565.0, [(2555.9, 2558.9, "（主持）Faker，你自己說！"),
                                  (2558.9, 2561.9, "（Faker）因為我愛下指導棋！"),
                                  (2562.9, 2564.9, "（主持）不對，但很接近！")],
             "現場全景 → Faker 單人特寫拿麥搶答", callout=("本人自爆：愛下指導棋", 3.6, 2.4, RED, 0.66),
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2568.4, 2577.6, [(2568.9, 2570.9, "（主持）Oner，答案是？"),
                                  (2570.9, 2574.0, "（Oner）一直怪隊友！"),
                                  (2574.9, 2576.9, "（主持）正解！")],
             "現場 Oner 單人特寫笑著搶答 → Faker 特寫", callout=("正解", 6.6, 1.6, GREEN, 0.66),
             sfx=[{"name": "ding", "at": 6.6}]))
S.append(seg(59, 2581.0, 2592.0, [(2581.2, 2586.5, "（Doran）相赫哥老是怪別人，怪同隊的"),
                                  (2586.5, 2588.5, "（PD）他是怎麼怪別人的？"),
                                  (2588.5, 2591.6, "（Doran）明明是一起打爛，卻一直只怪我")],
             "預錄 Doran 揭曉（原片下緣韓文字卡已霧化）", cover_subs=COVER, sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2594.4, 2604.4, [(2594.5, 2596.5, "（Gumayusi）相赫哥很愛下指導棋"),
                                  (2597.5, 2600.5, "「這隻英雄就該選這個增幅」"),
                                  (2600.5, 2602.5, "「這件裝備就該出」"),
                                  (2602.5, 2604.4, "很常這樣指導")],
             "預錄 Gumayusi（藍色電競房）", cover_subs=COVER,
             callout=("Gumayusi（當時 T1 下路）", 0.3, 2.8, NAME, 0.62)))
S.append(seg(59, 2604.4, 2616.4, [(2604.5, 2608.5, "（Keria）Oner 雙排競技場時也很雙標"),
                                  (2608.5, 2611.5, "覺得自己沒打好，就先放大音量"),
                                  (2611.5, 2614.4, "覺得大聲的人比較有利"),
                                  (2614.4, 2616.3, "馬上開始搞政治")],
             "預錄 Keria → 2614 插入 Oner 拍臉的參考畫面", cover_subs=COVER,
             callout=("Keria", 0.3, 2.0, NAME, 0.62)))
S.append(seg(59, 2627.4, 2648.6, [(2627.5, 2631.5, "（主持）Faker 以後還想跟 Doran 一起打嗎？"),
                                  (2631.5, 2634.5, "（Faker）我不想跟 Doran 打"),
                                  (2634.5, 2637.5, "跟 Doran 一起打，勝率太差了"),
                                  (2637.5, 2639.5, "結果也不好"),
                                  (2639.5, 2642.5, "（主持）還以為 Faker 不會怪別人"),
                                  (2642.5, 2644.5, "結果也在怪別人！"),
                                  (2644.5, 2646.4, "（Faker）是我的錯")],
             "現場雙人：左 Oner、右 Faker 拿麥 → 全景（留 1.0 秒）",
             callout=("秒認錯", 17.3, 1.8, GREEN, 0.7), sfx=[{"name": "whoosh", "at": -0.2}]))

# ---------------- 第 3 章：Ep.59 遲到聽證會 ----------------
S.append(seg(59, 2923.8, 2931.5, note="Ep.59 現場大全景（靜音，旁白 #3）", src="靜音（旁白）", mute=True,
             zoom=1.3, focus_y=0.45, fx="zoomin", transition="flash", bgm="funny/Fluffing a Duck",
             chapter="Faker 遲到的理由，到底有多扯？",
             say="嫌完隊友還沒完。壓軸是Faker的遲到紀錄，Oner說，理由大概有十六種。",
             callout=("Faker 遲到聽證會", 0.4, 2.8, None, 0.18), sfx=[{"name": "riser", "at": 0.0}]))
S.append(seg(59, 2842.3, 2846.5, [(2842.5, 2846.5, "（Doran）我們只要遲到，黑板上就會記次數")],
             "預錄 Doran（藍色電競房）", cover_subs=COVER,
             callout=("Doran（當時 T1 上路）", 0.3, 2.8, NAME, 0.62), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2846.5, 2859.6, [(2846.5, 2850.5, "相赫哥的遲到圖表超誇張"),
                                  (2850.5, 2853.0, "（PD）相赫哥會說自己為什麼遲到嗎？"),
                                  (2853.0, 2855.5, "（Doran）好像就……單純遲到！"),
                                  (2855.5, 2859.5, "可能個性太從容，悠哉悠哉就遲到了")],
             "2848 官方黑板圖卡：紅色箭頭往上、Faker 頭像（매일 고점을 갱신하는 Faker의 지각 횟수）→ Doran",
             cover_subs=COVER, callout=("遲到次數：天天創新高", 1.6, 2.6, RED, 0.62)))
S.append(seg(59, 2866.4, 2877.6, [(2866.5, 2870.5, "（Gumayusi）抓剛好的時間出門，完全不考慮變數"),
                                  (2870.5, 2874.0, "給人一種「晚到也無所謂」的感覺"),
                                  (2874.0, 2877.5, "讓我覺得，這個人對遲到毫無顧忌")],
             "預錄 Gumayusi（藍色電競房）", cover_subs=COVER,
             callout=("Gumayusi（當時 T1 下路）", 0.3, 2.8, NAME, 0.48)))
S.append(seg(59, 2900.3, 2908.4, [(2900.5, 2904.5, "（Oner）前一天吃了火鍋"),
                                  (2904.5, 2908.4, "很多人都拿「火鍋問題」當理由遲到")],
             "現場 Oner 單人特寫拿麥作答（題目：Keria 聽過最扯的 Faker 遲到理由）",
             callout=("題目：最扯的遲到理由？", 0.2, 2.6, None, 0.66), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2908.4, 2917.2, [(2908.5, 2911.5, "「因為火鍋遲到」"),
                                  (2911.5, 2913.5, "（主持）正解！"),
                                  (2913.5, 2917.2, "這你怎麼猜到的？")],
             "Oner 特寫 → 男主持驚呼 → 全景", callout=("正解", 3.1, 1.6, GREEN, 0.7),
             sfx=[{"name": "ding", "at": 3.1}]))
S.append(seg(59, 2917.2, 2923.6, [(2917.4, 2919.9, "（Oner）其實除了這個，還有大概 16 種"),
                                  (2919.9, 2922.4, "大概能講 30 分鐘……")],
             "現場全景：Oner 淡定補刀", zoom=1.3, focus_y=0.45,
             callout=("還有大約 16 種", 2.4, 2.4, RED, 0.7)))
S.append(seg(59, 2935.8, 2949.3, [(2936.1, 2938.1, "（Keria）「昨晚吃了海底撈」"),
                                  (2938.1, 2940.1, "「昨晚吃海底撈，肚子痛」"),
                                  (2940.1, 2943.1, "前一天吃海底撈的狀況好像蠻多的"),
                                  (2943.1, 2947.1, "我是就算肚子痛，也會到公司再解決"),
                                  (2947.1, 2949.1, "所以會盡量忍著出門")],
             "預錄 Keria 揭曉（答案卡 A. 어제 훠궈 먹어서）", cover_subs=COVER,
             callout=("答案：前一天吃火鍋", 0.6, 2.4, None, 0.62), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 2955.0, 2967.4, [(2955.1, 2958.1, "（Gumayusi）人真的不會輕易改變"),
                                  (2958.1, 2962.1, "我也沒什麼好說的，倒不如多遲到一點"),
                                  (2962.1, 2965.1, "讓我們去吃點好吃的吧"),
                                  (2965.1, 2967.1, "（主持）啊，因為有遲到罰金！")],
             "預錄 Gumayusi 賊笑 → 2965 現場全景", cover_subs=COVER,
             callout=("罰金拿來聚餐", 7.2, 2.2, RED, 0.62)))
S.append(seg(59, 3006.0, 3024.4, [(3006.0, 3009.6, "（主持）Faker 說吃火鍋才遲到"),
                                  (3009.6, 3013.2, "是因為前一天吃太辣嗎？"),
                                  (3013.4, 3018.0, "（Faker）以前是有那樣遲到過"),
                                  (3018.0, 3019.7, "最近腸胃比較強壯了"),
                                  (3020.1, 3023.9, "不太會那樣了")],
             "現場全景 → Faker 單人特寫一本正經（留 0.5 秒）",
             callout=("腸胃變強壯了", 12.2, 2.2, None, 0.68), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 3036.7, 3046.4, [(3036.9, 3041.5, "（Oner）我們群組公告會寫"),
                                  (3041.5, 3046.4, "「幾點前集合」")],
             "現場 Oner 單人特寫、抓耳朵（主持剛問：16 種裡挑最印象深刻的一個）",
             callout=("16 種裡挑 1 種", 0.3, 2.4, None, 0.66), sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 3046.4, 3051.0, [(3046.5, 3049.0, "結果說「沒看到」"),
                                  (3049.0, 3051.0, "「沒看到？」這種也有")],
             "Oner 特寫", callout=("理由①：沒看到公告", 0.2, 2.4, RED, 0.64)))
S.append(seg(59, 3051.0, 3060.0, [(3051.1, 3054.5, "不然就是，我們總部只有一台電梯"),
                                  (3054.5, 3057.9, "說電梯太慢，所以遲到"),
                                  (3057.9, 3060.0, "「電梯一直停」……")],
             "Oner 特寫 → 3058 笑", callout=("理由②：總部只有一台電梯", 0.3, 2.6, RED, 0.64)))
S.append(seg(59, 3060.0, 3070.4, [(3060.0, 3062.5, "原來有這種變數"),
                                  (3062.5, 3067.4, "大概是這些……全講出來好像會有點麻煩"),
                                  (3067.4, 3069.4, "（主持）我們也就聽到這裡！")],
             "現場雙人：左 Oner 大笑、右 Faker 轉頭看他（留 1.0 秒）",
             callout=("Faker 就坐在旁邊", 2.0, 2.4, None, 0.7)))
S.append(seg(59, 3228.0, 3237.2, [(3228.0, 3230.8, "（主持）Faker 選手覺得今天怎麼樣？"),
                                  (3230.8, 3232.5, "（Faker）今天感覺像在開聽證會"),
                                  (3232.5, 3233.5, "（主持）聽證會？"),
                                  (3233.5, 3237.0, "因為最後的電梯、遲到這些話題")],
             "現場雙人 → Faker 單人特寫苦笑", callout=("聽證會", 3.0, 2.0, RED, 0.68),
             sfx=[{"name": "whoosh", "at": -0.2}]))
S.append(seg(59, 3265.6, 3274.8, [(3266.0, 3269.5, "（Faker）以後不會再遲到了"),
                                  (3269.5, 3273.0, "會認真努力的"),
                                  (3273.0, 3274.0, "謝謝大家")],
             "Faker 單人特寫向粉絲保證 → 低頭 → 微笑（留 0.8 秒）"))

# ---------------- 收尾旁白＋片尾 ----------------
S.append(seg(71, 3026.0, 3030.6, note="Ep.71 現場全景：女主持笑趴桌（靜音，旁白 #4）", src="靜音（旁白）",
             mute=True, zoom=1.3, focus_y=0.45, transition="flash", bgm="upbeat/Life of Riley",
             chapter="你最愛哪一段？留言投票",
             say="三段裡你最愛哪一段？留言告訴我：A炸雞、B漢江、C聽證會。",
             callout=("A 炸雞｜B 漢江｜C 聽證會", 0.3, 4.2, None, 0.18)))
S.append(seg(59, 3064.0, 3068.8, note="Ep.59 現場雙人：Oner 大笑、Faker 轉頭（靜音，旁白續）", src="靜音（旁白）",
             mute=True, callout=("留言投一票", 0.3, 4.2, None, 0.18)))
S.append({"url": "assets/outro/bear_outro_16x9.mp4", "start": 0, "end": 8.0, "transition": "cut", "mute": False,
          "volume": 0.6, "bgm": "none", "credit": "",
          "note": "固定 8 秒熊熊片尾（Studio 片尾畫面放 2 支影片＋訂閱）", "source_text": "片尾自帶音效"})

item = {
    "aspect": "16:9", "max_seconds": 600, "style": "gaming", "mode": "narrated", "look": "classic",
    "layout": "zoom", "zoom": 1.0, "voice": "zh-TW-HsiaoChenNeural", "rate": "+0%",
    "orig_volume": 1.0, "bgm": "upbeat/Carefree", "bgm_volume": 0.3, "auto_sfx": False,
    "sub_font": "wenkai", "sub_size": 72,
    "id": "youtube:P6XNKpeJQvs@2806.0", "url": E71, "credit": "LCK 官方 YouTube（LoLLy night 節目）",
    "title": "黃仁勳請吃炸雞|竟輸給漢江？",
    "yt_title": "黃仁勳請吃炸雞都輸給漢江？T1 上LCK 節目互相吐槽：Doran 光速叛變、Faker 遲到理由多到像開聽證會",
    "description": ("LCK 官方節目《롤리나잇》T1 兩集爆笑名場面精剪！從黃仁勳吃炸雞 vs 女團漢江三選一、隊內競技場互相甩鍋，"
                    "到 Faker 遲到理由聽證會，原聲＋繁中字幕一次看完。\n"
                    "※ 第 2、3 段出自 2025 年 8 月播出的 Ep.59，當時 Gumayusi、Doran 仍是 T1 選手。"),
    "hashtags": ["T1", "Faker", "Oner", "Keria", "Doran", "Peyz", "LCK", "롤리나잇", "英雄聯盟"],
    "emphasis": ["黃仁勳", "漢江", "炸雞", "聽證會", "指導棋", "電梯", "火鍋", "海底撈", "16 種", "是我的錯"],
    "design": ("classic 長片：原聲 9 成＋霞鶩文楷繁中字幕；預錄段霧化下緣 28% 蓋掉燒錄韓文字卡；人名條青色、"
               "吐槽跳字紅、正解綠，全部放在胸口高度（y 0.62–0.70）不壓臉；旁白只有開場／兩次換章／收尾 4 句；"
               "配樂 Carefree → Sneaky Snitch → Fluffing a Duck → Life of Riley，bgm_volume 0.3 讓原聲說話時配樂壓低。"),
    "facts": [
        "[official] Ep.71 選項、Keria／Faker 選會長炸雞組、Oner／Peyz 選漢江、Doran 先選五排後叛變：https://www.youtube.com/watch?v=P6XNKpeJQvs （2806–3049 秒，本機 whisper＋peek 確認說話者）",
        "[official] Ep.59（2025-08 上傳）Doran 要避開 Faker、Faker 猜指導棋、Oner 答怪隊友、Gumayusi 指導棋、Keria 爆 Oner、Faker 認錯：https://www.youtube.com/watch?v=ECnI3TT9jYA （2530–2647 秒）",
        "[official] Ep.59 遲到黑板、Gumayusi 毫無顧忌、Oner 猜中火鍋並說大約 16 種、Keria 海底撈、Gumayusi 罰金聚餐、Faker 腸胃變強壯、Oner 群組公告與電梯、Faker 聽證會與不再遲到：https://www.youtube.com/watch?v=ECnI3TT9jYA （2842–3274 秒）",
        "C2-6（2687–2705 秒 Oner『고점/저점』）：兩次本機辨識都聽成『고점은 낮고 저점은 낮아서』，與領導者懷疑的『저점은 높아서』無法用人耳確認 → 依指示整段刪除。",
    ],
    "segments": S,
}
out = ROOT / "data" / "plans" / "2026-12-05_lolinight-long.json"
out.write_text(json.dumps([item], ensure_ascii=False, indent=1), encoding="utf-8")
tot = sum(s["end"] - s["start"] for s in S)
narr = sum(s["end"] - s["start"] for s in S if s.get("say") or (s.get("mute") and "旁白" in s.get("note", "")))
print(f"segments={len(S)} total≈{tot:.1f}s  narration-visual≈{narr:.1f}s  outro=8  original≈{tot - narr - 8:.1f}s "
      f"({(tot - narr - 8) / tot * 100:.1f}%)")
