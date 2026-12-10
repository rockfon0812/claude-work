"""g01 v2 plan 產生器：讀 v1 plan（data/plans/2026-12-02_t1-gartic_v1.json）的故事線，改成 stack 本機素材＋片段內字幕，
並照使用者 12-02 要求把舊的合稱改成「Oner 和 Doran」、照統籌改兩句加料。寫出 data/plans/2026-12-02_t1-gartic.json。
用法：.venv\\Scripts\\python.exe data\\work\\gartic_v2\\make_plan.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V1 = json.loads((ROOT / "data/plans/2026-12-02_t1-gartic_v1.json").read_text(encoding="utf-8"))[0]
IDX = json.loads((ROOT / "data/work/gartic_v2/stack_index.json").read_text(encoding="utf-8"))
SRC = "https://www.youtube.com/watch?v=NrO8g5n5W0A"
CREDIT = "T1 官方 YouTube（2026-10-14 直播精華）"
CALLOUT_Y = 0.492   # 遊戲區（170–896）與視訊框（1106–）之間的字帶上半

# v2 字幕（原片秒數）：每條 ≤13 字一行、不加料；稱呼統一「Oner 和 Doran」
SUBS = {
    "c02": [[593.6, 596.3, "欸怎麼突然抽起菸來哈哈"], [596.9, 598.7, "蛤？這樣居然猜對 Pepero？！"]],
    "c03": [[611.85, 613.5, "可是從 Doran……"], [613.55, 615.9, "變成 Oner 了哈哈"]],
    "c04": [[619.2, 620.75, "啊，真的太好笑了！"]],
    "c05": [[621.1, 623.2, "這張我畫得超神的吧！"], [623.25, 624.75, "（互相甩鍋的 Oner 和 Doran）"]],
    "c06": [[626.9, 628.75, "還不錯，照這樣下去就好！"]],
    "c07": [[638.6, 640.75, "欸？有吵到這麼兇喔？！"]],
    "c08": [[650.1, 652.75, "不是，怎麼會走到這一步啊！"]],
    "c09": [[654.0, 656.75, "（連拳擊手套都畫出來了）"]],
    "c10": [[657.45, 658.28, "這也太超過了吧！"]],
    "c11": [[668.4, 670.9, "（Oner 畫對 Faker 吐舌頭）"], [671.0, 673.15, "被猜成擦口紅的 Oner？！"]],
    "c12": [[678.1, 680.15, "（觀眾直接畫上全妝口紅）"], [680.2, 681.45, "欸這到底是什麼鬼啦！"]],
    "c13": [[723.9, 726.6, "（10 分跑完→Oner 畫 10:00）"], [726.7, 728.75, "被猜成 10 點起床的 Oner！"]],
    "c14": [[729.7, 731.75, "早上 10 點起床哈哈！"]],
}
CALLOUT_TEXT = {"題目：" + "現" + "俊甩鍋": "題目：互相甩鍋"}
SAY_END = "現在 Doran 去了 DK，明年 Oner 和 Doran 要在場上真的打起來了！"

segs = []
for k, (name, s) in enumerate(zip(sorted(IDX), V1["segments"]), 1):
    c = IDX[name]
    assert abs(c["orig_start"] - s["start"]) < 0.3 and abs(c["orig_end"] - s["end"]) < 1e-6, (name, s["start"])   # v3：c03 起點 611.6→611.8
    dur = round(c["orig_end"] - c["orig_start"], 3)
    seg = {"url": c["file"], "start": 0.0, "end": dur}
    for f in ("mute", "volume", "fx", "transition", "say", "sfx"):
        if f in s:
            seg[f] = s[f]
    if "callout" in s:
        co = dict(s["callout"])
        co["text"] = CALLOUT_TEXT.get(co["text"], co["text"])
        co["y"] = CALLOUT_Y
        seg["callout"] = co
    if seg.get("say", "").startswith("現在"):
        seg["say"] = SAY_END
    seg["credit"] = CREDIT
    seg["subs"] = [[round(a - c["orig_start"], 3), round(b - c["orig_start"], 3), t] for a, b, t in SUBS.get(name, [])]
    seg["note"] = f"[{name} 原片 {c['orig_start']}–{c['orig_end']}s｜裁切 {c['crop']}] " + s["note"].replace("現" + "俊", "Oner 和 Doran")
    seg["source_text"] = s["source_text"]
    segs.append(seg)

facts = []
for f in V1["facts"]:
    f = dict(f)
    f["text"] = f["text"].replace("（Doran 與 Oner 本名皆為 Hyeon-jun，合稱" + "現" + "俊雙人組）", "（Doran 與 Oner 本名皆為 Hyeon-jun）")
    facts.append(f)

DESC = (
    "T1 官方 10 月 14 日釋出的直播精華裡，打野 Oner 和觀眾玩 Gartic Phone（傳話畫畫），題目全是 T1 隊友，結果一路越傳越歪笑到崩潰！\n\n"
    "・題目「吃 Pepero 巧克力棒的 Doran」：先被畫得像抽菸竟然還猜對，最後 Oner 自己看錯猜成「喝蛋白粉的 Oner」\n"
    "・題目「互相甩鍋的 Oner 和 Doran」：Oner 自誇畫超好，結果從吵架一路升級成「Doran 和 Oner 大打出手」，連拳擊手套都畫出來，Oner 笑彎腰喊「這也太超過了吧」\n"
    "・題目「對 Faker 吐舌頭的 Oner」：被觀眾看成「擦口紅的 Oner」，直接畫成全妝\n"
    "・題目「Wish Run 10 分鐘跑完的 Oner」：Oner 畫了 10:00，竟被猜成「早上 10 點才起床的 Oner」\n\n"
    "如今 Doran 已轉戰 DK，明年 Oner 和 Doran 真的要在 LCK 賽場上正面對決了！\n\n"
    "資料來源：T1 官方 YouTube《스타, 발로란트, 그리고 갈틱폰 도오페는 언제나 아름답다 [꿀잼.zip #38]》（2026-10-14）、"
    "T1 官方《Thank you, Choi 'Doran' Hyeon-Jun》、Dplus KIA 官方加盟公告（Inven 報導 2026-11-20）。\n"
    "開頭與結尾旁白為 AI 語音，中段保留 T1 官方直播原聲與繁中翻譯字幕。資訊截至 2026-12-01。")

item = {k: V1[k] for k in ("style", "mode", "look", "voice", "rate", "sub_font", "sub_size", "loop", "progress_bar",
                          "loudness", "loudnorm", "title_anim", "id", "bgm", "bgm_volume", "orig_volume", "auto_sfx",
                          "hashtags", "cover")}
item.update({
    "title": "T1傳話畫畫越畫越歪",
    "title_y": 0.02,          # meme 白條 8–164，在遊戲區（170 起）上方
    "sub_margin": 830,        # 一般字幕底線 y=1090：遊戲區與視訊框之間的字帶，不壓臉
    "credit_y": 0.915,        # 出處字 y≈1757：視訊框（到 1668，推近 1.1 倍時到 1739）下方
    "url": segs[0]["url"],
    "source_url": SRC,
    "credit": CREDIT,
    "layout": "fit",
    "yt_title": "Oner 傳話畫畫越畫越歪，最後畫到戴拳套 #Shorts",
    "description": DESC,
    "emphasis": ["Oner", "Doran", "Faker", "DK", "Pepero", "蛋白粉", "互相甩鍋", "打起來", "拳擊手套", "擦口紅", "10 點起床"],
    "facts": facts,
    "design": ("v2（12-02 使用者「畫畫那片的畫面可以調整嗎? 另外○○這個稱呼換掉」，舊稱呼改成 Oner 和 Doran）：改成直式上下分割——上方畫布＋題目（每段依 T1 當下鏡頭各自裁切），"
               "下方 Oner 視訊框放大；Oner 全螢幕臉兩段不拆格、只放大。meme 白條大標移到最上方，跳字與字幕放在畫布和視訊框之間的字帶，出處在視訊框下方。"
               "其餘（故事線、翻譯、配樂 Monkeys Spinning Monkeys、白閃 3 次、開頭結尾旁白、封面）沿用 v1。"),
    "segments": segs,
})
item.pop("subs", None)
out = ROOT / "data/plans/2026-12-02_t1-gartic.json"
out.write_text(json.dumps([item], ensure_ascii=False, indent=1), encoding="utf-8")
txt = out.read_text(encoding="utf-8")
OLD = "現" + "俊"
print(f"寫入 {out}：{len(segs)} 段，總長 {sum(s['end'] for s in segs):.1f}s；含舊稱呼 {txt.count(OLD)} 次")
