"""第 1 集的 3 支導流 Shorts（9:16，不加片尾、結尾接回開頭）。輔助函式沿用 build_ep01.py。
跑：.venv\\Scripts\\python.exe data\\anim\\build_shorts_ep01.py → data/anim/ep01_short{1,2,3}.json
算圖：tools\\anim_bear.py render data\\anim\\ep01_short1.json --aspect 9:16
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import build_ep01 as b  # noqa: E402  （會順便重寫 ep01_soros.json，內容不變）

scene, counter, T, clock, tag = b.scene, b.counter, b.T, b.clock, b.tag
BOARD = "board"
FRONT = lambda *ps: tuple((p, t) for p, t in ps)


def doc(title, scenes, bgm):
    for s in scenes:
        s["facts"] = re.findall(r"\[([A-Z]\d+)\]", s["say"])
        s["say"] = re.sub(r"\[[A-Z]\d+\]", "", s["say"]).strip()
        if s.get("bear"):
            for p in s["bear"]["poses"]:
                p["pose"] = {"point": "explain", "wave": "rest"}.get(p["pose"], p["pose"])
    return {"title": title, "voice": "zh-CN-YunxiNeural", "rate": "+6%", "character": "plush", "glasses": True,
            "bgm": bgm, "bgm_volume": 0.16, "sub_max_chars": 12, "scenes": scenes}


S1 = [
    scene("x1", "trading", "1992 年 9 月 16 日，英國一天之內升息兩次，結果還是輸了。[T5][T6]",
          [clock("1992.09.16"), counter(12, "%", "英國利率", frm=10, start=0.1)], poses=FRONT(("think", 0)), tr="cut", say_delay=0.05),
    scene("x2", "trading", "早上八點，英格蘭銀行開始買英鎊，到九點，已經花掉超過十億英鎊。[T4]",
          [clock("08:00 → 09:00"), counter(10, " 億英鎊＋", "央行買進英鎊", frm=3)], poses=FRONT(("explain", 0)), tr="cut"),
    scene("x3", "trading", "上午十一點，利率從百分之十升到十二。[T5]",
          [clock("11:00"), counter(12, "%", "英國利率", frm=10)], poses=FRONT(("rest", 0)), tr="cut"),
    scene("x4", "trading", "下午兩點十五分，再升到十五。英鎊，還是貼在下限動不了。[T5]",
          [clock("14:15"), counter(15, "%", "英國利率", frm=12)], poses=FRONT(("think", 0)), tr="cut",
          sfx=[{"t": 1.2, "file": "boom", "volume": 0.5}]),
    scene("x5", "board", "當天晚上，英國宣布退出歐洲匯率機制；隔天，利率降回百分之十。[T6][T7]",
          [T("英鎊退出 ERM", BOARD, 0.09, start=0.3, style="chalk"), counter(10, "%", "隔天利率", frm=15, start=3.0)], bear_on=False, tr="cut"),
    scene("x6", "study", "是誰押在另一邊？完整故事，在熊博士的長片。",
          [T("是誰押在另一邊？", BOARD, 0.08, start=0.2, style="chalk")], poses=FRONT(("explain", 0)), tr="cut", tail=0.3),
]
S2 = [
    scene("y1", "board", "1992 年 9 月 16 日，英格蘭銀行幾個小時內，就砸了超過兩百二十億美元的外匯存底，想救英鎊。[T8]",
          [counter(220, " 億美元＋", "英格蘭銀行當天動用", start=0.1, vbox=(0.06, 0.12, 0.88, 0.3))], poses=FRONT(("think", 0)), tr="cut", say_delay=0.05),
    scene("y2", "board", "可是當時全球外匯市場一天的交易量，是這個數字的三十九倍。[T8]",
          [counter(39, " 倍", "全球外匯日交易量是它的", start=0.3, vbox=(0.06, 0.12, 0.88, 0.3)),
           T("出處：Naef 2022；BIS 1993", [0.05, 0.44, 0.9, 0.05], 0.04, start=0.3)], poses=FRONT(("explain", 0)), tr="cut",
          sfx=[{"t": 1.8, "file": "boom", "volume": 0.5}]),
    scene("y3", "trading", "一個國家的存底，對上整個市場。英國當天晚上就宣布，英鎊退出歐洲匯率機制。[T6]",
          [T("一國存底　vs　整個市場", [0.06, 0.15, 0.88, 0.1], 0.07, start=0.3)], poses=FRONT(("think", 0)), tr="cut"),
    scene("y4", "study", "用反身性來看：市場越不相信英國守得住，賣的人越多，英國就越守不住。[R4]",
          [{"type": "cycle", "nodes": ["越不相信", "越多人賣", "越守不住"], "box": BOARD, "start": 0.4, "direction": "cw", "down": True, "spin_seconds": 1.6, "style": "chalk", "sfx": "boom", "sfx_volume": 0.4},
           tag("本頻道解讀", [0.06, 0.1, 0.88, 0.05], start=0.4, bg=[60, 60, 60])], poses=FRONT(("explain", 0)), tr="cut"),
    scene("y5", "study", "那一天到底發生了什麼？完整故事，熊博士的長片講給你聽。",
          [T("220 億 vs ×39", BOARD, 0.09, start=0.2, style="chalk")], poses=FRONT(("rest", 0)), tr="cut", tail=0.3),
]
S3 = [
    scene("z1", "trading", "1992 年，有人放空英鎊，據報導賺進大約十億美元。怎麼做到的？[S2]",
          [counter(10, " 億美元", "據報導獲利約", start=0.05), T("放空一國貨幣？", [0.06, 0.45, 0.88, 0.08], 0.07, start=2.5, sfx="pop")],
          poses=FRONT(("think", 0)), tr="cut", say_delay=0.05),
    scene("z2", "study", "第一步，借來英鎊。第二步，馬上換成德國馬克。第三步，等英鎊貶值。第四步，用比較少的馬克換回英鎊還掉，差額就是獲利。",
          [{"type": "bullets", "items": ["① 借英鎊", "② 換成馬克", "③ 英鎊貶值", "④ 換回英鎊還掉", "差額＝獲利"], "box": BOARD, "start": 0.4, "interval": 2.3, "size": 0.06, "style": "chalk", "sfx": "ding", "sfx_volume": 0.3}],
          poses=FRONT(("explain", 0)), tr="cut"),
    scene("z3", "study", "反過來，如果英鎊沒跌，放空的人就虧錢。",
          [T("英鎊沒跌 → 虧錢", BOARD, 0.08, start=0.3, style="chalk")], poses=FRONT(("think", 0)), tr="cut"),
    scene("z4", "study", "這不是投資方法，是 1992 年真實發生的事。那誰站在另一邊？長片告訴你。",
          [T("誰站在另一邊？", BOARD, 0.08, start=1.5, style="chalk"), tag("不是投資建議", [0.06, 0.1, 0.88, 0.05], start=0.4, bg=[60, 60, 60])],
          poses=FRONT(("explain", 0)), tr="cut", tail=0.3),
]
out = Path(__file__).parent
for n, (title, sc, bgm) in enumerate([
        ("英國一天升息兩次，結果還是輸了", S1, {"mood": "epic", "name": "Volatile Reaction"}),
        ("央行一天砸 220 億美元，為什麼還是守不住？", S2, {"mood": "epic", "name": "Crossing the Chasm"}),
        ("放空一個國家的貨幣，怎麼賺錢？", S3, {"mood": "calm", "name": "Deliberate Thought"})], 1):
    p = out / f"ep01_short{n}.json"
    p.write_text(json.dumps(doc(title, sc, bgm), ensure_ascii=False, indent=1), encoding="utf-8")
    print("寫出", p, "旁白字數", sum(len(s["say"]) for s in sc))
