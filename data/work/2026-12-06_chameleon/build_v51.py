"""《Faker 的繪畫教室》16:9 長片 v5.1（v5 複審 15/16 PASS 後的上架前小修，docs/reviews/2026-12-08_chameleon-long-v5.md 第五節 A）。

v5 → v5.1：
1. 第 1、2、5 題（fz03 乳牛／fz02 窗簾／fz05 招牌）定格：揭曉前把遊戲裡浮在答案頭上的玩家名牌霧化，揭曉後恢復原樣。
   只霧化遊戲名牌（👍／🔍 數字＋玩家名），T1 浮水印、角標、燒錄字幕、底部觀戰欄一律不動。
2. 「暗架」改「架上」：第 3 題（fz01）放大框文字、總結投票（an04）選項 B；說明欄排行改問句（不先講答案）。
3. 揭曉時間不變：不重跑 TTS，直接沿用 v5_freeze/challenge_timing.json 的逐詞時間；片長也和 v5 相同。
4. 只重做改到的 5 段（新檔放 v51_freeze／v51_anim，檔名不同 → make_short 片段快取只重剪這 5 段）。

用法： python data/work/2026-12-06_chameleon/build_v51.py
"""
import json
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(r"d:\Projects\lol-shorts-agent")
WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
V5_PLAN_BACKUP = WORK / "plan_long_v5_backup.json"
PLAN = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
if not V5_PLAN_BACKUP.exists():
    raise SystemExit("先備份 v5 plan 到 plan_long_v5_backup.json")

# 借用 build_v5.py 的函式與常數（"none" → 不重做任何 v5 素材、不寫 plan）
_argv = sys.argv
sys.argv = [str(WORK / "build_v5.py"), "none"]
_ns = runpy.run_path(str(WORK / "build_v5.py"))
sys.argv = _argv
G = _ns["build_challenge"].__globals__

W, H, FPS = G["W"], G["H"], G["FPS"]
f_pill, f_count, f_sub, f_tag, f_h1, f_h2, f_body, f_small = (
    G[k] for k in ("f_pill", "f_count", "f_sub", "f_tag", "f_h1", "f_h2", "f_body", "f_small"))
draw_centered_pill, draw_badge, writer, close, make_pip, shrink, grab_frame, blurred_bg, fade, rel = (
    G[k] for k in ("draw_centered_pill", "draw_badge", "writer", "close", "make_pip", "shrink", "grab_frame",
                   "blurred_bg", "fade", "rel"))
SAY = G["SAY"]

V5_FREEZE = WORK / "v5_freeze"
V51_FREEZE = WORK / "v51_freeze"
V51_ANIM = WORK / "v51_anim"
for d in (V51_FREEZE, V51_ANIM):
    d.mkdir(parents=True, exist_ok=True)
TIMING = json.loads((V5_FREEZE / "challenge_timing.json").read_text(encoding="utf-8"))

# 遊戲名牌位置（1080p 原尺寸，v5_freeze/*_raw.png 放大 4 倍逐像素量；含外框留白）
TAG_BOXES = {
    "fz03": [(948, 334, 1082, 408)],   # 乳牛頭上「👍1 🔍7 김감독」
    "fz02": [(895, 249, 1028, 325)],   # 窗簾上「👍0 🔍0 준이」
    "fz05": [(895, 266, 1028, 342)],   # 招牌貓臉上「👍7 🔍3 faker」
}


def fog(im: Image.Image, boxes, radius=11, pad=26) -> Image.Image:
    """把 boxes 內的名牌霧化（兩次高斯模糊＋羽化邊），只動這幾個小框。"""
    out = im.copy()
    for (x1, y1, x2, y2) in boxes:
        a, b, c, d = x1 - pad, y1 - pad, x2 + pad, y2 + pad
        reg = im.crop((a, b, c, d)).filter(ImageFilter.GaussianBlur(radius)).filter(ImageFilter.GaussianBlur(radius))
        mask = Image.new("L", reg.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([pad - 8, pad - 8, reg.width - pad + 8, reg.height - pad + 8],
                                               radius=16, fill=255)
        out.paste(reg, (a, b), mask.filter(ImageFilter.GaussianBlur(6)))
    return out


def build_challenge_v51(key, name, src_t, boxes, pip_box, pip_pos, question, reveal_title, note_s1,
                        note_s2, insight_s2, src_t_s2=None, pip_box_s2=None, s1_len=2.3, s2_len=2.5, tag_boxes=None):
    """同 build_v5.build_challenge；差別：時間沿用 v5（不重跑 TTS）、揭曉前名牌霧化。"""
    tm = TIMING[key]["timing"]
    reveal = tm["reveal"]
    step2_t = reveal + s1_len
    dur = round(max(step2_t + s2_len, tm["say_end"] + 0.75), 2)
    assert abs(dur - TIMING[key]["dur"]) < 1e-6, f"{key} 片長和 v5 不同：{dur} vs {TIMING[key]['dur']}"
    base_im = grab_frame(src_t, V5_FREEZE / f"{name}_raw.png")
    base_im_s2 = grab_frame(src_t_s2, V5_FREEZE / f"{name}_raw2.png") if src_t_s2 is not None else base_im
    pre_im = fog(base_im, tag_boxes) if tag_boxes else base_im      # 只有揭曉前用霧化版
    pip1 = make_pip(base_im, pip_box)
    pip2 = make_pip(base_im_s2, pip_box_s2 or shrink(pip_box))
    out = V51_FREEZE / f"{name}.mp4"
    proc = writer(out)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        if t < reveal:
            frame = pre_im.copy()
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            draw_centered_pill(dr, 34, f"熊博士找人挑戰｜{question}", f_pill, (15, 23, 42, 232), (255, 224, 0))
            cx, cy, r = 1765, 290, 68
            if t < tm["t3"]:
                cd, frac = "?", (t * 1.6) % 1.0
            elif t < tm["t2"]:
                cd = "3"
                frac = (t - tm["t3"]) / (tm["t2"] - tm["t3"])
            elif t < tm["t1"]:
                cd = "2"
                frac = (t - tm["t2"]) / (tm["t1"] - tm["t2"])
            else:
                cd = "1"
                frac = min(1.0, (t - tm["t1"]) / max(reveal - tm["t1"], 0.01))
            pr = int(r + 16 * (1.0 - frac))
            dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(255, 224, 0, int(190 * (1.0 - frac))), width=5)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 29, 72, 238), outline=(255, 255, 255, 255), width=6)
            if cd != "?":
                dr.arc([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], start=-90,
                       end=-90 + int(360 * (1.0 - frac)), fill=(255, 224, 0, 255), width=7)
            bb = dr.textbbox((0, 0), cd, font=f_count)
            dr.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]), cd, font=f_count,
                    fill=(255, 255, 255))
            frame = Image.alpha_composite(frame, ov)
        else:
            in_s2 = t >= step2_t
            cur = base_im_s2 if (in_s2 and src_t_s2 is not None) else base_im
            frame = cur.copy()
            e1 = 1.0 - (1.0 - min(1.0, (t - reveal) / 0.45)) ** 3
            e2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.45))) ** 3
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(0, 0, 0, int(82 * e1)))
            frame = Image.alpha_composite(frame, ov)
            for (bx1, by1, bx2, by2) in boxes:
                frame.paste(cur.crop((bx1, by1, bx2, by2)), (bx1, by1))
            ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr2 = ImageDraw.Draw(ov2)
            pulse = 9 + int(4 * abs(((t * 3.0) % 2.0) - 1.0))
            for (bx1, by1, bx2, by2) in boxes:
                dr2.rounded_rectangle([bx1 - 5, by1 - 5, bx2 + 5, by2 + 5], radius=16, outline=(255, 255, 255, int(225 * e1)), width=4)
                dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=(255, 36, 76, int(255 * e1)), width=pulse)
            cur_pip = pip2 if in_s2 else pip1
            note = note_s2 if in_s2 else f"2.2x 放大｜{note_s1}"
            pw, ph = cur_pip.size
            cur_x = int(pip_pos[0] + (1.0 - e1) * (260 if pip_pos[0] > 960 else -260))
            cur_y = max(250, pip_pos[1])
            b = boxes[0]
            b_cx, b_cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
            p_cx = cur_x if cur_x > b_cx else cur_x + pw
            dr2.line([(b_cx, b_cy), (p_cx, cur_y + ph // 2)],
                     fill=(56, 189, 248, int(245 * e1)) if in_s2 else (255, 224, 0, int(245 * e1)), width=6)
            cb = dr2.textbbox((0, 0), note, font=f_sub)
            cap_w = cb[2] - cb[0]
            box_w = max(pw, cap_w + 36)
            extra_h = 56 + (52 if (in_s2 and insight_s2) else 0)
            dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + extra_h], radius=18,
                                  fill=(15, 23, 42, int(242 * e1)),
                                  outline=(56, 189, 248, int(255 * e1)) if in_s2 else (255, 224, 0, int(255 * e1)), width=6)
            frame = Image.alpha_composite(frame, ov2)
            frame.paste(cur_pip, (cur_x + (box_w - pw) // 2, cur_y))
            ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr3 = ImageDraw.Draw(ov3)
            dr3.text((cur_x + (box_w - cap_w) // 2, cur_y + ph + 12), note, font=f_sub,
                     fill=(125, 211, 252, int(255 * e1)) if in_s2 else (255, 224, 0, int(255 * e1)))
            if in_s2 and insight_s2:
                ib = dr3.textbbox((0, 0), insight_s2, font=f_sub)
                iw = ib[2] - ib[0]
                dr3.rounded_rectangle([cur_x + 12, cur_y + ph + 54, cur_x + box_w - 12, cur_y + ph + 98], radius=10,
                                      fill=(225, 29, 72, int(230 * e2)))
                dr3.text((cur_x + (box_w - iw) // 2, cur_y + ph + 60), insight_s2, font=f_sub, fill=(255, 255, 255, int(255 * e2)))
            draw_centered_pill(dr3, 34, reveal_title, f_pill, (225, 29, 72, int(242 * e1)), (255, 255, 255))
            frame = Image.alpha_composite(frame, ov3)
        proc.stdin.write(frame.convert("RGB").tobytes())
    close(proc, name)
    print(f"BUILT V5.1 CHALLENGE {name}: {dur:.2f}s（揭曉 {reveal:.2f}s，霧化 {len(tag_boxes or [])} 塊）", flush=True)
    return rel(out)


def build_an04_v51(dur=10.5):
    """同 build_v5.build_an04；只把選項 B 的「暗架」改「架上」。"""
    bg = blurred_bg(937.0, dim=0.72)
    out = V51_ANIM / "an04_conclusion_vote.mp4"
    proc = writer(out)
    opts = [
        ("選項 A", "金教練 Roach｜藍白機器人並排坐沙發", (22, 163, 74), (100, 380)),
        ("選項 B", "Faker｜「肉」字招牌＆架上生牛肉", (225, 29, 72), (985, 380)),
        ("選項 C", "金教練乳牛立牌＆Oner 天花板窗簾", (234, 179, 8), (100, 560)),
        ("選項 D", "Untara｜當鬼自白＆後段反超第 1", (37, 99, 235), (985, 560)),
    ]
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (100, 56), "熊博士觀點｜總結投票", f_tag, (225, 29, 72, 245), (255, 255, 255))
        dr.text((510, 50), "T1 繪畫教室 5 大偽裝排行：你投誰第一？", font=f_h1, fill=(255, 224, 0))
        p1 = fade(t, 0.15)
        dr.rounded_rectangle([100, 165, 1820, 345], radius=22, fill=(30, 58, 138, int(238 * p1)), outline=(255, 224, 0, int(255 * p1)), width=5)
        dr.text((150, 192), "熊博士觀點評選（依「偽裝難度 × 隊友反應」）：", font=f_body, fill=(191, 219, 254, int(255 * p1)))
        dr.text((150, 254), "綜藝效果第一：金教練 Roach（藍白機器人） ｜ 偽裝技術第一：Faker（「肉」字招牌）",
                font=f_h2, fill=(255, 224, 0, int(255 * p1)))
        if t >= 3.8:
            for idx, (tag, desc, c, (ox, oy)) in enumerate(opts):
                po = fade(t, 3.8 + idx * 0.25, 0.4)
                if po <= 0:
                    continue
                dr.rounded_rectangle([ox, oy, ox + 835, oy + 148], radius=18, fill=(15, 23, 42, int(238 * po)), outline=(*c, int(255 * po)), width=4)
                draw_badge(dr, (ox + 22, oy + 22), tag, f_tag, (*c, int(245 * po)), (15, 23, 42) if c == (234, 179, 8) else (255, 255, 255))
                dr.text((ox + 22, oy + 86), desc, font=f_body, fill=(248, 250, 252, int(255 * po)))
        dr.text((100, 960), "留言投下你的冠軍！點旁邊看下一支，訂閱熊博士追更多 T1／LCK 拆解", font=f_small, fill=(203, 213, 225))
        proc.stdin.write(Image.alpha_composite(frame, ov).convert("RGB").tobytes())
    close(proc, "an04_v51")
    print(f"BUILT V5.1 an04 {dur}s", flush=True)
    return rel(out)


ONLY = set(sys.argv[1:])   # assets plan


def want(k):
    return not ONLY or k in ONLY


NEW = {}
if want("assets"):
    NEW["fz03"] = build_challenge_v51(
        "fz03", "fz03_farm_cow", 906.3,
        boxes=[(470, 455, 1075, 1000)], pip_box=(440, 430, 1100, 1010), pip_pos=(1320, 250),
        question="3 秒內找出：這裡藏了誰？", reveal_title="真相揭曉：乳牛立牌就是金教練！",
        note_s1="黑白乳牛立牌", note_s2="3.0x 細節特寫｜黑白乳牛立牌",
        insight_s2="擊殺訊息：Peanut 找到金教練", tag_boxes=TAG_BOXES["fz03"])
    NEW["fz02"] = build_challenge_v51(
        "fz02", "fz02_curtain", 602.5,
        boxes=[(870, 215, 1120, 415)], pip_box=(760, 160, 1220, 470), pip_pos=(1320, 260),
        question="3 秒內找得到 Oner 藏在哪嗎？", reveal_title="真相揭曉：Oner 掛在天花板窗簾！",
        note_s1="黃藍窗簾正中央", note_s2="3.0x 細節特寫｜高處視角盲區", insight_s2="利用高處盲區騙過地面搜查",
        tag_boxes=TAG_BOXES["fz02"])
    NEW["fz01"] = build_challenge_v51(
        "fz01", "fz01_steak", 626.5,
        boxes=[(845, 555, 1175, 795)], pip_box=(780, 500, 1240, 830), pip_pos=(1320, 260),
        question="3 秒內找得到 Faker 藏在哪嗎？", reveal_title="真相揭曉：Faker 變身生牛肉！",
        note_s1="架上正中央的肉塊", note_s2="紅框現形｜油花紋路幾可亂真", insight_s2="Oner 就在腳前走過去",
        src_t_s2=627.2, pip_box_s2=(780, 500, 1240, 830))
    NEW["fz05"] = build_challenge_v51(
        "fz05", "fz05_cat", 1119.5,
        boxes=[(820, 270, 1140, 620)], pip_box=(760, 220, 1200, 650), pip_pos=(1320, 260),
        question="3 秒內找出 Faker 藏在哪？", reveal_title="真相揭曉：Faker 就在「肉」字招牌頂端！",
        note_s1="「肉」字招牌頂端", note_s2="3.0x 細節特寫｜「肉」字招牌頂端", insight_s2="連隊友都說：絕對找不到",
        tag_boxes=TAG_BOXES["fz05"])
    NEW["an04"] = build_an04_v51(10.5)

DESC = (
    "T1 官方 2026 年 12 月 6 日實況《페이커의 그림 교실》（Faker 的繪畫教室）熊博士拆解排行版！\n\n"
    "Zeus、Oner、Faker、Keria、教練 Roach，加上老朋友 Peanut 與 Untara 一起玩塗色躲貓貓《Meccha Chameleon》！"
    "本片依「偽裝難度 × 隊友反應」精選 5 大名場面，加上「3 秒找人挑戰」紅框放大、兩段熊博士觀點圖解，以及精選韓文原聲：\n"
    "・第 5 名 糖果屋：當鬼的 Untara 擺出標準姿勢，為什麼被全場吐槽？\n"
    "・第 4 名 農場：鬼貼臉都抓不到人？說自己在玩心理戰的選手，撐得到最後嗎？\n"
    "・第 3 名 廚房：有人開局就破千分，之後 Oner 和 Faker 又藏在哪？\n"
    "・第 2 名 玩具屋：誰的偽裝笑翻全隊？排行又是誰後來居上？\n"
    "・第 1 名 居酒屋壓軸：連隊友都說絕對找不到的偽裝，撐得住嗎？\n\n"
    "延伸看：同系列短片精華（金教練藍白機器人／Faker 神級偽裝／Keria 破千分）\n"
    "訂閱熊博士，每週持續更新 T1／LCK 電競拆解與實況精華！"
)

if want("plan"):
    plan = json.loads(V5_PLAN_BACKUP.read_text(encoding="utf-8"))
    segs = plan[0]["segments"]
    repl = {
        "data/work/2026-12-06_chameleon/v5_freeze/fz03_farm_cow.mp4": "data/work/2026-12-06_chameleon/v51_freeze/fz03_farm_cow.mp4",
        "data/work/2026-12-06_chameleon/v5_freeze/fz02_curtain.mp4": "data/work/2026-12-06_chameleon/v51_freeze/fz02_curtain.mp4",
        "data/work/2026-12-06_chameleon/v5_freeze/fz01_steak.mp4": "data/work/2026-12-06_chameleon/v51_freeze/fz01_steak.mp4",
        "data/work/2026-12-06_chameleon/v5_freeze/fz05_cat.mp4": "data/work/2026-12-06_chameleon/v51_freeze/fz05_cat.mp4",
        "data/work/2026-12-06_chameleon/v5_anim/an04_conclusion_vote.mp4": "data/work/2026-12-06_chameleon/v51_anim/an04_conclusion_vote.mp4",
    }
    hit = 0
    for s in segs:
        if s.get("url") in repl:
            s["url"] = repl[s["url"]]
            hit += 1
    assert hit == 5, f"只換到 {hit} 段"
    plan[0]["description"] = DESC
    plan[0]["design"] = ("v5.1（v5 複審 15/16 PASS 後的上架前小修）：第 1、2、5 題揭曉前霧化遊戲名牌（浮水印、角標、字幕不動），"
                         "揭曉後恢復；「暗架」改「架上」（Q3 放大框、投票選項 B）；說明欄排行改問句。揭曉時間與片長沿用 v5。"
                         "｜" + plan[0].get("design", ""))
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE V5.1 PLAN ->", PLAN, flush=True)
