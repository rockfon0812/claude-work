"""B 組 plan 產生器：分鏡用「原片秒數」寫在 SHOTS，換算成 reel_b.mp4 的秒數後寫出 data/plans/2026-12-02_keria-v3b.json。

用法：.venv\\Scripts\\python.exe data\\work\\keria_pacify\\stack_b\\make_plan.py [--loud]
  --loud  量每段原聲的響度（調 volume 用），不寫 plan
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FF = ROOT / ".venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
REEL = "data/work/keria_pacify/stack_b/reel_b_big.mp4"   # v3 遊戲區放大版（v2：reel_b.mp4）
IDX = json.loads((ROOT / "data/work/keria_pacify/stack_b/reel_b_big_index.json").read_text(encoding="utf-8"))["clips"]
CREDIT = "2026-11-30 Keria 直播（SOOP）｜YouTube 轉載"  # 畫面字不放韓文（字型會變方框）；完整出處含頻道名寫在說明欄

SCARE, SWEAT = "FF3B3B", "5CD6FF"
# clip, 原片起, 原片訖, 其他欄位；subs 用原片秒數 [起, 訖, 字]
SHOTS = [
    # 鉤子：第二次鬼臉（2577.3）→ 2577.7 抱頭
    dict(clip="m15", a=2577.3, b=2578.0, fx="zoomin", sfx=[{"name": "boom", "at": 0.0}],
         note="鬼臉滿版跳出（第二次被抓），Keria 0.4 秒後雙手抓頭", src="無台詞（鬼臉音效）"),
    dict(clip="m15", a=2578.0, b=2579.6, transition="cut", volume=0.3,
         say="已經第二次了，倒回開局",
         note="Keria 雙手抱頭、皺眉，之後摸耳朵；遊戲畫面全黑", src="2579.2 有人說「죽었어?」（誰說的不確定，壓低）"),
    # 起：開局找人
    dict(clip="m01", a=573.8, b=577.35, transition="flash",
         sfx=[{"name": "whoosh", "at": -0.2}],
         callout={"text": "《Pacify》開局", "at": 0.15, "dur": 1.6},
         subs=[[574.7, 575.75, "欸，這怎麼打不開？｜"], [575.75, 576.85, "欸，怎麼打不開？｜"]],
         note="暗走廊、正對木門；Keria 低頭盯螢幕講話", src="야 왜 안 열려 이거? 야 왜 안 열려?（574.7–576.6）"),
    dict(clip="m02", a=581.6, b=584.85, transition="cut",
         callout={"text": "Wooje＝Zeus", "at": 0.55, "dur": 1.6},
         subs=[[581.9, 582.95, "喂，Wooje！｜"], [583.0, 584.1, "欸？你在哪？｜"], [584.1, 584.85, "喔，在這｜"]],
         note="暗走廊和樓梯，584.5 戴帽子隊友從樓梯下來", src="어? 야 우제야! … 어딨어? … 어 여기 있다（581.7–584.7）"),
    dict(clip="m03", a=585.3, b=590.65, transition="cut", fx="zoomin",
         callout={"text": "是隊友啦", "at": 2.3, "dur": 1.6, "color": SCARE},
         sfx=[{"name": "pop", "at": 2.0}],
         subs=[[585.45, 587.0, "什麼？！｜什麼？！｜什麼？！"], [587.0, 590.55, "（尖叫）｜"]],  # 「왜 왜 왜」在成品窄窗重聽聽不到，不上
         note="587.3 戴帽子隊友抱著娃娃從黑暗門口衝出來（不是鬼）；Keria 張大嘴邊叫邊笑", src="뭐야?! ×3 왜 왜 왜 —（尖叫）"),
    # 承：流汗伏筆、找 Peyz、第一次看到鬼
    dict(clip="m04", a=610.2, b=611.95, transition="cut",
         callout={"text": "流汗 Lv.1", "at": 0.2, "dur": 1.5, "color": SWEAT},
         subs=[[610.35, 611.95, "啊，我手汗好多｜"]],
         note="閣樓轉下樓，前方隊友背影；Keria 低頭講話", src="아, 손에 땀이 너무 나"),
    dict(clip="m05", a=623.0, b=624.95, transition="cut",
         callout={"text": "Suhwan＝Peyz", "at": 0.5, "dur": 1.4},
         subs=[[623.15, 623.9, "欸怎麼辦……｜"], [623.9, 624.95, "Suhwan 怎麼辦？｜"]],
         note="臥室，隊友站在床邊；Keria 皺眉", src="야 어떡해… 수환아 어떡해?"),
    dict(clip="m06", a=627.85, b=632.2, transition="cut", fx="zoomin",
         callout={"text": "鬼！", "at": 1.15, "dur": 1.2, "color": SCARE},
         sfx=[{"name": "boom", "at": 1.15}],
         subs=[[628.0, 628.95, "欸……門……｜"], [629.25, 631.8, "（尖叫）｜"]],
         note="629.0 長髮白衣鬼從左邊撲進臥室；629.5 Keria 往右後方一彈、嘴張到最大", src="야 옆에… 문이…（聽不清，不翻）— 으아아아!"),
    dict(clip="m07", a=1052.75, b=1055.2, transition="cut", sfx=[{"name": "whoosh", "at": -0.2}],
         subs=[[1052.95, 1053.95, "哇，真的超可怕……｜"], [1053.95, 1055.05, "Suhwan 你在哪？｜"]],
         note="黑白格地板的房間；Keria 眼睛睜大、表情緊繃", src="와 진짜 개무서워… 수환아 어디야?"),
    dict(clip="m08", a=1149.55, b=1152.8, transition="cut",
         callout={"text": "流汗 Lv.2", "at": 0.35, "dur": 1.5, "color": SWEAT},
         subs=[[1149.65, 1150.25, "哇，我真的｜"], [1150.25, 1151.2, "全身都在冒汗｜"]],
         note="1150 扯衣領、1150.5 拿下耳機、1151.5 起身離開畫面（遊戲停在樓梯）", src="와, 나 진짜 온몸에 땀이 나"),
    # 轉：立 flag → 5 秒後隊友被抓 → 變娃娃 → 救人方法 → 被追 → 第一次鬼臉
    dict(clip="m09", a=1383.05, b=1385.5, transition="cut", sfx=[{"name": "whoosh", "at": -0.2}, {"name": "riser", "at": 1.45}],
         subs=[[1383.25, 1383.85, "哇……｜"], [1383.85, 1385.5, "可是這遊戲｜也太簡單了吧？"]],
         note="地下室焚化爐前，隊友在旁邊；Keria 表情輕鬆", src="와… 근데 이거 너무 쉬운데, 게임이?"),
    dict(clip="m10", a=1390.85, b=1395.75, transition="flash", fx="zoomin",
         callout={"text": "5 秒後", "at": 0.0, "dur": 0.9, "color": SCARE},
         sfx=[{"name": "boom", "at": 0.15}],
         subs=[[1390.9, 1392.3, "欸欸欸欸——！｜"], [1392.3, 1395.65, "（尖叫）｜"]],
         note="1391.0 鬼從左邊撲上來抓住戴帽子的隊友；Keria 眼睛睜大、嘴張到最大，轉身往樓梯跑", src="야야야야—!（尖叫）"),
    dict(clip="m11", a=1407.0, b=1408.7, transition="cut",
         callout={"text": "隊友", "at": 0.2, "dur": 1.4},
         subs=[[1407.25, 1408.65, "我變成娃娃了啦｜"]],
         note="一樓走廊，1408 黑白格地板上有一個小娃娃；Keria 閉嘴（說話的是隊友）", src="나 인형 됐어, 아—（隊友，不確定是誰）"),
    dict(clip="m12", a=1467.85, b=1469.95, transition="cut",
         callout={"text": "救人方法？", "at": 0.3, "dur": 1.6},
         subs=[[1468.0, 1469.95, "聽說把膚色娃娃｜拿給鬼就可以了？"]],
         note="二樓走廊、欄杆；Keria 平靜，像在念東西", src="살구색 인형을 귀신한테 주면 된다는데?"),
    dict(clip="m13", a=1516.35, b=1519.0, transition="cut",
         callout={"text": "被鬼追", "at": 0.1, "dur": 1.4, "color": SCARE},
         subs=[[1516.4, 1518.85, "（尖叫）｜"]],
         note="走廊、樓梯間一路奔跑；Keria 嘴張成 O 形一直叫", src="（尖叫）"),
    dict(clip="m14", a=1520.55, b=1522.3, transition="cut", fx="zoomin",
         callout={"text": "第 1 次", "at": 0.15, "dur": 1.4, "color": SCARE},
         sfx=[{"name": "boom", "at": 0.05}],
         note="1520.6 鬼臉滿版跳出（第一次被抓），1521.0 雙手抱頭，1521.6 往前彎腰笑出來", src="無台詞（鬼臉音效）"),
    # 合：鬼死了 → 通關頭痛 → 不玩了 → 全身汗 → 想洗澡（循環接回鬼臉）
    dict(clip="m16", a=2653.2, b=2654.8, transition="flash", bgm="funny/Fluffing a Duck",
         sfx=[{"name": "whoosh", "at": -0.2}],
         subs=[[2653.3, 2654.1, "鬼死了！鬼死了！｜"], [2654.1, 2654.8, "這裡！｜"]],
         note="白衣鬼倒在地上趴著；Keria 眼睛睜大在說話", src="귀신 죽었다, 귀신 죽었다, 여기（推定 Keria）"),
    dict(clip="m17", a=2727.3, b=2728.7, transition="cut",
         callout={"text": "通關", "at": 0.1, "dur": 1.2},
         subs=[[2727.55, 2728.65, "我現在頭超痛｜"]],
         note="結局過場 Room 101（鐵窗後有小孩）；Keria 兩隻手臂遮臉往後靠", src="머리 너무 아파 지금（推定 Keria）"),
    dict(clip="m18", a=2756.9, b=2758.55, transition="cut",
         subs=[[2757.2, 2758.5, "那……是不是｜可以不用再玩了？"]],
         note="黑畫面轉大廳；Keria 手撐臉頰、表情很累", src="그럼 그만해도 되는 거 아닌가?（推定 Keria）"),
    dict(clip="m19", a=2768.1, b=2771.3, transition="cut",
         callout={"text": "流汗 Lv.3", "at": 0.3, "dur": 1.5, "color": SWEAT},
         subs=[[2768.4, 2769.75, "啊，可是我現在｜全身都在流汗"], [2769.75, 2771.2, "滑鼠上｜整個都是汗"]],
         note="PACIFY 大廳選單；Keria 身體往前傾、拉衣服", src="아, 나 근데 온몸에 땀이 너무 나 지금. 마우스 땀범벅 됐어"),
    dict(clip="m20", a=2774.2, b=2775.75, transition="cut",
         callout={"text": "流汗 MAX", "at": 0.3, "dur": 1.2, "color": SWEAT},
         subs=[[2774.5, 2775.65, "真的好想洗澡｜"]],
         note="大廳選單；Keria 兩手張開伸向鏡頭", src="샤워하고 싶다 진짜"),
]


# 原聲響度拉平（--loud 量到的 LUFS：尖叫約 -3～-5、說話約 -12～-17）→ 每段都拉到約 -10 LUFS 上下，尖叫仍略大聲
VOL = {"m15": 0.6, "m01": 0.5, "m02": 1.6, "m03": 0.5, "m04": 1.15, "m05": 1.6, "m06": 0.5, "m07": 1.2,
       "m08": 2.0, "m09": 2.2, "m10": 0.5, "m11": 0.9, "m12": 1.3, "m13": 0.45, "m14": 0.6, "m16": 0.75,
       "m17": 1.7, "m18": 1.2, "m19": 1.5, "m20": 1.6}


def reel_t(clip: str, t: float) -> float:
    c = IDX[clip]
    assert c["orig_start"] - 1e-6 <= t <= c["orig_end"] + 1e-6, (clip, t)
    return round(c["reel_start"] + (t - c["orig_start"]), 3)


def loudness(a: float, b: float) -> str:
    r = subprocess.run([str(FF), "-hide_banner", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", str(ROOT / REEL),
                        "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True)
    import re
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return f"I {i[-1] if i else '?'}  peak {p[-1] if p else '?'}"


def main() -> None:
    segs, subs = [], []
    for s in SHOTS:
        a, b = reel_t(s["clip"], s["a"]), reel_t(s["clip"], s["b"])
        if "--loud" in sys.argv:
            sp = [(x, y) for x, y, _ in s.get("subs", [])]
            rng = (reel_t(s["clip"], sp[0][0]), reel_t(s["clip"], sp[-1][1])) if sp else (a, b)
            print(f"{s['clip']} {s['a']}-{s['b']}  vol {s.get('volume', 1.0)}  {loudness(*rng)}")
            continue
        seg = {"start": a, "end": b}
        s.setdefault("volume", VOL[s["clip"]])
        if "callout" in s:
            s["callout"].setdefault("y", 0.05)   # v2：跳字放在遊戲區上方的空帶（0–230），不壓遊戲、不壓字幕
        for k in ("say", "transition", "fx", "callout", "sfx", "volume", "bgm"):
            if k in s:
                seg[k] = s[k]
        seg["note"] = f"[{s['clip']} 原片 {s['a']}–{s['b']}s] {s['note']}"
        seg["source_text"] = s["src"]
        segs.append(seg)
        for x, y, text in s.get("subs", []):
            subs.append([reel_t(s["clip"], x), reel_t(s["clip"], y), text])
    if "--loud" in sys.argv:
        return
    plan = [{
        "style": "gaming",
        "look": "pop",
        "mode": "narrated",
        "orig_volume": 1.0,
        "voice": "zh-CN-YunxiNeural",
        "rate": "+12%",
        "sub_font": "pixel",
        "title": "Keria 又被鬼貼臉",
        "title_seconds": 2.3,
        "word_y": 0.80,   # v3b：完全在視訊框下方（統籌 12-02 建議，不擋 52 秒伸手）
        "title_y": 0.025,  # v3：大標放最上方空帶，不壓遊戲區（190–938）的鬼臉
        "credit_y": 0.85,   # v2：逐詞字幕放視訊框（754–1360）下方
        "source_url": "https://www.youtube.com/watch?v=DAX2vJ15Fps",
        "credit": CREDIT,
        "url": REEL,
        "id": "youtube:DAX2vJ15Fps@574",
        "bgm": "epic/Killers",
        "bgm_volume": 1.0,
        "auto_sfx": False,
        "loop": True,
        "loudness": -14,
        "emphasis": ["Wooje", "Suhwan", "膚色娃娃", "太簡單", "全身", "洗澡", "手汗"],
        "segments": segs,
        "subs": subs,
        "cover": COVER,
        "facts": FACTS,
        "yt_title": "Keria 玩恐怖遊戲 Pacify：開局門打不開，最後只想洗澡 #Shorts",
        "description": DESC,
        "hashtags": ["Shorts", "Keria", "T1", "Pacify", "恐怖遊戲", "英雄聯盟"],
        "style_note": STYLE_NOTE,
    }]
    out = ROOT / "data/plans/2026-12-02_keria-v3b.json"
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"寫入 {out}（{len(segs)} 段、{len(subs)} 句字幕、約 {sum(s['b'] - s['a'] for s in SHOTS):.1f} 秒）")


# 封面雙格（同一段被追的 2 秒內）：上＝1520.8s 鬼臉（遊戲區），下＝1518.8s Keria O 形嘴尖叫（視訊框）
COVER = {"image": "data/work/keria_pacify/stack_b/cover_b_src.png", "text": "Keria|被鬼貼臉兩次", "tag": "T1 直播",
         "note": "上 1520.8s 鬼臉、下 1518.8s 尖叫正臉（同一段被鬼追，相隔 2 秒）；合成見 data/work/keria_pacify/stack_b/"}
FACTS = [
    "F1 素材：2026-11-30 Keria 直播（SOOP），YouTube 새벽 오브 轉載 https://www.youtube.com/watch?v=DAX2vJ15Fps（report）",
    "F2 所有台詞的起訖秒數、韓文原文、翻譯、說話者：data/work/keria_pacify/clipsheet.json（台詞定位員以 listen.py＋faster-whisper＋能量曲線＋嘴型逐格確認）",
    "F3 Wooje＝Zeus 本名、Suhwan＝Peyz 本名；Keria 在 582s 喊「우제야」、623s／1054s 喊「수환아」（clipsheet people_note）",
    "F4 Keria 兩次被鬼臉貼臉：1520.6s（之後變娃娃視角）、2577.3s（clipsheet ghost_events）；每次 0.3–0.4 秒內雙手抱頭",
    "F5 585–590s 的尖叫是戴帽子的隊友抱娃娃從門口衝出來（587.3s），畫面沒有鬼 → 跳字寫「是隊友啦」",
    "F6 1385.3s 說完「這遊戲也太簡單了吧？」後 5.7 秒（1391.0s）鬼抓走隊友；只寫『5 秒後』，不寫因果，被抓的是隊友",
    "F7 流汗三句是並列，不和任何驚嚇連成因果：610.35s 手汗、1149.65s 全身冒汗（之後起身離開）、2768.4s 全身流汗＋滑鼠都是汗、2774.5s 好想洗澡",
    "F8 通關：2653s 鬼倒地「鬼死了」、2725s 起結局過場 Room 101；「贏了」是誰說的不確定，所以不上字幕",
    "F9 Discord 裡還有 Oner（在玩 PUBG），隊友聲音不確定是誰就只寫「隊友」",
]
DESC = ("T1 Keria 2026-11-30 直播玩恐怖遊戲《Pacify》，喊著 Wooje（Zeus）、Suhwan（Peyz）一起找路。"
        "從門打不開、被衝出來的隊友嚇到，到隊友被抓變成娃娃、自己兩次被鬼臉貼臉；通關後說頭好痛、全身是汗、好想洗澡。\n"
        "字幕依韓文原音翻譯，聽不清楚的句子不翻。")
STYLE_NOTE = ("pop 桃紅大標＋像素字體逐詞大字幕（遊戲感），原聲為主、只有開頭一句旁白；"
              "節奏：倒敘鉤子（第二次鬼臉）→ 開局 → 每 2–3 秒一句原聲＋跳字；亮點手法是「流汗 Lv.1→MAX」進度跳字與『5 秒後』時間跳字；"
              "配樂 Killers 墊恐怖感，鬼死了那刻換 Fluffing a Duck 收尾。")

if __name__ == "__main__":
    main()
