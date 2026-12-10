"""產生第 1 集〈索羅斯與 1992 黑色星期三〉的場景 JSON（data/anim/ep01_soros.json）。
旁白、數字都對應 data/plans/2026-11-25_finance-soros_方案.md（v2）與 data/briefs/2026-11-25_finance-soros.json 的事實編號。
改內容就改這支，再跑：.venv\\Scripts\\python.exe data\\anim\\build_ep01.py
"""
import json
from pathlib import Path

RED, GREEN, GOLD = [180, 40, 40], [30, 130, 70], [190, 150, 60]


def bear(poses, x=0.22, vx=0.5, plush_h=0.76, v_h=0.48):
    return {"x": 0.2, "y": 0.86, "height": 0.78, "poses": [{"t": t, "pose": p} for t, p in poses],
            "vertical": {"x": 0.5, "y": 0.86, "height": 0.42},
            "plush": {"x": x, "y": 0.8, "height": plush_h, "vertical": {"x": vx, "y": 0.88, "height": v_h}}}


def scene(sid, bg, say, els=(), poses=(("rest", 0),), tr="fade", bear_on=True, cam=None, sfx=None, tail=0.5, **kw):
    # kw 可帶 bgm＝從這個場景起換配樂（引擎 11-25 支援場景層級 bgm）
    s = {"id": sid, "background": bg, "say": say, "transition": tr, "tail": tail, "elements": list(els)}
    if bear_on:
        s["bear"] = bear([(t, p) for p, t in poses])
    if cam:
        s["camera"] = cam
    if sfx:
        s["sfx"] = sfx
    s.update(kw)
    return s


def T(text, box, size=0.07, start=0.3, **k):
    return {"type": "text", "text": text, "box": box, "size": size, "start": start, "align": "center",
            "style": k.pop("style", "plain"), "in": k.pop("in_", "up"), **k}


def tag(text, box, start=0.5, bg=RED, v=None):
    e = {"type": "tag", "text": text, "box": box, "start": start, "anchor": "topright", "bg": bg, "opacity": 0.85}
    if v:
        e["vertical"] = {"box": v}
    return e


def counter(value, suffix, label, start=0.4, frm=0, decimals=0, box=(0.42, 0.18, 0.52, 0.4), vbox=(0.06, 0.14, 0.88, 0.26), size=0.22, prefix=""):
    if len(suffix.strip()) > 3 or value >= 1000:   # 長單位／四位數：字縮小免得超出框
        size = min(size, 0.16)
    return {"type": "counter", "value": value, "from": frm, "decimals": decimals, "suffix": suffix, "prefix": prefix,
            "label": label, "start": start, "count_seconds": 1.4, "box": list(box), "style": "dark", "size": size,
            "sfx": "ding", "sfx_offset": 1.4, "sfx_volume": 0.4, "vertical": {"box": list(vbox), "size": 0.24}}


def clock(text, start=0.2):
    return {"type": "tag", "text": text, "box": [0.04, 0.06, 0.3, 0.06], "start": start, "anchor": "topleft",
            "bg": [20, 30, 60], "opacity": 0.9, "vertical": {"box": [0.06, 0.06, 0.6, 0.05]}}


BOARD = "board"
S = []

# ── 鉤子 ──
S += [
    scene("h1", "trading", "1992 年 9 月 16 日，上午十一點，英國把利率從百分之十，一口氣調到百分之十二。[T5]",
          [clock("1992.09.16　11:00"), counter(12, "%", "英國利率", frm=10, decimals=0)],
          poses=(("think", 0),), tr="cut", say_delay=0.2),
    scene("h2", "trading", "下午兩點十五分，再宣布調到百分之十五。一天之內，升息兩次。[T5]",
          [clock("14:15"), counter(15, "%", "英國利率", frm=12),
           T("一天升息兩次", [0.42, 0.6, 0.52, 0.08], 0.065, start=2.6, sfx="boom")],
          poses=(("think", 0),), tr="cut", cam={"zoom": [1.0, 1.05], "center": [0.5, 0.5]}),
    scene("h3", "board", "結果當天晚上，英國還是宣布：英鎊退出歐洲匯率機制。而在市場的另一邊，有一家基金，押的正是相反的方向。[T6][S1]",
          [counter(12, "%", "當晚退出 ERM，利率回到", frm=15, start=0.3, box=(0.2, 0.12, 0.6, 0.42), vbox=(0.06, 0.15, 0.88, 0.25)),
           T("另一邊：一家基金押了相反方向", [0.1, 0.66, 0.8, 0.09], 0.065, start=2.0, sfx="boom", sfx_volume=0.5)], bear_on=False, tr="dip",
),
    scene("h4", "study", "大家好，我是熊博士。今天要講這家基金背後的人：索羅斯。據報導，他在這次押注賺進大約十億美元。[S1][S2]",
          [counter(10, "億美元", "據報導獲利約", start=3.0, box=(0.42, 0.18, 0.52, 0.36)), ],
          poses=(("wave", 0), ("explain", 2.2)), tr="fade", say_delay=0.5),
    scene("h5", "study", "一個國家的央行，為什麼守不住？我們一步一步看。",
          [{"type": "title", "box": BOARD, "text": "索羅斯", "sub": "一個晚上，英國央行讓步了", "start": 0.3, "style": "chalk", "sfx": "pop"}],
          poses=(("point", 0.4),)),
]
# ── 第 1 章 他是誰 ──
TL = lambda ev, start=0.4: {"type": "timeline", "events": [{"date": d, "text": t} for d, t in ev], "box": BOARD,
                           "start": start, "interval": 1.6, "style": "chalk", "sfx": "ding", "sfx_volume": 0.3}
S += [
    scene("c1a", "study", "索羅斯 1930 年出生在匈牙利布達佩斯。二戰期間，他的猶太家庭靠著假身分文件活了下來。[B1][B2]",
          [TL([("1930", "出生於匈牙利布達佩斯"), ("1944–45", "家人以假身分文件存活")])], poses=(("point", 0.5),),
          tr="dip", chapter="他是誰"),
    scene("c1b", "study", "1947 年他到了倫敦，一邊當鐵路搬運工、服務生，一邊在倫敦政經學院念書，在那裡接觸到哲學家卡爾・波普的想法。這位哲學家的想法，後來變成了他看市場的方式，等一下揭曉。[B3][R1]",
          [{"type": "bullets", "items": ["打工：鐵路搬運工、服務生", "倫敦政經學院（LSE）", "哲學家 卡爾・波普"], "box": BOARD, "start": 1.0, "interval": 2.2, "style": "chalk"},
           T("等一下揭曉 ？", [0.42, 0.72, 0.5, 0.07], 0.055, start=10.5, sfx="pop")],
          poses=(("explain", 0), ("think", 10.0))),
    scene("c1c", "study", "1956 年，他移民美國進入華爾街，1970 年代初和吉姆・羅傑斯成立自己的基金公司，旗下基金後來取名量子基金，名字來自物理學的測不準原理，意思是市場永遠在變動。[B5][Q2][Q3]",
          [TL([("1956", "移民美國"), ("1970 年代初", "和羅傑斯創業"), ("1979", "改名量子基金")], start=0.3),
           T("量子＝測不準：市場永遠在變", [0.42, 0.74, 0.52, 0.06], 0.045, start=9.0)],
          poses=(("point", 0.3),)),
    scene("c1d", "board", "根據 1999 年出版的公司史資料，從他 1969 年管理的第一檔基金算起，到 1980 年底，淨值成長了百分之三千三百六十五，同期標普指數只漲了百分之四十七。[Q1][Q4]",
          [counter(3365, "%", "基金淨值 1969 底–1980 底（累計）", start=1.0, box=(0.08, 0.15, 0.4, 0.45), vbox=(0.06, 0.12, 0.88, 0.22), size=0.18),
           counter(47, "%", "同期標普指數", start=6.5, box=(0.52, 0.15, 0.4, 0.45), vbox=(0.06, 0.4, 0.88, 0.22), size=0.18),
           T("出處：International Directory of Company Histories, 1999（累計，非年化）", [0.05, 0.66, 0.9, 0.05], 0.03, start=1.0)],
          bear_on=False),
    scene("c1e", "study", "1988 年，史丹利・德魯肯米勒加入，隔年接下主要操盤。記住這個名字，等一下英鎊之戰會再出現。[Q7]",
          [T("史丹利・德魯肯米勒", BOARD, 0.07, start=0.5, style="chalk"),
           T("記住他", [0.5, 0.72, 0.35, 0.07], 0.06, start=4.5, sfx="pop")], poses=(("point", 0.5), ("explain", 4.0))),
]
# ── 第 2 章 英鎊為什麼被卡住 ──
S += [
    scene("c2a", "study", "要看懂這場仗，先講一個規則：歐洲匯率機制，簡稱 ERM。加入的國家承諾，自己的貨幣對其他成員國的貨幣，都只能在一個區間裡波動，其中最關鍵的是德國馬克。[E1]",
          [{"type": "title", "box": BOARD, "text": "ERM 歐洲匯率機制", "sub": "匯率不能跑出這個框", "start": 0.4, "style": "chalk"},
           {"type": "flags", "items": [{"code": "UK", "label": "英鎊"}, {"code": "DE", "label": "德國馬克"}], "box": [0.45, 0.7, 0.45, 0.12], "start": 7.0}],
          poses=(("point", 0.4),), tr="dip", chapter="英鎊為什麼被卡住"),
    scene("c2b", "board", "英國在 1990 年加入，匯率定在 1 英鎊兌 2.95 德國馬克，可以上下波動百分之六。事後不少分析認為，這個價格一開始就定得太高。[E1][E2]",
          [counter(2.95, " 馬克", "1990 年入會匯率（1 英鎊兌）", start=0.6, frm=2.0, decimals=2, box=(0.15, 0.15, 0.7, 0.4), vbox=(0.06, 0.15, 0.88, 0.25)),
           T("可上下波動 ±6%", [0.15, 0.6, 0.7, 0.07], 0.06, start=4.0),
           T("事後不少分析：定得太高", [0.15, 0.7, 0.7, 0.06], 0.05, start=6.5),
           T("出處：Economics Observatory（Turner 2022）", [0.05, 0.82, 0.9, 0.04], 0.028, start=0.6)], bear_on=False),
    scene("c2c", "study", "接著德國統一，政府大量花錢，德國央行為了壓住通膨不斷升息。錢往德國跑，英國想守住匯率，利率也只能跟著維持在高點。[E3]",
          [{"type": "bullets", "items": ["德國統一 → 政府大量花錢", "德國央行升息壓通膨", "資金流向德國", "英國：利率只能維持高點"], "box": BOARD, "start": 0.4, "interval": 2.6, "style": "chalk"}],
          poses=(("explain", 0), ("point", 5.0))),
    scene("c2d", "trading", "問題是，英國當時陷入衰退，通膨已經從百分之九點二降到三點七，利率卻降不下來。房貸族喘不過氣，政府非常怕再升息，市場也看出了這個猶豫。[E4][E5]",
          [counter(3.7, "%", "英國通膨（1990/10 → 1992/8）", frm=9.2, decimals=1, start=0.8),
           T("利率卻降不下來", [0.42, 0.6, 0.52, 0.07], 0.06, start=5.0, sfx="boom", sfx_volume=0.5)],
          poses=(("think", 0),)),
    scene("c2e", "study", "9 月 15 日晚上，德國央行總裁施萊辛格對記者表示，更全面的匯率調整效果會更好。這番話當晚就傳遍市場；他後來寫道，對這番話至今感到遺憾。[T2]",
          [{"type": "quote", "text": "更全面的匯率調整，效果會更好", "author": "德國央行總裁 施萊辛格，1992/9/15（轉述）", "box": BOARD, "start": 0.6, "style": "chalk"},
           T("他後來：至今感到遺憾", [0.45, 0.74, 0.45, 0.06], 0.045, start=8.0)], poses=(("point", 0.5), ("think", 7.5))),
]
# ── 放空是什麼 ──
S += [
    scene("s1", "board", "先停一下，搞懂一件事：押一種貨幣會跌，要怎麼賺錢？方法叫做「放空」。",
          [{"type": "title", "box": BOARD, "text": "放空是什麼？", "sub": "觀念課", "start": 0.3, "style": "chalk", "sfx": "pop"}],
          bear_on=False, tr="cut", chapter="放空是什麼"),
    scene("s2", "study", "先借來英鎊，馬上換成德國馬克。等英鎊真的貶值了，只要用比較少的馬克，就能換回同樣多的英鎊還掉，中間的差額，就是獲利。",
          [{"type": "bullets", "items": ["① 借英鎊", "② 換成德國馬克", "③ 英鎊貶值", "④ 用較少的馬克換回英鎊還掉", "差額＝獲利"], "box": BOARD, "start": 0.5, "interval": 2.1, "style": "chalk", "sfx": "ding", "sfx_volume": 0.3}],
          poses=(("point", 0.4),)),
    scene("s3", "study", "反過來，如果英鎊沒跌，放空的人就會虧錢。所以這是一場賭英國守不守得住的對決。",
          [T("英國央行　vs　放空的市場", BOARD, 0.07, start=2.5, style="chalk", sfx="boom", sfx_volume=0.5)],
          poses=(("explain", 0), ("point", 2.5))),
]
# ── 第 3 章 黑色星期三 ──
S += [
    scene("b1", "trading", "9 月 16 日，倫敦還沒開盤，英鎊在隔夜交易就已經跌破了下限。[T3]",
          [clock("1992.09.16　開盤前"), T("英鎊：跌破 ERM 下限", [0.42, 0.3, 0.52, 0.1], 0.07, start=1.5, sfx="boom")],
          poses=(("think", 0),), tr="dip", chapter="黑色星期三"),
    scene("b2", "trading", "早上八點，英格蘭銀行開始買進英鎊，先買三億兩千五百萬，到九點，已經花掉超過十億英鎊。[T4]",
          [clock("08:00 → 09:00"), counter(10, " 億英鎊＋", "英格蘭銀行買進英鎊（到 9 點）", start=0.6, frm=3)],
          poses=(("explain", 0),)),
    scene("b3", "trading", "上午十一點，政府宣布升息到百分之十二。平常升息會在九點四十五分公布，這次拖到十一點，顯示內部還在爭論。[T5]",
          [clock("11:00"), counter(12, "%", "英國利率", frm=10),
           T("平常 9:45 公布", [0.42, 0.6, 0.52, 0.06], 0.05, start=4.5)], poses=(("point", 0.3),)),
    scene("b4", "trading", "下午兩點十五分，再宣布升到百分之十五。可是英鎊，還是貼在下限動不了。[T5]",
          [clock("14:15"), counter(15, "%", "英國利率", frm=12),
           T("英鎊：還是動不了", [0.42, 0.6, 0.52, 0.07], 0.06, start=3.5)], poses=(("think", 0),),
          sfx=[{"t": 1.6, "file": "boom", "volume": 0.5}]),
    scene("b5", "board", "這一天，英格蘭銀行幾個小時內就動用了超過兩百二十億美元的外匯存底。可是當時全球外匯市場一天的交易量，是這個數字的三十九倍。[T8]",
          [counter(220, " 億美元＋", "英格蘭銀行當天動用的外匯存底", start=0.8, box=(0.08, 0.15, 0.4, 0.42), vbox=(0.06, 0.12, 0.88, 0.22), size=0.17),
           counter(39, " 倍", "全球外匯日交易量是它的", start=6.0, box=(0.52, 0.15, 0.4, 0.42), vbox=(0.06, 0.4, 0.88, 0.22), size=0.2),
           T("出處：Naef 2022；日交易量 BIS 1993", [0.05, 0.66, 0.9, 0.05], 0.03, start=0.8)], bear_on=False),
    scene("b6", "study", "下午四點，英國央行通知其他國家的央行；當天晚上，財政大臣拉蒙特正式宣布，英國暫時退出歐洲匯率機制，原本要隔天生效的第二次升息也撤回了。[T6]",
          [{"type": "timeline", "events": [{"date": "16:00", "text": "通知其他央行"}, {"date": "當晚", "text": "財政大臣拉蒙特宣布暫時退出 ERM"}, {"date": "", "text": "15% 升息撤回"}], "box": BOARD, "start": 0.4, "interval": 3.0, "style": "chalk"}],
          poses=(("point", 0.4), ("think", 8.0))),
    scene("b7", "trading", "站在另一邊的，正是索羅斯的基金。據英國《泰晤士報》報導，他們放空了大約一百億美元的英鎊。[S1]",
          [counter(100, " 億美元", "據報導放空英鎊約", start=1.5), tag("據報導", [0.42, 0.13, 0.52, 0.05], v=[0.06, 0.1, 0.88, 0.05])],
          poses=(("explain", 0),)),
    scene("b8", "study", "據德魯肯米勒自己事後的說法，賣英鎊是他的主意，而索羅斯要他押得更大。[S3]",
          [T("德魯肯米勒（事後口述）：", BOARD, 0.055, start=0.4, style="chalk"),
           T("索羅斯要他押得更大（轉述）", [0.45, 0.62, 0.45, 0.09], 0.055, start=4.0, sfx="pop")], poses=(("think", 0), ("point", 3.8))),
    scene("b9", "trading", "據多家媒體報導，這筆交易最後賺進大約十億美元，後來財經媒體常稱索羅斯為「擊垮英格蘭銀行的人」。[S2][S5]",
          [counter(10, " 億美元", "據報導獲利約", start=0.6),
           T("「擊垮英格蘭銀行的人」（媒體稱號）", [0.42, 0.6, 0.52, 0.07], 0.045, start=4.5)],
          poses=(("explain", 0),), tr="fade"),
    scene("b10", "board", "英國這邊，財政部 2005 年公開的文件估計，這次干預的淨機會成本約三十三億英鎊。[T9]",
          [counter(33, " 億英鎊", "淨機會成本（不是直接虧損）", start=0.6, box=(0.15, 0.15, 0.7, 0.42), vbox=(0.06, 0.15, 0.88, 0.25)),
           T("出處：英國財政部 2005 年公開文件", [0.05, 0.66, 0.9, 0.05], 0.03, start=0.6)], bear_on=False),
]
# ── 第 4 章 反身性 ──
S += [
    scene("r1", "study", "還記得那位哲學家嗎？索羅斯自己是怎麼理解市場的？他在 1987 年的書《金融煉金術》裡，提出一個概念，叫做「反身性」。[R1]",
          [{"type": "title", "box": BOARD, "text": "反身性", "sub": "《金融煉金術》1987", "start": 2.5, "style": "chalk", "sfx": "pop"}],
          poses=(("think", 0), ("point", 2.5)), tr="dip", chapter="反身性"),
    scene("r2", "study", "他的定義是：市場參與者的看法會影響事件，事件發生之後，又回過頭來改變大家的看法，形成雙向的回饋。[R2]",
          [{"type": "cycle", "nodes": ["參與者的看法", "影響事件", "事件改變看法"], "box": BOARD, "start": 0.6, "direction": "cw", "spin_seconds": 2.5, "style": "chalk", "sfx": "whoosh", "sfx_volume": 0.4}],
          poses=(("point", 0.4),)),
    scene("r3", "study", "他自己舉的例子是房地產：銀行放寬貸款，房價上漲；房子看起來更值錢，銀行就更敢借。直到有一天反轉，大家被迫賣房，價格一路往下。[R3]",
          [{"type": "cycle", "nodes": ["放寬貸款", "房價上漲", "擔保品更值錢", "更敢借錢"], "box": BOARD, "start": 0.5, "direction": "cw", "spin_seconds": 2.0, "style": "chalk"},
           T("直到反轉：被迫賣房，價格下跌", [0.42, 0.74, 0.52, 0.07], 0.05, start=9.5, sfx="boom", sfx_volume=0.5, color=[230, 80, 70])],
          poses=(("explain", 0), ("point", 4.0))),
    scene("r4", "study", "用反身性來看 1992 年的英鎊，就是反方向的循環：市場越不相信英國守得住，賣的人越多；英國守得越吃力，市場就越不相信。[R4]",
          [{"type": "cycle", "nodes": ["越不相信", "越多人賣英鎊", "英國越吃力", "更不相信"], "box": BOARD, "start": 0.8, "direction": "cw", "down": True, "spin_seconds": 2.0, "style": "chalk", "sfx": "boom", "sfx_volume": 0.4},
           tag("用反身性來看＝本頻道解讀", [0.42, 0.11, 0.5, 0.05], start=0.6, bg=[60, 60, 60], v=[0.06, 0.1, 0.88, 0.05])],
          poses=(("point", 0.5),)),
    scene("r5", "study", "用這個角度看，市場押的不只是英鎊會跌，而是這個循環一旦轉起來，英國撐不住。[R4]",
          [T("循環一旦轉起來，英國撐不住", BOARD, 0.065, start=0.6, style="chalk")], poses=(("explain", 0),)),
]
# ── 第 5 章 之後 ──
S += [
    scene("a1", "study", "黑色星期三之後，英國不再把匯率當目標，改成以控制通膨為目標。[T11]",
          [T("匯率目標 → 通膨目標", BOARD, 0.08, start=0.6, style="chalk")], poses=(("point", 0.4),), tr="dip", chapter="之後"),
    scene("a2", "board", "五年後，1997 年亞洲金融危機爆發，馬來西亞首相馬哈地公開指責貨幣投機者。[A1][A2]",
          [T("1997 亞洲金融危機", [0.1, 0.12, 0.8, 0.1], 0.07, start=0.3),
           T("馬哈地：公開指責貨幣投機者（轉述）", [0.1, 0.35, 0.8, 0.2], 0.06, start=3.0)], bear_on=False),
    scene("a3", "board", "1999 年受訪時，索羅斯承認，他的基金早期曾賣出泰銖，但說泰銖貶值「不管我們有沒有建立部位，都必然會發生」。[A4]",
          [{"type": "quote", "text": "不管我們有沒有建立部位，都必然會發生", "author": "索羅斯，1999 年紐約書評專訪（也承認早期曾賣出泰銖）", "box": [0.1, 0.25, 0.8, 0.4], "start": 0.5}], bear_on=False),
    scene("a4", "study", "這段爭議，直到 2006 年兩人在吉隆坡見面，馬哈地事後表示，接受索羅斯不必為那次危機負責。[A6]",
          [TL([("2006", "馬哈地：接受他不必負責"), ("2011", "退回外部資金，轉型家族辦公室")], start=0.4)],
          poses=(("point", 0.4),), tail=1.2),
]
# ── 收尾 ──
S += [
    scene("e1", "study", "索羅斯留下來的，不是一套賺錢公式，而是一個提醒：大家的看法，本身就會改變價格。",
          [T("大家的看法，本身就會改變價格", BOARD, 0.065, start=3.0, style="chalk")], poses=(("explain", 0),),
          cam={"zoom": [1.06, 1.0], "center": [0.5, 0.5]}, chapter="收尾"),
    scene("e2", "study", "下一集，熊博士想講另一場驚心動魄的金融事件：日本泡沫，還是長期資本管理公司 LTCM？想先聽哪一個，留言告訴我。",
          [{"type": "bullets", "items": ["A　日本泡沫", "B　LTCM 長期資本管理公司"], "box": BOARD, "start": 2.5, "interval": 2.0, "style": "chalk"}],
          poses=(("point", 2.0), ("wave", 9.0))),
    scene("e3", "gradient", "本片只做知識介紹，不構成任何投資建議。我們下次見。",
          [T("本片只做知識介紹，不構成任何投資建議", [0.1, 0.4, 0.8, 0.1], 0.05, start=0.3)], bear_on=False, tail=1.5),
]

doc = {
    "title": "熊博士金融知識 第 1 集：索羅斯與 1992 黑色星期三",
    "voice": "zh-CN-YunxiNeural", "rate": "+0%", "character": "plush", "glasses": True,
    "bgm": {"mood": "calm", "name": "Deliberate Thought"}, "bgm_volume": 0.14,
    "scenes": S,
}
# 使用者 11-25：戴眼鏡版；v2 照片熊以正面主持為主，point／wave 不用（接縫明顯），少數場景側身看黑板（look）
LOOK = set()   # 統籌 11-25：側身 look 眼鏡與手臂對位怪，先不用
for s in S:
    b = s.get("bear")
    if not b:
        continue
    for p in b["poses"]:
        p["pose"] = {"point": "explain", "wave": "rest"}.get(p["pose"], p["pose"])
    if s["id"] in LOOK:
        b["poses"] = [{"t": 0, "pose": "rest"}, {"t": 0.6, "pose": "look"}, {"t": 5.0, "pose": "explain"}]
BGM = {"h1": ("epic", "Killers"), "h4": ("calm", "Deliberate Thought"), "c2e": ("epic", "Crossing the Chasm"),
       "s1": ("calm", "Deliberate Thought"), "b1": ("epic", "Volatile Reaction"), "r1": ("calm", "Deliberate Thought"),
       "e1": ("calm", "Inspired")}
for s_ in S:
    if s_["id"] in BGM:
        m, n = BGM[s_["id"]]
        s_["bgm"] = {"mood": m, "name": n}
# 旁白裡的 [事實編號] 只是給審稿看的，不念出來
import re
for s in S:
    s["facts"] = re.findall(r"\[([A-Z]\d+)\]", s["say"])
    s["say"] = re.sub(r"\[[A-Z]\d+\]", "", s["say"]).strip()
out = Path(__file__).with_name("ep01_soros.json")
out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
print("寫出", out, "場景", len(S), "旁白字數", sum(len(s["say"]) for s in S))
