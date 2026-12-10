"""Zeus 紀錄片分鏡定義（build_plan.py 讀這份產生 plan 與腳本）。

每一組 group：say（一句完整旁白，跨多個鏡頭）＋ shots；沒有 say 的組＝原聲段或熊博士動畫（固定長度 _len）。
shot 欄位＝make_short 片段欄位，另加：_id（素材代號）、_len（固定秒數）、_w（分配旁白時間的權重）、_max（原片可用的最後一秒）、
_view（畫面描述，親眼從 peek 縮圖看到的）、_cue（字卡／特效／音效提示，給腳本表）、_orig（原聲段的中譯，給腳本表）。
"""

Y_PRESS = "https://www.youtube.com/watch?v=8Cvj3EjwJbA"   # 쿠키뉴스（畫面與 credit 不寫韓文，用 Kukinews）
Y_PROMO = "https://www.youtube.com/watch?v=gfVF1LRvluY"   # T1 官方 Welcome Back Home, Zeus
Y_LCK22 = "https://www.youtube.com/watch?v=fZlupZFIEIw"   # LCK Global 2022 春季決賽精華
Y_W22 = "https://www.youtube.com/watch?v=b56apBhNYkM"     # LoL Esports 2022 世界賽決賽全日精華
Y_LNG = "https://www.youtube.com/watch?v=sClE_FbT4X8"     # LoL Esports 2023 八強 LNG vs T1
Y_W23 = "https://www.youtube.com/watch?v=g3NcF5Uv-w4"     # LoL Esports 2023 決賽 WBG vs T1
Y_W24 = "https://www.youtube.com/watch?v=rZHrffKAc6k"     # LoL Esports 2024 決賽 T1 vs BLG 精華
Y_W24F = "https://www.youtube.com/watch?v=jWjrdz-lLdU"    # LoL Esports 2024 決賽全場
Y_SORRY = "https://www.youtube.com/watch?v=ZbceyjZpwT4"   # T1 官方 道歉影片
Y_MSIM = "https://www.youtube.com/watch?v=7vOfscfR9WE"    # LoL Esports MSI 2026 Moments & Memories
Y_MSI = "https://www.youtube.com/watch?v=IW6UT0NY_ug"     # LoL Esports MSI 2026 決賽全場
Y_SHEEP = "https://www.youtube.com/watch?v=hs1rAgeB-kw"   # Sheep Esports 2026 世界賽出局訪問

C_PRESS = "YouTube Kukinews（T1 回歸記者會 2026-11-25）"
C_T1 = "T1 官方 YouTube"
C_LOL = "LoL Esports 官方 YouTube"
C_LCK = "LCK Global 官方 YouTube"
C_SHEEP = "YouTube Sheep Esports"
CARD = "data/cards/2026-11-27_zeus-doc/"
NARR_VOL = 0.12    # 旁白段原片音量（orig_volume 1.0 × 0.12）

# 記者會畫面：zoom 裁掉下緣韓文題目框（y≥0.82）與右上角韓文台標（x≥0.86, y≤0.13）
PRESS_MID = {"zoom": 1.6, "focus": 0.47, "focus_y": 0.42}      # 中間座位 Zeus 半身
PRESS_MID2 = {"zoom": 1.48, "focus": 0.45, "focus_y": 0.35}    # 三人中景（裁掉下緣韓文題目框橘邊）
PRESS_GM = {"zoom": 1.6, "focus": 0.66, "focus_y": 0.45}       # 右座 T1 團長
PRESS_WIDE = {"zoom": 1.4, "focus": 0.48, "focus_y": 0.40}     # 96–120 秒全景（主持人＋兩座召喚師獎盃）


def fill(url, start, mx, view, w=1.0, credit=C_LOL, vol=NARR_VOL, **kw):
    """旁白底下的 B-roll（原片音量壓低）。"""
    d = {"url": url, "start": start, "_max": mx, "_w": w, "_view": view, "credit": credit,
         "note": view, "source_text": kw.pop("src", "旁白蓋過（原片音量 0.12）"), "volume": vol, "transition": kw.pop("transition", "cut")}
    d.update(kw)
    return d


def orig(url, start, end, view, zh, credit=C_LOL, vol=1.0, **kw):
    """原聲段（不壓旁白），zh＝中譯（寫進腳本表；字幕另外放 group 的 subs）。"""
    d = {"url": url, "start": start, "_len": round(end - start, 2), "_view": view, "_orig": f"【原聲】{zh}",
         "credit": credit, "note": view, "source_text": zh, "volume": vol, "transition": kw.pop("transition", "cut")}
    d.update(kw)
    return d


def card(name, view, w=1.0, **kw):
    d = {"image": CARD + name, "_w": w, "_view": f"數據卡 {name}：{view}", "note": f"數據卡（card.py）：{view}",
         "source_text": "無對白", "fx": kw.pop("fx", "zoomin"), "transition": kw.pop("transition", "cut")}
    d.update(kw)
    return d


def bear(name, est, view, line):
    return {"url": f"data/anim/{name}_16x9.mp4", "start": 0, "_bear": line, "_view": view,
            "_orig": f"【熊博士動畫口白】{line}", "volume": 1.0, "credit": "熊博士（頻道原創動畫）",
            "note": f"熊博士串場動畫 data/anim/{name}.json（算圖後檔長以實際為準）", "source_text": line, "transition": "cut"}


PLAN_HEAD = {
    "aspect": "16:9", "max_seconds": 600, "style": "gaming", "mode": "narrated", "look": "classic", "zoom": 1.0,
    "voice": "zh-CN-YunxiNeural", "rate": "-5%", "orig_volume": 1.0, "bgm": "epic/Killers", "bgm_volume": 0.9,
    "auto_sfx": False, "sub_font": "wenkai",
    "id": "youtube:8Cvj3EjwJbA@436.9", "url": Y_PRESS,
    "credit": "LoL Esports／LCK Global／T1 官方／Kukinews／Sheep Esports",
    "title": "離開 T1 的兩年|Zeus 回家了",
    "yt_title": "離開 T1，他反而拿到生涯第一座 MSI｜Zeus 回家前的兩年",
    "emphasis": ["Zeus", "T1", "HLE", "DRX", "BLG", "MSI", "MVP", "2029", "杰西", "蒙多醫生", "斯溫"],
    "hashtags": ["Zeus", "T1", "英雄聯盟", "LCK", "紀錄片"],
    "design": "classic 底＋等級跳字分色（official 綠／report 黃）；霞鶩文楷字幕；冷開場＝本人原聲第一格；"
              "數據卡＋熊博士串場佔一半以上畫面；比賽原聲只留解說金句 ≤10 秒；記者會鏡頭全片 3 次（0:00、7:2x 連續段、8:2x）。",
    "description": "Zeus（崔祐齊）2026 年 11 月 25 日回到 T1，合約到 2029 年。從 2021 年 17 歲出道講起："
                   "2022 世界賽決賽輸 DRX、2023 世界賽決賽 MVP、2024 二連霸，2024 年 11 月離開 T1 加入 HLE，"
                   "2026 年拿下 MSI 冠軍與決賽 MVP，再回到 T1。12 月 5 日紅牛盃 T1 名單沒有他（Red Bull Gaming 官方：加入前已排定的個人行程）。\n"
                   "比賽畫面：LoL Esports、LCK Global；記者會：Kukinews（쿠키뉴스）；訪問：Sheep Esports、Caedrel Clips；T1 官方 YouTube。",
}

CHAPTERS = [
    # ------------------------------------------------------------------ 0 冷開場
    {"name": "0 冷開場：回家", "target": 30, "groups": [
        {"shots": [orig(Y_PRESS, 436.9, 444.9,
                        "記者會中間座位、手持麥克風的是 Zeus（同場：左＝總教練、右＝團長；題目框「和 Joe Marsh 代表的摩擦是否成為阻礙」）",
                        "兩年前那些事，其實我和我的粉絲，都吃了很多苦。", credit=C_PRESS, vol=1.6, **PRESS_MID,
                        chapter="他回來了",
                        callout={"text": "Zeus 本人｜2026-11-25 回歸記者會", "at": 0.3, "dur": 3.2, "y": 0.12, "color": "report"},
                        sfx=[{"name": "riser", "at": 5.6}],
                        _cue="第一格＝本人原聲（0.0 秒就有人聲）；大標「離開 T1 的兩年｜Zeus 回家了」0–3 秒下半部；字幕逐句中譯；5.6 秒 riser；BGM Killers 低鳴（★鉤子）")],
         "subs": [[436.9, 440.6, "兩年前那些事，其實……"], [440.6, 444.9, "我和我的粉絲，都吃了很多苦。"]]},
        {"say": "二零二四年，他帶著兩座世界冠軍離開T1。兩年後，T1把他簽回來，一簽，簽到二零二九。",
         "fact": "[F09][F13][F15][F35]",
         "shots": [fill(Y_PROMO, 57.6, 60.4, "T1 官方宣傳片：Zeus 穿白色 T1 隊服雙手抱胸，背後紅色 T1 標誌", credit=C_T1, mute=True, fx="zoomin", transition="flash",
                        _cue="白閃（全片第 1 次）；宣傳片靜音（音樂風險）"),
                   fill(Y_PROMO, 62.5, 65.4, "宣傳片：Zeus 比 T1 手勢", credit=C_T1, mute=True),
                   fill(Y_PROMO, 65.6, 74.0, "宣傳片：霓虹紅字 2027 → 2028 → 2029", w=2.6, credit=C_T1, mute=True, fx="zoomin",
                        callout={"text": "到 2029", "at": 5.2, "dur": 2.2, "color": "official", "y": 0.2}, sfx=[{"name": "boom", "at": 5.2}],
                        _cue="2027→2028→2029 逐年跳；2029 出現時跳字「到 2029」official 綠＋boom（◆）")]},
        {"shots": [bear("zeus_doc_intro", 8.6, "熊博士在書房黑板前揮手→教鞭指黑板，三個問題逐條出現",
                        "我是熊博士。今天只問三件事：他為什麼走？走了之後拿到什麼？為什麼又回來？")
                   | {"_cue": "熊博士登場三問（◆）；動畫內建字幕；ding×3"}]},
        {"say": "他的成績單：兩座世界冠軍、一座MSI，世界賽和MSI的決賽MVP都拿過。",
         "fact": "[F09][F13][F24][F10]",
         "shots": [card("c01_trophy.png", "生涯大獎三列（世界賽 2023、2024／MSI 2026／兩次決賽 MVP）", sfx=[{"name": "ding", "at": 0.3}],
                        _cue="獎盃牆卡推近；ding（★）")]},
    ]},
    # ------------------------------------------------------------------ 1 出道
    {"name": "1 出道：17 歲的完美賽季", "target": 70, "groups": [
        {"shots": [card("ch1.png", "章名卡「第 1 章　17 歲的完美賽季」", _len=2.6, transition="dip", bgm="upbeat/Carefree",
                        chapter="17 歲的完美賽季", sfx=[{"name": "whoosh", "at": 0.0}], _cue="章名卡；黑場；換曲 Carefree（輕快上揚）；whoosh")]},
        {"say": "故事要從二零二一年說起。Zeus本名崔祐齊，舊ID叫Wooje；二零二零年十一月，從T1青訓升上一軍，隔年二月三日LCK首戰擊敗NS，那時他剛滿十七歲。",
         "fact": "[F01][F02][F03]",
         "shots": [card("c02_debut.png", "17 歲出道四列（本名／一軍／首戰／2021 世界賽）", w=1.0,
                        callout={"text": "17 歲出道", "at": 9.0, "dur": 2.0, "color": "report", "y": 0.18},
                        sfx=[{"name": "ding", "at": 9.0}], _cue="卡片推近；第 9 秒跳字「17 歲出道」report 黃（◆）；ding")]},
        {"say": "不過那一年的世界賽，T1先發上路是Canna，Zeus沒有上場。真正屬於他的第一個賽季，是二零二二年。",
         "fact": "[F04]",
         "shots": [card("c02b_2021.png", "2021 世界賽 T1 的上路（先發 Canna／Zeus 沒有上場）", fx="zoomout",
                        _cue="統籌 11-28：原本同一張 c02 卡連放約 26 秒，換成新卡 c02b")]},
        {"say": "二零二二年春季，T1例行賽十八場全勝，十八勝零敗。",
         "fact": "[F05]",
         "shots": [card("c03_18-0.png", "2022 LCK 春季三列（18 勝 0 敗／決賽 3–1 GEN／第一座冠軍）",
                        callout={"text": "18–0", "at": 1.6, "dur": 2.0, "color": "report", "y": 0.71},
                        sfx=[{"name": "boom", "at": 1.6}], _cue="跳字「18–0」＋boom（★）")]},
        {"say": "四月二日決賽，T1三比一擊敗GEN拿下冠軍。十八歲，第一個完整的先發賽季，Zeus就拿到生涯第一座冠軍。",
         "fact": "[F05][F01 生日推算年齡]",
         "shots": [fill(Y_LCK22, 2133.6, 2139.5, "2022 LCK 春季決賽：VICTORY 畫面（T1 主舞台）", credit=C_LCK, mute=True, fx="zoomin"),
                   fill(Y_LCK22, 2139.6, 2150.0, "煙火＋「2022 LCK SPRING SPLIT CHAMPION」→ T1 選手擁抱、字幕條「CHAMPION T1」", w=1.4, credit=C_LCK, mute=True,
                        _cue="精華靜音（不確定有無配樂）；遊戲內韓文擊殺字幕段（2110–2130）不用")]},
        {"say": "但同一年，他連輸了三個決賽：MSI輸給RNG，夏季決賽輸給GEN，世界賽決賽，二比三輸給DRX。這一年他拿下LCK年度最佳上路，離世界冠軍，只差一局。",
         "fact": "[F06][F07][F08]",
         "shots": [card("c04a_runnerup.png", "三個決賽卡（第 1 列：MSI 亞軍）", fx="zoomin", w=0.9, sfx=[{"name": "boom", "at": 1.9}],
                        _cue="三張卡逐列揭曉，每列一聲 boom（◆）"),
                   card("c04b_runnerup.png", "三個決賽卡（第 2 列：夏季亞軍）", fx="zoomin", w=0.5, sfx=[{"name": "boom", "at": 0.6}]),
                   card("c04c_runnerup.png", "三個決賽卡（第 3 列：世界賽 2–3 DRX）", fx="zoomin", w=2.2, sfx=[{"name": "boom", "at": 0.8}],
                        callout={"text": "只差一局", "at": 8.8, "dur": 2.2, "color": "report", "y": 0.71})]},
        {"say": "那一局，到底發生了什麼？",
         "shots": [fill(Y_W22, 2086.0, 2093.5, "2022 世界賽決賽 G5 中段：T1 與 DRX 在河道交戰（下方選手鏡頭 ONER、FAKER）", fx="zoomin",
                        sfx=[{"name": "riser", "at": 0.5}], _cue="懸念句接第 2 章；riser")]},
    ]},
    # ------------------------------------------------------------------ 2 封神
    {"name": "2 封神：最痛的一夜到二連霸", "target": 125, "groups": [
        {"shots": [card("ch2.png", "章名卡「第 2 章　最痛的一夜到二連霸」", _len=2.6, transition="dip", bgm="calm/Deliberate Thought",
                        chapter="最痛的一夜到二連霸", sfx=[{"name": "whoosh", "at": 0.0}], _cue="章名卡；換曲 Deliberate Thought（降到低音量的痛）")]},
        {"say": "二零二二年世界賽決賽，T1和DRX打滿五局。第五局Zeus選了關，DRX一路推進T1的主堡。",
         "fact": "[F07]",
         "shots": [fill(Y_W22, 2111.0, 2124.6, "2022 世界賽決賽 G5：DRX Deft 推掉 T1 兵營、連殺，一路推向主堡", fx="zoomin",
                        _cue=">4 秒單鏡頭用推近")]},
        {"shots": [orig(Y_W22, 2124.8, 2134.0, "DRX 主堡爆、DRX 選手擁抱、字條「22 DRX 2022 WORLD CHAMPIONS」；最後一格一位 T1 選手（黑隊服）手摀著臉",
                        "（解說）……世界冠軍！", bgm="none", _cue="配樂全停，只留現場聲與解說（★痛）")],
         "subs": [[2129.5, 2134.0, "（解說）……世界冠軍！"]]},
        {"say": "第五局，他的關四殺、四死、三助攻，系列賽二比三。",
         "fact": "[F07][R1c]",
         "shots": [card("c05_g5.png", "2022 決賽 G5 卡（關／4/4/3／T1 2–3 DRX）", bgm="calm/Deliberate Thought",
                        _cue="配樂淡回")]},
        {"say": "一年後，二零二三年世界賽八強對LNG第三局，Zeus拿出了杰西。官方解說是這樣形容他的：",
         "fact": "[F41]",
         "shots": [fill(Y_LNG, 509.6, 524.0, "2023 八強 G3：Zeus 杰西 衝進戰場，畫面出現「T1 Zeus is unstoppable!」", fx="zoomin",
                        transition="flash", bgm="epic/Heroic Age",
                        _cue="白閃（全片第 2 次）；換曲 Heroic Age 一路推到 2024 決賽")]},
        {"shots": [orig(Y_LNG, 532.2, 539.9, "杰西 那波之後 T1 推進 LNG 基地（地圖全景）",
                        "雷神來了！他最愛雷電系的英雄，杰西 一直是他最經典的招牌。",
                        callout={"text": "官方解說", "at": 0.3, "dur": 1.8, "color": "official", "y": 0.12},
                        _cue="解說原聲（★）")],
         "subs": [[532.2, 536.2, "雷神來了！他最愛雷電系的英雄，"], [536.2, 539.9, "杰西 一直是他最經典的招牌。"]]},
        {"say": "兩週後的決賽，T1對WBG三比零。解說說，T1上一次拿世界冠軍，已經是七年前。",
         "fact": "[F09]",
         "fact": "[F09]（官方精華 643.5–651 秒解說：it was 7 years since their last）",
         "shots": [fill(Y_W23, 637.0, 645.5, "2023 決賽 G3：T1 在下路團戰收割（DOUBLE KILL）→ 推進", w=1.0),
                   fill(Y_W23, 645.6, 651.3, "T1 推進 WBG 主堡，下方五人選手鏡頭（ZEUS 名牌在最左）", w=0.8)]},
        {"shots": [orig(Y_W23, 651.4, 661.0, "WBG 主堡爆 → Faker 特寫（ZEUS 不在這幾格）",
                        "傳奇再次被點燃——T1，就是 2023 世界冠軍！", _cue="解說原聲（★）")],
         "subs": [[651.4, 655.0, "（解說）傳奇，再次被點燃——"], [655.0, 661.0, "T1，就是 2023 世界冠軍！"]]},
        {"say": "Zeus拿下決賽MVP，三局用的是犽凝、關、厄薩斯。",
         "fact": "[F10]",
         "shots": [fill(Y_W23, 683.6, 688.6, "舉盃：Faker 與背號 ZEUS 的選手一起舉起召喚師獎盃（691 秒起有配樂，剪在 688.6）", mute=True, _len=5.0,
                        callout={"text": "決賽 MVP", "at": 0.6, "dur": 2.2, "color": "report", "y": 0.19}, sfx=[{"name": "ding", "at": 0.6}],
                        _cue="靜音（舉盃段之後有配樂）；跳字「決賽 MVP」"),
                   card("c06_2023.png", "2023 決賽三局英雄＋MVP 卡")]},
        {"say": "同年十一月他和T1續約；二零二四年七月，T1拿下電競世界盃。到了世界賽決賽對BLG，T1前三局一勝兩敗，落後了。",
         "fact": "[F11][F12][F13]",
         "shots": [card("c07a_2024.png", "2024 決賽卡（前三局 1 勝 2 敗）", bgm="epic/Crossing the Chasm",
                        callout={"text": "1–2 落後", "at": 8.5, "dur": 2.2, "color": "official", "y": 0.58},
                        sfx=[{"name": "riser", "at": 4.0}], _cue="換曲 Crossing the Chasm；riser 鋪陳（◆）")]},
        {"say": "第四局Zeus拿藍寶扳平，第五局換古拉格斯，T1把BLG的主堡推倒。",
         "fact": "[F13][R1c]",
         "shots": [fill(Y_W24, 1303.0, 1312.0, "2024 決賽 G5：T1 在 BLG 野區團戰（DOUBLE KILL、Oner unstoppable）", w=0.8),
                   fill(Y_W24, 1321.0, 1332.8, "2024 決賽 G5：T1 推掉 BLG 兵營、主堡；下方選手鏡頭 ZEUS 舉手歡呼", fx="zoomin")]},
        {"shots": [orig(Y_W24, 1336.4, 1346.0, "T1 選手在舞台上擁抱（GUMAYUSI 背號）→ WORLD CHAMPIONS 舞台五人圍著獎盃",
                        "新時代、同一個王朝——T1，2024 世界冠軍！", _cue="解說原聲（★）")],
         "subs": [[1336.4, 1340.7, "（解說）新時代，同一個王朝——"], [1340.7, 1346.0, "T1，2024 世界冠軍！"]]},
        {"say": "三比二，衛冕。舉起獎盃的那一刻，T1完成世界賽二連霸。連續三屆打進世界賽決賽，Zeus成為第一位世界賽二連霸的上路，LCK年度最佳上路也拿了三次。",
         "fact": "[F13][F14][F08]",
         "shots": [card("c07b_2024.png", "2024 決賽卡（G4 扳平、G5 3–2 衛冕）", w=0.6, sfx=[{"name": "boom", "at": 0.3}]),
                   fill(Y_W24F, 23289.0, 23292.9, "2024 頒獎台：T1 五人舉起召喚師獎盃，右邊背號 ZEUS（敲頭瞬間 1 秒一格看不出，不用）", mute=True, w=0.55,
                        _cue="全場直播舉盃段靜音（現場歌曲未確認）"),
                   card("c08_records.png", "上路的紀錄卡（連 3 屆決賽／第一位二連霸上路／年度最佳上路 3 次）", w=1.4,
                        _cue="R6：只用 F14「第一位」；卡片角落標出處（★）")]},
    ]},
    # ------------------------------------------------------------------ 3 離開
    {"name": "3 離開：帶著兩座冠軍走", "target": 75, "groups": [
        {"shots": [bear("zeus_doc_bridge", 6.2, "熊博士在黑板前：章名「第 3 章　離開」→ 時間軸 2023/11 世界冠軍、2024/11/2 二連霸、2024/11/19 ？",
                        "拿下二連霸之後，還不到三個禮拜。二零二四年十一月十九日。")
                   | {"bgm": "calm/Deliberate Thought", "chapter": "帶著兩座冠軍離開", "transition": "dip",
                      "_cue": "黑場轉場；熊博士章間串場（◆）；換曲 Deliberate Thought（低沉）"}]},
        {"say": "T1官方宣布，和Zeus的合約結束；隔天，HLE官方宣布，他以上路身分加入。官方公告，都沒有寫原因。",
         "fact": "[F15][F16]",
         "shots": [card("c09_timeline.png", "2024 年 11 月時間線（19 日 T1 公告／20 日 HLE 公告）", sfx=[{"name": "ding", "at": 0.3}],
                        callout={"text": "隔天就加入 HLE", "at": 4.5, "dur": 2.4, "color": "official", "y": 0.64},
                        _cue="兩條都是 official 綠")]},
        {"say": "為什麼走？當時外界吵了很久，我們只看兩邊自己說的話。八個月後，二零二五年七月，T1營運長安雄基拍了一支道歉影片，對象是Zeus、他的家人和經紀公司。他承認，當時給的第一份提案，",
         "fact": "[F17]",
         # 統籌 11-28：原本營運長畫面連續 19 秒＋原聲＋後段共約 43 秒，改成「問題卡→片頭 3 秒→道歉影片資訊卡」，第三方畫面減 16 秒
         "shots": [card("c09q_why.png", "問題卡「第 1 個問題：他為什麼走？／只看 T1 和 Zeus 自己公開說的話」（回收熊博士三問）", w=1.0,
                        sfx=[{"name": "ding", "at": 0.3}], _cue="回收開場三問的第 1 問（★真相鋪陳）"),
                   fill(Y_SORRY, 0.0, 3.0, "T1 營運長正面，手拿講稿（片頭）", credit=C_T1, _len=3.0),
                   card("c09s_sorry.png", "道歉影片資訊卡（2025-07-23／營運長安雄基／對象 Zeus、家人、經紀公司）", w=1.2, fx="zoomout")]},
        {"shots": [orig(Y_SORRY, 84.2, 90.7, "營運長正面念稿，右上 T1 台標",
                        "……會讓選手覺得不受尊重，這點我們充分理解。", credit=C_T1, vol=1.6,
                        callout={"text": "T1 營運長｜2025-07-23 官方道歉", "at": 0.3, "dur": 3.0, "color": "official", "y": 0.09},
                        _cue="原聲（official）")],
         "subs": [[84.2, 90.7, "（第一份提案）會讓選手覺得不受尊重，這點我們充分理解。"]]},
        {"say": "他也為說過錯誤資訊道歉，並確認Zeus在協商時，是優先考慮原隊的；T1也從來沒有懷疑過不當接觸。",
         "fact": "[F17][F18]",
         "shots": [fill(Y_SORRY, 90.8, 103.6, "營運長正面念稿（90.7–103.6 秒，正講到錯誤資訊與優先考慮原隊）", credit=C_T1, fx="zoomin"),
                   card("c10_apology.png", "T1 道歉要點四列（全部 official）", w=1.0)]},
        {"say": "他也說，Zeus是過去五年為T1付出的優秀選手。影片最後他說：這是不足、又太晚的道歉，懇請大家停止對Zeus無端的指責。",
         "fact": "[F17]（同片 255.6–263.3、277.2–294.3 秒，人工字幕）",
         "shots": [fill(Y_SORRY, 255.6, 263.3, "營運長念稿（講到「過去 5 年付出的優秀選手」）", credit=C_T1),
                   card("c10b_last.png", "道歉影片最後一段引文卡（不足又太晚的道歉／停止對 Zeus 無端的指責）", fx="zoomout",
                        _cue="統籌 11-28：原本是營運長 279–294 秒畫面，改成引文卡")]},
        {"say": "那Zeus自己呢？二零二五年十二月，他受訪時說：轉會之後，確實經歷了一段難熬的時期。",
         "fact": "[F23]",
         "shots": [card("c11_quote.png", "本人引文卡（2025-12 Inven Global）", _cue="report 黃（◆）")]},
    ]},
    # ------------------------------------------------------------------ 4 另一邊
    {"name": "4 另一邊：在 HLE 拿到 MSI", "target": 120, "groups": [
        {"shots": [card("ch4.png", "章名卡「第 4 章　在 HLE 拿下 MSI」", _len=2.6, transition="dip", bgm="epic/Five Armies",
                        chapter="在 HLE 拿下 MSI", sfx=[{"name": "whoosh", "at": 0.0}], _cue="章名卡；換曲 Five Armies（不服）")]},
        {"say": "到了另一邊，第一年開局很順：二月拿下LCK Cup冠軍，Zeus是決賽MVP；三月再拿First Stand國際賽冠軍；四月，他還拿下LCK生涯第一千殺。",
         "fact": "[F19][F20][F40]",
         "shots": [card("c12_hle.png", "HLE 第一年三列（LCK Cup＋決賽 MVP／First Stand／第 1,000 殺）",
                        sfx=[{"name": "ding", "at": 0.3}, {"name": "ding", "at": 11.0}],
                        callout={"text": "第 1,000 殺", "at": 11.0, "dur": 2.2, "color": "report", "y": 0.71}, _cue="（★）")]},
        {"say": "可是到了下半年，HLE季後賽拿亞軍，世界賽停在八強；同一年，T1又拿了世界冠軍。",
         "fact": "[F21]",
         "shots": [card("c13_2025.png", "2025 年底對照（HLE 季後賽亞軍、世界賽 5–8／T1 世界冠軍）", sfx=[{"name": "boom", "at": 0.2}],
                        _cue="對照卡＋boom（◆）")]},
        {"say": "二零二五年十一月，他選擇在HLE多留一年，理由是：一年太短了。十二月受訪，他把新賽季的目標講得很直接：想贏MSI，或世界賽這種大賽。",
         "fact": "[F22][F23]",
         "shots": [card("c14_oneyear.png", "續約一年卡（One year felt too short／目標 MSI 或世界賽）",
                        callout={"text": "目標：MSI", "at": 8.0, "dur": 2.2, "color": "report", "y": 0.71},
                        _cue="埋伏筆「想贏 MSI」（◆懸念）")]},
        {"say": "半年後，二零二六年MSI決賽在韓國大田，HLE對BLG，前三局一勝兩敗，再輸一局就結束了。",
         "fact": "[F26]",
         "shots": [card("c15a_msi.png", "MSI 決賽卡（前三局 1 勝 2 敗）", bgm="epic/Volatile Reaction",
                        sfx=[{"name": "riser", "at": 3.0}], _cue="換曲 Volatile Reaction 鼓點加速；riser")]},
        {"say": "第四局，Zeus拿斯溫，把系列賽拖進第五局。",
         "fact": "[F26]",
         "shots": [fill(Y_MSIM, 947.0, 951.4, "MSI 回顧片：BLG 與 HLE 小龍坑團戰（電影黑邊）", mute=True),
                   fill(Y_MSIM, 959.0, 967.6, "團戰→ 斯溫 站在 HLE 隊友旁（965 秒）", mute=True, fx="zoomin",
                        _cue="回顧片是蒙太奇（音樂風險）→ 靜音")]},
        {"say": "決勝局，他選了蒙多醫生。訪問者提到，他拖到最後三秒左右才鎖下。Zeus自己說，他在犽凝、關、蒙多醫生之間猶豫，最後選了對線辛苦一點、但後期影響力更大的英雄。",
         "fact": "[F42 更正：『最後 3 秒』是訪問者提問時的描述（Caedrel Clips 139.7–143.8 秒）；選角理由是本人 149.8–171.5 秒]",
         "shots": [card("c15b_msi.png", "MSI 決賽卡（G4 斯溫 扳平、G5 蒙多醫生 3–2）", w=0.5),
                   card("c16_pick.png", "決勝局選角卡（猶豫三選一／理由／猶豫 300 次）", w=1.5,
                        callout={"text": "猶豫三選一", "at": 2.0, "dur": 2.0, "color": "report", "y": 0.71},
                        _cue="跳字「猶豫三選一」（★；統籌 11-28：原本「最後 3 秒」是訪問者的話，不放在本人受訪卡上）")]},
        {"say": "有一波團戰，他說自己真的猶豫了大概三百次，最後決定相信隊友。HLE三比二逆轉，拿下隊史第一座MSI，決賽MVP是——",
         "fact": "[F42][F26]",
         "shots": [fill(Y_MSIM, 974.0, 981.8, "決勝局團戰（地圖視角）", mute=True, fx="zoomin"),
                   fill(Y_MSIM, 983.0, 985.5, "HLE 粉絲尖叫", mute=True, w=0.5),
                   fill(Y_MSIM, 989.0, 992.0, "彩帶中 HLE 選手擁抱（背號 ZEKA）", mute=True, w=0.6, sfx=[{"name": "boom", "at": 0.2}],
                        _cue="逆轉瞬間 boom（★）"),
                   fill(Y_MSIM, 996.0, 999.9, "舉盃：背號 ZEUS 的選手和隊友一起舉起 MSI 獎盃", mute=True, w=0.8)]},
        {"shots": [orig(Y_MSI, 24987.6, 24995.0, "舞台上穿白色 HLE 球衣的 Zeus 舉起 MVP 牌（後面 25029 秒的數據條寫 ZEUS HLE）",
                        "（主持人）決賽 MVP 是——Zeus！恭喜！", vol=1.0,
                        _cue="官方轉播原聲（▲）")],
         "subs": [[24988.5, 24995.0, "（主持人）決賽 MVP 是——Zeus！恭喜！"]]},
        {"shots": [orig(Y_MSI, 25023.3, 25031.0, "Zeus 拿麥克風、抱著 MVP 牌站在獎盃旁（近景）",
                        "（口譯）這屆 MSI 真的很難，有些時候，我真的很想放棄。", vol=1.1,
                        callout={"text": "賽後感言｜官方口譯", "at": 0.3, "dur": 2.4, "color": "official", "y": 0.12},
                        _cue="原聲（▲全片高潮）")],
         "subs": [[25023.3, 25027.9, "（口譯）這屆 MSI 真的很難，"], [25027.9, 25031.0, "有些時候，我真的很想放棄。"]]},
        {"say": "他也說，去年加入HLE之後，有過不相信自己的時候。",
         "fact": "[F25]",
         "shots": [fill(Y_MSI, 25033.0, 25040.0, "Zeus 近景，抱著 MVP 牌（左下數據條 ZEUS HLE）", fx="zoomin")]},
        {"shots": [orig(Y_MSI, 25042.9, 25050.6, "全景：主持人與 Zeus 站在獎盃兩側",
                        "（口譯）我一直聽著粉絲的支持，因為粉絲始終相信我。", vol=1.1, _cue="原聲；接回第 4 章開頭的「想贏 MSI」")],
         "subs": [[25042.9, 25050.6, "（口譯）我一直聽著粉絲的支持，因為粉絲始終相信我。"]]},
        {"say": "這座MSI，讓Zeus和Zeka成為第一批拿遍Riot所有國際賽的選手。十月亞運決賽，韓國三比零擊敗中華台北奪金，這是他繼杭州亞運之後，第二面亞運金牌。",
         "fact": "[F27][F28][R7 杭州亞運金牌名單：Wikipedia]",
         "shots": [card("c17_intl.png", "國際賽版圖卡（拿遍 Riot 國際賽／兩屆亞運金牌）", sfx=[{"name": "ding", "at": 0.3}],
                        callout={"text": "亞運金牌 ×2", "at": 9.5, "dur": 2.2, "color": "report", "y": 0.71},
                        _cue="亞運只做卡片，不用電視台畫面（★）")]},
    ]},
    # ------------------------------------------------------------------ 5 回家
    {"name": "5 回家：兩年後的答案", "target": 90, "groups": [
        {"shots": [card("ch5.png", "章名卡「第 5 章　兩年後的答案」", _len=2.6, transition="dip", bgm="epic/Killers",
                        chapter="兩年後的答案", sfx=[{"name": "whoosh", "at": 0.0}], _cue="章名卡；配樂回到開場的 Killers（低谷）")]},
        {"say": "但同一年的世界賽，HLE在瑞士輪零比二輸給BLG，提早出局。",
         "fact": "[F30]",
         "shots": [card("c18_worlds26.png", "2026 世界賽卡（瑞士輪 0–2 BLG 出局／9–11 名）", sfx=[{"name": "boom", "at": 0.2}],
                        _cue="（◆低谷）")]},
        {"shots": [orig(Y_SHEEP, 19.5, 27.5, "Sheep Esports 訪問：Zeus 穿白色 HLE 外套、手拿麥克風正面受訪（贊助背板）",
                        "到現在，我還是無法接受被淘汰這件事。", credit=C_SHEEP, vol=2.5, zoom=1.6, focus=0.5, focus_y=0.08,
                        callout={"text": "Zeus｜2026 世界賽出局後受訪", "at": 0.3, "dur": 3.0, "color": "report", "y": 0.78},
                        _cue="本人原聲（人工字幕）；zoom 裁掉右上 Sheep 浮水印")],
         "subs": [[19.5, 27.5, "到現在，我還是無法接受被淘汰這件事。"]]},
        {"say": "十一月十九日，HLE官方發文：THANK YOU, ZEUS。合約結束，沒有寫原因。",
         "fact": "[F33]",
         "shots": [card("c19_thanks.png", "HLE 送別卡（2026-11-19 官方 X）")]},
        {"say": "六天後，他坐在T1的回歸記者會上。他說，成為自由球員後想了很多，T1給了他更好的價值和願景；在HLE兩年也有滿意的賽季，但成績不如預期的時候，他覺得是該做出改變的時候了。",
         "fact": "[F34]＋記者會 96.2–148.9 秒（自動字幕；說話者由座位＋持麥＋題目框「回歸 T1 的契機」判斷為 Zeus）",
         "shots": [fill(Y_PRESS, 96.0, 103.5, "記者會全景：左邊紅衣主持人、兩座召喚師獎盃，中間座位 Zeus 持麥回答「回歸 T1 的契機」", credit=C_PRESS,
                        bgm="calm/Inspired", fx="zoomin", **PRESS_WIDE, _cue="換曲 Inspired（溫暖）；記者會連續段開始"),
                   card("c19r_reason.png", "回歸理由卡（本人記者會：想了很多／T1 給了更好的價值和願景／成績不如預期該改變）", w=1.8,
                        _cue="統籌 11-28：原本是記者會全景推近 11.6 秒，改成理由卡（report 黃，自動字幕）")]},
        {"shots": [orig(Y_PRESS, 452.3, 461.2, "記者會三人中景，中間 Zeus 持麥（題目框：與 Joe Marsh 代表的摩擦是否成為阻礙）",
                        "Joe Marsh 代表也認知到這點，向我道歉了很多次。", credit=C_PRESS, vol=1.6, **PRESS_MID2,
                        _cue="▲回收第 3 章：本人說道歉")],
         "subs": [[452.3, 457.6, "Joe Marsh 代表也認知到這一點，"], [457.6, 461.2, "向我道歉了很多次。"]]},
        {"shots": [orig(Y_PRESS, 467.7, 476.4, "推近 Zeus 半身",
                        "我從小就嚮往 T1，當職業選手的起點，某種意義上就是 T1。", credit=C_PRESS, vol=1.6, fx="zoomin", **PRESS_MID)],
         "subs": [[467.7, 472.5, "我從小就嚮往 T1，"], [472.5, 476.4, "當職業選手的起點，某種意義上就是 T1。"]]},
        {"shots": [orig(Y_PRESS, 493.3, 500.4, "右座 T1 團長持麥回答「簽 3 年的理由」，中間 Zeus 低頭笑",
                        "（T1 團長）簽 3 年，是因為 Zeus 太強了，想跟他一起走很久。", credit=C_PRESS, vol=1.6, **PRESS_GM,
                        callout={"text": "T1 團長", "at": 0.3, "dur": 2.0, "color": "official", "y": 0.12},
                        _cue="原聲（★爽）")],
         "subs": [[493.3, 498.0, "（T1 團長）簽 3 年的原因是，Zeus 選手太強了，"], [498.0, 500.4, "想跟他一起走很久很久。"]]},
        {"say": "合約三年，到二零二九。T1官方貼文也寫得很清楚：Zeus回到T1，一直到二零二九年。",
         "fact": "[F35]",
         "shots": [card("c20_2029.png", "回到 T1 到 2029 卡（T1 官方 X＋團長記者會）", sfx=[{"name": "boom", "at": 0.3}],
                        callout={"text": "2029", "at": 2.0, "dur": 2.0, "color": "official", "y": 0.64})]},
        {"say": "被問到和老隊友的默契，他說打法磨合不擔心，反而擔心的是——",
         "fact": "[F37]（記者會 644.4–670.9 秒）",
         "shots": [fill(Y_PRESS, 662.0, 670.8, "記者會：Zeus 持麥回答「和其他隊友的默契」", credit=C_PRESS, **PRESS_MID)]},
        {"shots": [orig(Y_PRESS, 670.9, 677.7, "Zeus 笑著說完，放下麥克風",
                        "見面的時候，好像會有點尷尬，這是我比較擔心的。", credit=C_PRESS, vol=1.6, fx="zoomin",
                        zoom=1.8, focus=0.47, focus_y=0.40, _cue="原聲（★笑）")],
         "subs": [[670.9, 673.7, "就是……見面的時候，"], [673.7, 677.7, "好像會有點尷尬，這是我比較擔心的。"]]},
    ]},
    # ------------------------------------------------------------------ 6 還要再等＋CTA
    {"name": "6 還要再等＋CTA", "target": 20, "groups": [
        {"say": "不過，十二月五日T1到巴塞隆納打紅牛盃，名單上沒有他。紅牛官方說，Zeus有加入T1前就排定的個人行程。",
         "fact": "[N1][F38 地點]",
         "shots": [card("c21_redbull.png", "紅牛盃 T1 名單卡（Red Bull Gaming 官方 X 2026-11-27）", transition="flash",
                        chapter="下一場，還要再等", sfx=[{"name": "ding", "at": 0.3}, {"name": "boom", "at": 4.2}],
                        callout={"text": "名單上沒有他", "at": 4.2, "dur": 2.4, "color": "official", "y": 0.64},
                        _cue="白閃（全片第 3 次，前兩次在 0:08、杰西）（◆反轉）；不猜行程內容、不寫 2027 開賽日")]},
        {"shots": [bear("zeus_doc_cta", 14.0, "熊博士在書房：「還要再等」→ 黑板問句「他回來的第一場，你最想看他對上誰？」",
                        "所以，他穿回T1戰袍上場的第一場，還要再等。兩年前他離開的時候，你站在哪一邊？他回來的第一場，你最想看他對上誰？留言告訴熊博士。")
                   | {"_cue": "熊博士 CTA（◆循環：接回開頭「兩年前」）"}]},
    ]},
    {"name": "片尾", "target": 8, "groups": [
        # 2026-11-29 使用者：片尾要和之前的長片一樣 → 改用 8 秒「動動熊熊片尾」（YT 片尾留空版），不用 endscreen 底圖
        {"say": "",
         "shots": [{"url": "assets/outro/bear_outro_16x9.mp4", "start": 0, "end": 8.0, "_len": 8.0, "transition": "cut",
                    "chapter": "片尾", "mute": False, "bgm": "none",
                    "note": "熊博士動動熊熊片尾（assets/outro/bear_outro_16x9.mp4，與 11-22～11-24 長片相同）；Studio 片尾畫面放 2 支影片＋訂閱",
                    "source_text": "片尾自帶音效", "_view": "動動熊熊片尾（YT 片尾留空版）", "_cue": "片尾 8 秒"}]},
    ]},
]

import json as _json
from pathlib import Path as _P

_brief = _json.loads((_P(__file__).resolve().parents[3] / "data/briefs/2026-11-27_zeus-doc.json").read_text(encoding="utf-8"))
_USED = ["F01", "F02", "F03", "F04", "F05", "F06", "F07", "F08", "F09", "F10", "F11", "F12", "F13", "F14", "F15", "F16",
         "F17", "F18", "F19", "F20", "F21", "F22", "F23", "F24", "F25", "F26", "F27", "F28", "F30", "F31", "F33", "F34",
         "F35", "F36", "F37", "F38", "F40", "F41", "F42"]
_UPGRADE = {   # 方案書 2d：主對話 11-27 晚 Chrome 查官方 X 後升級
    "F15": {"level": "official", "url": "https://x.com/T1LoL/status/1858878534296760535"},
    "F16": {"level": "official", "url": "https://x.com/HLEofficial/status/1859220209690980645",
            "text": "2024 年 11 月 20 日 HLE 官方 X：Zeus 以上路身分加入"},
    "F35": {"level": "official", "url": "https://x.com/T1LoL/status/2125533615476150694",
            "text": "回 T1 合約 3 年、到 2029 年（T1 官方 X 2026-11-25「'Zeus' is back with T1 through 2029」；官方影片 65.6–74 秒霓虹 2027→2029；團長記者會 487.5–500.4 秒）"},
    "F36": {"text": "回歸記者會 Zeus：「兩年前那些事，我和我的粉絲都吃了很多苦」（436.9–444.9）「Joe Marsh 代表也認知到，向我道歉很多次」（452.3–461.2）「我從小嚮往 T1」（467.7–476.4）。"
                    "說話者 11-27 剪輯部門抽格確認：持麥者是中間座位，題目框是「和 Joe Marsh 代表的摩擦是否成為阻礙」；同場左座回答「身為總教練」題、右座回答「簽 3 年理由」題 → 中間＝Zeus（依座位、持麥與題目判斷，未做人臉辨識）"},
    "F42": {"text": "MSI 決賽後 Caedrel 訪問：『最後 3 秒左右才鎖 蒙多醫生』是訪問者提問時的描述（139.7–143.8 秒）；Zeus 本人說在 犽凝、關、蒙多醫生 之間猶豫、選對線辛苦但後期影響力大的 蒙多醫生（149.8–171.5）、某波團戰『真的猶豫了大概 300 次』（245.2–247.1）（自動字幕）"},
}
FACTS = []
for _f in _brief["facts"]:
    if _f["id"] in _USED:
        FACTS.append({**_f, **_UPGRADE.get(_f["id"], {})})
FACTS += [
    {"id": "N1", "level": "official", "text": "Red Bull Gaming 官方 X 2026-11-27 18:10（台灣）：紅牛盃 T1 名單 Untara、Oner、Faker、Peyz、Rekkles；Zeus 因加入 T1 前已排定的個人行程不出賽（Keria 另有原因：活動日期確定前已排定的行程）",
     "url": "https://x.com/redbullgaming/status/2126257247974039763"},
    {"id": "R1c", "level": "report", "text": "Leaguepedia 賽果資料庫：2022 世界賽決賽 G5 Zeus 關 4/4/3；2024 世界賽決賽 G4 藍寶、G5 古拉格斯（research.md 1c）",
     "url": "https://lol.fandom.com/wiki/Zeus"},
    {"id": "R7", "level": "report", "text": "2022 杭州亞運（2023 年舉辦）英雄聯盟南韓金牌名單有 Choi Woo-je（Zeus）（research.md 第 7 節，主對話 Chrome 查）",
     "url": "https://en.wikipedia.org/wiki/Esports_at_the_2022_Asian_Games_%E2%80%93_League_of_Legends"},
    {"id": "V1", "level": "official", "text": "2023 決賽官方精華 643.5–651 秒解說：「it was 7 years since their last」（T1 上一次世界冠軍是 7 年前）",
     "url": "https://www.youtube.com/watch?v=g3NcF5Uv-w4"},
    {"id": "V2", "level": "official", "text": "T1 道歉影片 255.6–263.3 秒：Zeus 是過去 5 年為隊伍付出的優秀選手；277.2–294.3 秒：不足又很遲的道歉，懇請停止無端指責（人工 ko 字幕）",
     "url": "https://www.youtube.com/watch?v=ZbceyjZpwT4"},
    {"id": "V3", "level": "report", "text": "回歸記者會 96.2–148.9 秒（題目框：回歸 T1 的契機）：成為 FA 後想了很多、T1 給了更好的價值與願景、在 HLE 兩年有滿意的賽季但成績有不如所願的時候、該做出改變（自動字幕；中間座位持麥）",
     "url": "https://www.youtube.com/watch?v=8Cvj3EjwJbA"},
]

HEADER_MD = """# Zeus 生涯紀錄片：四欄分鏡腳本（第 3 棒 shorts-editor，2026-11-27 深夜～11-28）

- 依據：`data/work/zeus_doc/方案書.md`（章節、秒數、情緒曲線）、`research.md`、選題單 `data/briefs/2026-11-27_zeus-doc.json`。
- 產出：plan `data/plans/2026-11-27_zeus-doc-long.json`（16:9，**未算圖**，交 Antigravity）、數據卡清單 `data/work/zeus_doc/cards.json`（PNG 已出圖在 `data/cards/2026-11-27_zeus-doc/`，逐張看過右緣不出界）、
  熊博士 3 段 `data/anim/zeus_doc_intro.json`、`zeus_doc_bridge.json`、`zeus_doc_cta.json`（未算圖）、片尾 `assets/outro/endscreen_16x9.png`（沿用既有底圖）。
- 分鏡定義 `data/work/zeus_doc/shots.py` → `build_plan.py` 同時產生 plan 與本腳本；**改腳本請改 shots.py 再重跑**，兩邊才不會對不上。

## 視聽定調
- **視覺**：classic 底（深色、白字黑框字幕不加黑底），字幕字體霞鶩文楷（wenkai，紀錄片質感）；等級跳字 official 綠／report 黃；數據卡深底黃標題。
  轉場：同句底下硬切；章節用黑場（dip）；白閃全片 3 次（0:08 官宣片、2:0x 杰西「一年後」、8:3x 紅牛名單反轉）。
- **配樂（全部 Kevin MacLeod，incompetech.com，CC BY 4.0）**：Killers（冷開場懸疑）→ Carefree（第 1 章輕快）→ Deliberate Thought（第 2 章開頭的痛）→ DRX 推主堡原聲段**配樂全停** →
  Heroic Age（一年後、杰西 到 2023 冠軍）→ Crossing the Chasm（2024 決賽 1–2 落後到二連霸）→ Deliberate Thought（第 3 章離開，低沉）→ Five Armies（第 4 章 HLE）→
  Volatile Reaction（MSI 決賽 1–2 落後起鼓點加速，延續到 FMVP）→ Killers（第 5 章低谷回到開場主題）→ Inspired（記者會起溫暖，延續到 CTA 與片尾）。`bgm_volume` 0.9。
- **音效**：章名卡 whoosh；鋪陳 riser（0:05、1:3x、2:5x、5:3x）；揭曉 boom（18–0、三個亞軍逐列、2029、逆轉、紅牛名單）；跳字 ding。
- **語氣**：熊博士熱血解說，但熱血不誇大：沒有「最強」「史上最佳」，最高級只用 F14（第一位世界賽二連霸上路）、F27（第一批拿遍 Riot 國際賽）。
- **原聲段**（不壓旁白，中譯字幕；第一次出現時跳字寫場合與日期）：記者會 4 段、比賽解說 4 段、T1 道歉 1 段、MSI 頒獎 3 段、Sheep 1 段，每段 6.5–9.6 秒。

## 對秒結果（11-27 深夜～11-28 用 peek.py 抽格、transcript.py／listen.py 對句子；只抓需要的幾秒）
| 素材 | 方案書／選題單秒數 | 實際採用 | 親眼看到的畫面 | 處理 |
|---|---|---|---|---|
| 記者會 8Cvj3EjwJbA（說話者） | 427.8–485.5 | 436.9–444.9 | 428–484 秒持麥者是**中間座位**；題目框「和 Joe Marsh 代表的摩擦是否成為阻礙」；426 秒左座答「身為總教練」題、488–498 秒右座答「簽 3 年理由」題、645–673 秒中間座位答「和其他隊友的默契」 | **確認是 Zeus 本人說的**（依座位、持麥、題目與內容「我和我的粉絲」判斷，沒有做人臉辨識）→ 冷開場照方案書用本人原聲，不用備案 |
| 記者會 | 427.8–485.5（回收段） | 452.3–461.2、467.7–476.4 | 中間座位持麥 | 第 5 章回收 |
| 記者會（團長） | 485.5–503.7 | 493.3–500.4 | 右座持麥 | 只留「因為他太強」那句 |
| 記者會（見面會尷尬） | 644.4–677.7 | 662.0–670.8（旁白）＋670.9–677.7（原聲） | 中間座位持麥 | |
| 記者會（回歸理由） | 60.5–148.9 | 96.0–103.5（靜音蓋旁白；103.5–118 統籌 11-28 改成理由卡） | 全景：紅衣主持人、兩座召喚師獎盃、中間座位持麥；題目框「回歸 T1 的契機」 | 畫面右上韓文台標、下緣韓文題目框都用 zoom 裁掉 |
| T1 官宣片 gfVF1LRvluY | 60–65.5、67.5–73.5 | 57.6–60.4、62.5–65.4、65.6–74.0 | 58 抱胸、63 比 T1 手勢、66 霓虹 2027、68 2028、71–73 2029、76 WELCOME BACK HOME | 全段靜音 |
| 2022 春季決賽 fZlupZFIEIw | 2000–2168 | 2133.6–2150.0 | 2134 VICTORY、2140 煙火 CHAMPION、2146 選手擁抱「CHAMPION T1」 | 2110–2130 遊戲內是韓文擊殺字幕 → 不用；靜音 |
| 2022 世界賽決賽 b56apBhNYkM | 2088.8–2133.5 | 2086.0–2093.5、2111.0–2134.0 | 2111 DRX 推兵營、2123 主堡、2126–2131 DRX 擁抱「2022 WORLD CHAMPIONS」、2133 一位 T1 選手摀臉 | 摀臉的是誰看不出，旁白不說是誰 |
| 2023 八強 sClE_FbT4X8 | 508.8–561.1 | 509.6–524.0、532.2–539.9 | 518「T1 Zeus is unstoppable!」、524「dominating」 | 解說金句 532.2–539.9 |
| 2023 決賽 g3NcF5Uv-w4 | 613–689 | 637.0–661.0、683.6–688.6 | 646–652 主堡＋五人鏡頭、655–661 Faker 特寫、685 舉盃（背號 ZEUS） | 舉盃段靜音（691 起配樂） |
| 2024 決賽精華 rZHrffKAc6k | 1278–1345.7 | 1303–1312、1321–1346 | 1330 選手鏡頭 ZEUS 歡呼、1333–1342 擁抱、1345 WORLD CHAMPIONS 舞台 | 剪在 1346（1357 起配樂） |
| 2024 全場舉盃 jWjrdz-lLdU（敲頭） | 23237–23400 | 23289.0–23291.9（只當舉盃畫面） | 23281–23299 每 1 秒抽格：舉盃、背號 ZEUS 在右；**看不出敲到頭的那一下** | **敲頭鏡頭不用**（找不到）；舉盃 3 秒靜音 |
| T1 道歉 ZbceyjZpwT4 | 0–11.6、78.6–103.6、255.6–263.3 | 0–3、84.2–90.7（原聲）、90.8–103.6、255.6–263.3（統籌 11-28 刪 40–50、60–72、279–294.3，改成卡片） | 0–11、81–103、256–276、288–294 正面念稿；13–80、280–286 側面特寫；畫面無燒入字幕 | 原聲只用 84.2–90.7 一段，其餘靜音蓋旁白 |
| MSI 回顧 7vOfscfR9WE | 943–1000 | 947–951.4、959–967.6、974–981.8、983–985.5、989–992、996–999.9 | 電影黑邊蒙太奇；965 斯溫；989 彩帶 ZEKA；998 舉盃背號 ZEUS | 蒙太奇有配樂風險 → 全部靜音 |
| MSI 全場 IW6UT0NY_ug | 24965.8–25060.3 | 24987.6–24995.0、25023.3–25031.0、25033–25040、25042.9–25050.6 | 24989 Zeus 舉 MVP 牌；25029 數據條「ZEUS HLE」；25033–25037 近景 | listen：感言是**英文口譯**（字幕標「口譯」） |
| Sheep hs1rAgeB-kw | 19.5–52.5 | 19.5–27.5 | Zeus 白色 HLE 外套正面受訪，無燒入字幕 | zoom 1.6 裁右上浮水印 |
| Caedrel juWt7MO2zMc（F42） | 139.7–171.5 | 只做卡片 | — | transcript：「最後 3 秒左右鎖 蒙多醫生」是**訪問者提問**說的，不是 Zeus；旁白改寫成「訪問者提到」；「猶豫 300 次」是本人（245.2–247.1） |
| s16 紅牛上屆 | — | 不用 | — | 照方案書改用名單卡 |
| s09 T1 送別片 | — | 不用 | — | 照方案書不用 |

"""

FOOTER_MD = """
## 版權與合規（方案書第 5、6 節照做）
- 官方轉播單段 ≤10 秒（最長 9.6 秒）；解說原聲只留金句；精華都剪在配樂出現前（2023 決賽 688.6、2024 決賽 1346.0）；舉盃段、回顧蒙太奇、T1 官宣片一律靜音。
- 不用電視台畫面（KNN、TJB、愛爾達）；亞運只做卡片。不用變調、鏡像、改速。
- 自製畫面（數據卡＋熊博士＋片尾）約 320 秒；第三方畫面約 232 秒＝42%（官方轉播＋官方 YouTube＋媒體）。統籌 11-28 把道歉影片 2 段、記者會全景 1 段換成卡片（原本 266 秒＝48%）；同一來源連續最長 28 秒（MSI 頒獎，中間換 4 個鏡頭）。
- 記者會鏡頭全片 3 次：0:00、7:2x–7:5x 連續段、8:1x–8:2x 尷尬段（方案書 ≤3）。
- 畫面字不含韓文：記者會用 zoom 裁掉韓文題目框與台標；credit 用 Kukinews（原名 쿠키뉴스 只寫在說明欄）。
- 結尾停在「穿回 T1 戰袍上場的第一場，還要再等」；不寫 12-5 是回歸首戰、不猜個人行程、不寫 2027 開賽日期。

## 交給 Antigravity 的算圖順序
1. `anim_bear.py render data\\anim\\zeus_doc_intro.json --aspect 16:9`（bridge、cta 同樣）→ 用 `preview` 抽幾格看熊與黑板字。
2. `say_check.py data\\plans\\2026-11-27_zeus-doc-long.json`（build_plan.py 已用同一聲線實測過，理論上全過）。
3. 先剪第 1–34 段（0:00–3:37）給總監看版面，再背景執行整支 `make_short.py data\\plans\\2026-11-27_zeus-doc-long.json`。
4. 交件前 `sheet.py --every 5`、`audio_check.py`、`gap_check.py`；特別看：記者會 zoom 有沒有露出韓文題目框、跳字 y=0.19 有沒有壓到數據卡標題、道歉影片 279–294 秒的畫面。
"""
