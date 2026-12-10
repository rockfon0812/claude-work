"""12-09 加開 kr04–kr06：把 #4–#6 接在 data/plans/2026-12-09_kr-lol.json 後面（#1、#2 原樣保留，#3 是擱置佔位）。
用法：.venv/Scripts/python.exe -X utf8 data/work/2026-12-09_extra/build_plan.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLAN = ROOT / "data/plans/2026-12-09_kr-lol.json"
BASE = ROOT / "data/work/2026-12-09_extra/plan_before_extra.json"   # 加開前的原檔（#1、#2）
SRC = "data/work/2026-12-09_extra/src/"

base = json.loads(BASE.read_text(encoding="utf-8"))
assert len(base) == 2

PLACEHOLDER = {
    "_placeholder": "kr03（Tom）擱置，不剪。只為了讓加開的 kr04–kr06 落在 #4–#6（output 04_／05_／06_）。不要對 #3 執行 make_short。",
    "title": "kr03擱置",
    "skip": True,
}

DESC_TAIL = "訂閱熊博士，每天 1 分鐘追 LCK／T1 最新實況與轉會！"

# ---------------------------------------------------------------- kr04＝x01
T1 = "https://www.youtube.com/watch?v=nWI3nocEdDg"
kr04 = {
    "id": "youtube:nWI3nocEdDg@30.0",
    "series": "t1_live", "length_class": "B",
    "ab": {"E1": "B", "E2": "B", "E3": "A"},
    "style": "gaming", "mode": "narrated", "look": "classic",
    "layout": "zoom", "zoom": 1.0,
    "voice": "zh-TW-HsiaoChenNeural", "rate": "+10%",
    "orig_volume": 1.0, "bgm": "funny/Monkeys Spinning Monkeys", "bgm_volume": 0.8,
    "auto_sfx": False, "loop": True, "progress_bar": False, "loudness": -14,
    "sub_font": "iansui", "sub_size": 72, "title_anim": False,
    "title": "學弟真的訂了|學長卻不相信",
    "url": SRC + "nWI3nocEdDg.mp4", "source_url": T1,
    "credit": "T1 官方 YouTube（2026-12-08）",
    "yt_title": "叫學弟幫訂餐，他真的訂了，學長卻不信？T1 Oner：到底是誰害我沒辦法相信人 #Shorts",
    "description": (
        "出處：T1 官方 YouTube 2026 年 12 月 8 日《도련님 비ㅡ상(飛上)》 https://www.youtube.com/watch?v=nWI3nocEdDg\n\n"
        "T1 下路 Peyz 和隊友邊開 Discord 邊排隊：排到對戰時被學長拜託按拒絕，照做之後反而被問「拒絕排隊怎麼辦」。"
        "後來 Oner 喊餓要人幫忙叫外送，Peyz 真的幫他叫了醬燉雞（2 辣、無骨）還加兩碗白飯，"
        "Oner 卻一問再問「你真的訂了？」，最後自己說：「我是怎麼了？到底是誰害的？」\n\n"
        "投票：學長叫你幫忙訂餐，你會？A. 真的幫他訂 B. 假裝訂了先騙他 C. 叫他自己訂\n\n"
        "資料：Peyz 本名 Kim Su-hwan，2025 年在 LPL、2025 年 11 月加入 T1（Inven Global）；Oner、Peyz 合約到 2028（Strafe）。\n\n"
        "延伸看：這真的是職業比賽嗎？T1 紅牛盃笑點全紀錄（頻道長片）\n" + DESC_TAIL
    ),
    "hashtags": ["Shorts", "T1", "Oner", "Peyz", "LCK", "英雄聯盟", "T1實況", "燉雞"],
    "emphasis": ["拒絕", "燉雞", "兩碗白飯", "沒辦法相信人"],
    "cover": {"image": "data/cards/2026-12-09_kr-lol/kr04_cover_src.png", "text": "學弟真的訂了|學長卻不信",
              "tag": "T1實況", "tag_color": "22C55E",
              "_src": "原片 146.9s（Oner「공깃밥 2개?」睜眼懷疑表情）左半分割畫面，裁掉下緣燒錄字幕，左上 T1 STREAM HIGHLIGHTS 浮水印保留；下方同圖模糊補滿"},
    "design": "kr04（x01，t1_live）：classic 白／黃描邊大標全程＋iansui 手寫字幕放影片下方＋funny/Monkeys Spinning Monkeys（頻道近期沒用過）；"
              "全片 zoom 1.0 完整 16:9（左上 T1 STREAM HIGHLIGHTS 與右上 T1 標完整入鏡，原片燒錄韓英字幕不霧化，我們的中文字幕在影片下方）；"
              "結構＝前提旁白（排隊被拜託按拒絕）→拒絕被罵→Oner 喊餓（旁白橋）→訂餐→兩碗白飯→一問再問→「到底是誰害的？」定格＋觀點旁白→接回開頭「學弟照做」循環。"
              "開頭句型用「身分＋事件」敘述句（不是 kr01／kr02 的疑問感嘆句），觀點句是反差句。",
    "original_value": [
        "冷開場（0–2.1s）：原聲 Oner「唉，我沒辦法相信人了／我是怎麼了？」（原片 217.22–219.33，結尾同段再出現一次）",
        "①前提旁白（2.1–5.6s）：T1 下路 Peyz 被學長拜託按拒絕（原片只有字卡「디코하면서 큐 잡고 있는 오페케」，沒講 Peyz 的位置）",
        "③資訊字卡 1：Peyz 2025 年在中國 LPL 打（Inven Global「in 2025 he moved to China's LPL」，report）",
        "③資訊字卡 2：2025 年 11 月 Peyz 加入 T1（Inven Global，report）",
        "③資訊字卡 3：兩人合約都到 2028 年（Strafe，report）",
        "旁白橋（17.0–19.7s）：Oner 喊餓，要人幫他叫外送",
        "④定格＋觀點旁白（48.9–52.1s）：學弟太聽話，反而最讓學長起疑",
        "實量（v2）：旁白實念約 3.1+2.5+3.0＝8.6s；字卡 2.4+2.6+2.6＝7.6s（都落在原聲段，不和旁白重疊）；合計約 16.2s／53.3s＝30%（用旁白段片段長算：3.47+2.67+3.2＋7.6＝16.9s＝32%）",
    ],
    "facts": [
        {"id": "F1", "level": "official", "url": T1,
         "text": "T1 官方 YouTube 2026-12-08《도련님 비ㅡ상(飛上)》；片頭字卡「디코하면서 큐 잡고 있는 오페케（Oner, Peyz & Keria queuing up on Discord）」。剪輯部親眼核對：29–34s Peyz 畫面跳出「게임을 찾았습니다!」，綠字（鏡頭外）「나 안 잡혔어 거절 한 번만 진짜 제발」，34s「게임 거절됨」；34.3–41.8s 黑 T 側臉（沒有名牌，不標名）「진짜 거절했어?」「큐 거절하면 어떡해」「다른 사람들 기다리고 있는데 수환아」；42.7–47.2s Peyz「미안해」「근데 어떡해」「형이 하라 했는데」「형이 하라면 해야지」（listen.py ko 一致）。"},
        {"id": "F2", "level": "official", "url": T1,
         "text": "同片 100–150.9s：Oner（ONER 名牌框、分割畫面左）「밥 좀 시켜주라」，Peyz「뭐 시켜줘?」「어 시켜줄게」，Oner「나 찜닭!」；Peyz「까만 찜닭」「2단계 순살에」「공깃밥 2개 시켰어」，Oner「너 안 먹는다며」，Peyz「어? 나.. 좀만 먹게」。207–221.9s Oner「진짜 시킨 거야?」「아 사람을 못 믿겠어」「아 왜 이러지?」「누구 때문일까?」「사람을 못 믿게..」（燒錄字幕＋listen.py ko 一致）。"},
        {"id": "F3", "level": "report", "url": "https://www.invenglobal.com/articles/19914/t1-signs-former-geng-ad-carry-peyz-as-kerias-new-bot-lane-partner",
         "text": "Inven Global 2025-11-19：T1 簽下 Kim “Peyz” Su-hwan 接替 Gumayusi 當下路；同篇：Peyz 2023 年在 Gen.G 出道，「in 2025 he moved to China's LPL」（JDG）（剪輯部 12-09 WebFetch 確認本名與日期）。中文字幕照原片官方英文字幕用 ID「Peyz」，不寫本名漢字（沒有可靠來源）。"},
        {"id": "F4", "level": "report", "url": "https://www.strafe.com/news/read/t1-officially-announces-zeus-return-for-2027-lck-season/",
         "text": "Strafe 2026-11-25：Oner、Peyz 合約到 2028（Zeus、Faker、Keria 到 2029）。"},
    ],
    "callouts": [
        [5.76, 8.16, "Peyz 2025 年\n在中國 LPL 打", "FFD600", 0.115],
        [13.61, 16.21, "2025 年 11 月\nPeyz 加入 T1", "FFD600", 0.115],
        [28.71, 31.31, "兩人合約\n都到 2028 年", "FFD600", 0.115],
        [37.81, 39.21, "後來……", "FFFFFF", 0.115],
    ],
    "sfx": [[0.0, "pop"], [2.11, "whoosh"], [4.86, "boom"], [18.28, "whoosh"], [24.84, "whoosh"], [37.76, "whoosh"],
            [5.76, "ding"], [13.61, "ding"], [28.71, "ding"], [50.24, "riser"]],
    "subs": [
        [34.30, 36.10, "Peyz，你真的按拒絕了？"],
        [36.20, 37.75, "（Peyz）是你叫我按的啊"],
        [37.85, 39.88, "欸，可是你拒絕排隊怎麼辦"],
        [39.92, 41.78, "別人都在等耶，Peyz"],
        [42.70, 43.45, "（Peyz）對不起……"],
        [43.50, 44.85, "（Peyz）可是能怎麼辦"],
        [44.90, 45.95, "（Peyz）哥叫我按的啊"],
        [46.00, 47.15, "（Peyz）哥叫我做，我就得做"],
        [102.80, 103.38, "（Peyz）要叫什麼？"],
        [103.42, 104.70, "（Oner）真的假的？"],
        [104.75, 105.68, "（Peyz）嗯，我幫你叫"],
        [105.72, 106.60, "（Oner）我要燉雞！"],
        [137.92, 138.58, "（Oner）訂了嗎？"],
        [138.62, 139.05, "（Peyz）訂了"],
        [139.09, 139.91, "（Oner）真的假的？"],
        [139.95, 140.70, "（Oner）我是認真的"],
        [140.72, 141.43, "（Peyz）對，我真的訂了"],
        [141.49, 142.78, "（Peyz）醬燉雞"],
        [142.82, 144.35, "（Peyz）2 辣、無骨"],
        [144.39, 145.35, "（Peyz）再加兩碗白飯"],
        [145.39, 146.90, "（Oner）兩碗白飯？"],
        [146.95, 148.25, "（Oner）你不是說你不吃？"],
        [148.29, 149.81, "（Peyz）咦？我……吃一點點"],
        [149.85, 150.82, "（Oner）哈，搞什麼？"],
        [209.43, 210.78, "（Oner）你真的訂了？"],
        [210.82, 212.20, "（Peyz）就說真的訂了啊"],
        [212.25, 214.35, "（Oner）啊到底真的假的～"],
        [214.39, 215.55, "（Peyz）咦？真的訂了"],
        [215.60, 217.12, "（Oner）真的？真的喔？"],
    ],
    "segments": [
        {"start": 217.22, "end": 219.33, "transition": "cut", "volume": 1.9,
         "subs": [[217.22, 218.31, "（Oner）唉，我沒辦法相信人了"], [218.35, 219.31, "（Oner）我是怎麼了？"]],
         "note": "冷開場（審片 12-09 第 3 點；1.14s 讀不完字幕，照備案延到 219.33）：分割畫面 Oner 皺眉「아 사람을 못 믿겠어」「아 왜 이러지?」；RMS 217.25 起聲、219.20–219.45 句間空檔",
         "source_text": "（Oner）아 사람을 못 믿겠어 / 아 왜 이러지?"},
        {"start": 30.8, "end": 34.27, "transition": "cut", "mute": True,
         "say": "T1下路Peyz，被學長拜託按拒絕",
         "note": "Peyz 的遊戲畫面：32.03 起推近「게임을 찾았습니다!」，33.6 左右游標按「거절」，34.0「게임 거절됨」；左下綠字＋圓形頭像＝鏡頭外的人（不標名）；右下 PEYZ 名牌框",
         "source_text": "（鏡頭外，綠字）잡힌 사람? / 나 안 잡혔어 거절 한 번만 진짜 제발 / 진짜 거절 한 번만 진짜（本段靜音，由前提旁白帶過）"},
        {"start": 34.30, "end": 36.13, "transition": "cut", "volume": 1.3,
         "note": "黑 T 眼鏡側臉（Secret Lab 椅），沒有名牌 → 不標名字（fact_gate）",
         "source_text": "아니 수환이 근데 진짜 거절했어?"},
        {"start": 36.20, "end": 37.77, "transition": "cut", "volume": 1.3,
         "note": "Peyz 白 T 正臉笑（燒錄「하라며ㅋㅋㅋ」）",
         "source_text": "（Peyz）하라며ㅋㅋㅋ"},
        {"start": 37.83, "end": 41.80, "transition": "cut", "volume": 1.3,
         "note": "黑 T 眼鏡側臉，不標名字",
         "source_text": "야 근데 큐 거절하면 어떡해 / 다른 사람들 기다리고 있는데 수환아"},
        {"start": 41.87, "end": 47.15, "transition": "cut", "volume": 1.3,
         "note": "Peyz 白 T 正臉，扶耳機低頭笑；46.0 起原片大字「형이 하라면 해야지」；47.23 原片轉場前結束",
         "source_text": "（Peyz）미안해.. / 근데 어떡해 / 형이 하라 했는데 / 형이 하라면 해야지"},
        {"start": 100.03, "end": 102.70, "transition": "flash", "mute": True,
         "say": "Oner喊餓，要人幫他叫外送",
         "note": "Oner 的遊戲畫面＋左下 ONER 名牌框（燒錄「아 야 밥 좀 시켜주라」「밥 좀 시켜줄 사람」）",
         "source_text": "（Oner）아 야 밥 좀 시켜주라 / 밥 좀 시켜줄 사람（本段靜音，旁白轉述）"},
        {"start": 102.77, "end": 106.63, "transition": "cut", "volume": 1.7,
         "note": "分割畫面：左 Oner（黑 T 眼鏡）、右 Peyz（白 T）；燒錄字幕位置對到說話者",
         "source_text": "（Peyz）뭐 시켜줘? （Oner）아 진짜로? （Peyz）어 시켜줄게 （Oner）나 찜닭!"},
        {"start": 137.90, "end": 141.45, "transition": "flash", "volume": 1.5,
         "note": "分割畫面（左 Oner、右 Peyz）",
         "source_text": "（Oner）시켰어? （Peyz）시켰어 （Oner）아 진짜야 뭐야 / 나 진짜 진지해 （Peyz）어 나 진짜 시켰어"},
        {"start": 141.47, "end": 146.92, "transition": "cut", "volume": 1.5,
         "note": "分割畫面，Peyz 摸頭報菜單",
         "source_text": "（Peyz）까만 찜닭 / 2단계 순살에 / 공깃밥 2개 시켰어 （Oner）공깃밥 2개?"},
        {"start": 146.93, "end": 150.85, "transition": "cut", "volume": 1.5,
         "note": "分割畫面；150.5 Oner 摀臉笑",
         "source_text": "（Oner）너 안 먹는다며 （Peyz）어? 나.. 좀만 먹게 （Oner）하 뭐야?ㅋㅋ"},
        {"start": 209.35, "end": 212.20, "transition": "flash", "volume": 1.9,
         "note": "分割畫面（左 Oner、右 Peyz）",
         "source_text": "（Oner）진짜 시킨 거야? （Peyz）진짜 시켰다니까?"},
        {"start": 212.23, "end": 217.13, "transition": "cut", "volume": 1.9,
         "note": "分割畫面；Oner 大笑「아 진짜야 뭐야~」",
         "source_text": "（Oner）아 진짜야 뭐야~ （Peyz）어? 진짜 시켰어 （Oner）진짜? 어 진짜?"},
        {"start": 217.17, "end": 221.90, "transition": "cut", "volume": 1.9,
         "subs": [[217.19, 218.31, "（Oner）唉，我沒辦法相信人了"], [218.35, 219.31, "（Oner）我是怎麼了？"],
                  [219.35, 220.35, "（Oner）到底是誰害的？"], [220.39, 221.88, "（Oner）害我沒辦法相信人……"]],
         "note": "分割畫面；Oner 皺眉自問，Peyz 低頭；222.0「못 믿게 된 건」之前結束",
         "source_text": "（Oner）아 사람을 못 믿겠어 / 아 왜 이러지? / 누구 때문일까? / 사람을 못 믿게.."},
        {"image": "data/cards/2026-12-09_kr-lol/kr04_freeze_219.9.png", "seconds": 3.2, "transition": "cut",
         "fx": "zoomin", "credit": "T1 官方 YouTube（2026-12-08）",
         "say": "學弟太聽話，反而最讓學長起疑",
         "note": "定格 219.9s（Oner「누구 때문일까?」＋燒錄字幕），我們的觀點旁白；接回開頭 Peyz 照做按拒絕形成循環",
         "source_text": "熊博士觀點旁白（定格）"},
    ],
}

items = base + [PLACEHOLDER, kr04]   # 12-09 統籌改範圍：kr05（x03 HLE）、kr06（x04 Kiin）取消，plan 只到 #4
PLAN.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
print("items:", len(items), [i.get("title") for i in items])
