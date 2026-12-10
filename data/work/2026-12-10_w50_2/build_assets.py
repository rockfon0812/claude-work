"""W50-2《2027 T1 新五人化學反應排行》全套原創視覺資產產生器：
1. 7 張 16:9 bg_frame 卡片（tools/card.py，fx: none，全數零劇透懸念設計）
2. 5 段 30fps 兩階段定格紅框＋2.2x 放大鏡拆解動畫（FZ01–FZ05，嚴格避開 T1 四角標與字幕帶）
3. 6 段 30fps 動態「熊博士觀點｜主觀評分」資訊圖表與總榜條圖（OP01–OP06，明標非官方數據）
4. 3 張 1280x720 高對比縮圖變體（thumbnail_V1/V2/V3.png，大字 ≤4 中文字，V1 同步為 thumbnail.png）
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
WORK = ROOT / "data" / "work" / "2026-12-10_w50_2"
SRC_DIR = WORK / "src"
CARD_DIR = ROOT / "data" / "cards" / "2026-12-10_w50_2"
FZ_DIR = WORK / "fz"
OP_DIR = WORK / "op"
THUMB_DIR = WORK / "thumbs"
for d in (CARD_DIR, FZ_DIR, OP_DIR, THUMB_DIR):
    d.mkdir(parents=True, exist_ok=True)

V_YHHZ = "data/work/2026-12-10_w50_2/src/YHHzLYWUFTA.mp4"
V_ZEUS = "data/work/2026-12-10_w50_2/src/8aZLkgHa61M.mp4"
V_NSNR = "data/work/2026-12-10_w50_2/src/NsNrkN_SqMY.mp4"
V_JSBE = "data/work/2026-12-10_w50_2/src/JsBe9FLio40.mp4"
V_ADBG = "data/work/2026-12-10_w50_2/src/AdBgUm18rNs.mp4"

W, H, FPS = 1920, 1080, 30
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
f_pill  = ImageFont.truetype(FONT_BOLD, 34)
f_sub   = ImageFont.truetype(FONT_BOLD, 28)
f_h1    = ImageFont.truetype(FONT_BOLD, 56)
f_h2    = ImageFont.truetype(FONT_BOLD, 38)
f_body  = ImageFont.truetype(FONT_BOLD, 32)
f_small = ImageFont.truetype(FONT_BOLD, 26)
f_score = ImageFont.truetype(FONT_BOLD, 112)
f_score_sm = ImageFont.truetype(FONT_BOLD, 44)


def grab_frame(vid_rel: str, t: float, out_png: Path) -> Image.Image:
    subprocess.run(
        [FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(ROOT / vid_rel),
         "-frames:v", "1", str(out_png)],
        check=True,
    )
    return Image.open(out_png).convert("RGBA")


def open_writer(out_mp4: Path):
    return subprocess.Popen([
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], stdin=subprocess.PIPE)


def draw_centered_pill(dr, y_top, text, font, bg_rgba, fg_rgb=(255, 255, 255),
                       pad_x=28, pad_y=12, radius=14, min_x=470, max_x=1510):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + pad_x * 2, th + pad_y * 2
    x = max(min_x, min((W - pw) // 2, max_x - pw))
    dr.rounded_rectangle([x, y_top, x + pw, y_top + ph], radius=radius, fill=bg_rgba)
    dr.text((x + pad_x - bb[0], y_top + pad_y - bb[1]), text, font=font, fill=fg_rgb)
    return (x, y_top, x + pw, y_top + ph)


def draw_badge(dr, xy, text, font, bg_rgba, fg_rgb=(255, 255, 255), pad_x=22, pad_y=10, radius=12):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = xy
    dr.rounded_rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], radius=radius, fill=bg_rgba)
    dr.text((x + pad_x - bb[0], y + pad_y - bb[1]), text, font=font, fill=fg_rgb)
    return tw + pad_x * 2, th + pad_y * 2


def make_pip(im: Image.Image, box: tuple[int, int, int, int], max_w=520, max_h=350) -> Image.Image:
    crop = im.crop(box)
    cw, ch = box[2] - box[0], box[3] - box[1]
    pw = max_w
    ph = int(round(pw * ch / cw))
    if ph > max_h:
        ph = max_h
        pw = int(round(ph * cw / ch))
    return crop.resize((pw, ph), Image.Resampling.LANCZOS)


def make_blur_bg(vid_rel: str, t: float, tag: str, dim=0.58) -> Image.Image:
    raw = grab_frame(vid_rel, t, OP_DIR / f"{tag}_bgsrc.png").convert("RGB")
    raw = raw.resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(radius=18))
    im = raw.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (10, 14, 24, int(255 * dim)))
    return Image.alpha_composite(im, ov)


# ==============================================================================
# 1. Generate 7 bg_frame cards via tools/card.py (ZERO spoilers, fx: none)
# ==============================================================================
cards_spec = [
    {
        "out": "data/cards/2026-12-10_w50_2/c01_intro_rule.png",
        "title": "2027 T1 新五人化學反應排行",
        "rows": [
            ["陣容", "Zeus、Oner、Faker、Peyz、Keria 休賽期首週", "official"],
            ["標準", "依「互動自然度 × 綜藝反差」由第 5 倒數到第 1", "report"],
            ["聲明", "化學反應指數為熊博士主觀評分，非官方數據", "3B82F6"],
        ],
        "note": "資料來源：T1／T1 Faker 官方 YouTube（2026-11-22～12-04）",
        "bg_frame": {"video": V_ZEUS, "t": 469.5},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c02_rank5_setup.png",
        "title": "第 5 名｜Faker × Keria：老搭檔不演了？",
        "rows": [
            ["組合", "Faker × Keria（長期並肩作戰，默契底盤最穩）", "official"],
            ["看點", "一開實況，Keria 為何當場困惑吐槽相赫哥？", "report"],
            ["懸念", "連官方短劇，Keria 都要順手補上哪一刀？", "3B82F6"],
        ],
        "note": "熊博士主觀評分（非官方數據）｜T1／T1 Faker 官方畫面",
        "bg_frame": {"video": V_ADBG, "t": 46.0},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c03_rank4_setup.png",
        "title": "第 4 名｜Oner × Zeus：重逢竟然零客套？",
        "rows": [
            ["組合", "Oner × 回歸上路 Zeus（分開兩年再次同隊）", "official"],
            ["看點", "睽違兩年回到 T1，大家第一反應為何超淡定？", "report"],
            ["懸念", "首播聊到一半，門縫突然冒出誰的身影？", "3B82F6"],
        ],
        "note": "熊博士主觀評分（非官方數據）｜T1 官方畫面",
        "bg_frame": {"video": V_ZEUS, "t": 124.0},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c04_rank3_setup.png",
        "title": "第 3 名｜Faker × Peyz：跨代反差有多鬧？",
        "rows": [
            ["組合", "老大哥 Faker × 新下路 Peyz（全新隊友組合）", "official"],
            ["看點", "官方 Spotify 短劇一開拍，蛋糕為何讓全場愣住？", "report"],
            ["懸念", "大哥拋出冷笑話，學弟竟然一臉認真怎麼接？", "3B82F6"],
        ],
        "note": "熊博士主觀評分（非官方數據）｜T1 × Spotify 官方短劇",
        "bg_frame": {"video": V_JSBE, "t": 38.0},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c05_rank2_setup.png",
        "title": "第 2 名｜Zeus × Peyz：20 分鐘光速破冰？",
        "rows": [
            ["組合", "回歸上路 Zeus × 新下路 Peyz（首次當隊友）", "official"],
            ["看點", "開播前才剛見面，兩人怎麼馬上就變熟？", "report"],
            ["懸念", "首播彩蛋幕後，竟藏著一個被駁回的神秘計畫？", "3B82F6"],
        ],
        "note": "熊博士主觀評分（非官方數據）｜T1 官方畫面",
        "bg_frame": {"video": V_ZEUS, "t": 24.0},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c06_rank1_setup.png",
        "title": "第 1 名壓軸｜Oner × Peyz：為何奪冠？",
        "rows": [
            ["組合", "Oner × Peyz（從開場對話到單排一路互虧）", "official"],
            ["回收", "開場那段兩台車對話，前因後果到底是怎麼爆的？", "report"],
            ["懸念", "單排撞成敵隊，Oner 為什麼氣到睜大雙眼？", "3B82F6"],
        ],
        "note": "熊博士主觀評分（非官方數據）｜T1 官方畫面",
        "bg_frame": {"video": V_YHHZ, "t": 45.0},
        "bg_dim": 0.35, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-10_w50_2/c07_vote_cta.png",
        "title": "你心中第一名是哪組？留言投一票！",
        "rows": [
            ["選項 A", "兩台車兄弟：Oner × Peyz（9.8 分）", "official"],
            ["選項 B", "20 分鐘破冰組：Zeus × Peyz（9.4 分）", "report"],
            ["選項 C", "跨代冷幽默組：Faker × Peyz（9.0 分）", "3B82F6"],
            ["下週見", "預告：2026 Faker 與 T1 年度回顧長片", "rumor"],
        ],
        "note": "點旁邊看下一支，訂閱熊博士追 2027 LCK！",
        "bg_frame": {"video": V_JSBE, "t": 64.0},
        "bg_dim": 0.36, "bg_blur": 18, "scale": 0.86,
    },
]
cards_json = CARD_DIR / "cards.json"
cards_json.write_text(json.dumps(cards_spec, ensure_ascii=False, indent=2), encoding="utf-8")
subprocess.run([sys.executable, str(ROOT / "tools" / "card.py"), str(cards_json)], check=True)
print("BUILT 7 W50-2 CARDS")


# ==============================================================================
# 2. Build 5 Two-Stage Freeze-Frame + Red Box + 2.2x PiP Zoom Clips (FZ01-FZ05)
# ==============================================================================
def build_fz_2stage(
    name: str, dur: float, split_t: float,
    s1: dict, s2: dict
):
    im1 = grab_frame(s1["vid"], s1["t"], FZ_DIR / f"{name}_raw1.png")
    im2 = grab_frame(s2["vid"], s2["t"], FZ_DIR / f"{name}_raw2.png")
    pip1 = make_pip(im1, s1["pip_box"], max_w=500, max_h=340)
    pip2 = make_pip(im2, s2["pip_box"], max_w=500, max_h=340)

    out_mp4 = FZ_DIR / f"{name}.mp4"
    proc = open_writer(out_mp4)
    total = int(round(dur * FPS))

    for fi in range(total):
        t = fi / FPS
        in_s2 = t >= split_t
        cfg = s2 if in_s2 else s1
        base = im2 if in_s2 else im1
        pip = pip2 if in_s2 else pip1
        local_t = (t - split_t) if in_s2 else t
        p = min(1.0, local_t / 0.45)
        ease = 1.0 - (1.0 - p) ** 3

        frame = base.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        dr.rectangle([0, 0, W, H], fill=(0, 0, 0, int(92 * ease)))
        frame = Image.alpha_composite(frame, ov)

        bx1, by1, bx2, by2 = cfg["box"]
        frame.paste(base.crop((bx1, by1, bx2, by2)), (bx1, by1))

        ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr2 = ImageDraw.Draw(ov2)
        pulse = 8 + int(4 * abs(((t * 3.0) % 2.0) - 1.0))
        box_col = (56, 189, 248, int(255 * ease)) if in_s2 else (255, 36, 76, int(255 * ease))
        dr2.rounded_rectangle([bx1 - 5, by1 - 5, bx2 + 5, by2 + 5], radius=16,
                              outline=(255, 255, 255, int(225 * ease)), width=4)
        dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=box_col, width=pulse)

        pw, ph = pip.size
        tx, ty = cfg["pip_pos"]
        ty = max(255, min(ty, 410))  # Strictly below top logos & above bottom subtitle zone!
        cx = int(tx + (1.0 - ease) * (240 if tx > 960 else -240))

        # Connector line
        bcx, bcy = (bx1 + bx2) // 2, (by1 + by2) // 2
        pcx = cx if cx > bcx else cx + pw
        pcy = ty + ph // 2
        line_col = (56, 189, 248, int(245 * ease)) if in_s2 else (255, 224, 0, int(245 * ease))
        dr2.line([(bcx, bcy), (pcx, pcy)], fill=line_col, width=6)

        note = cfg["note"]
        cap_bb = dr2.textbbox((0, 0), note, font=f_sub)
        cap_w = cap_bb[2] - cap_bb[0]
        box_w = max(pw, cap_w + 36)
        img_off = (box_w - pw) // 2
        dr2.rounded_rectangle([cx - 10, ty - 10, cx + box_w + 10, ty + ph + 56],
                              radius=18, fill=(15, 23, 42, int(242 * ease)), outline=line_col, width=6)
        frame = Image.alpha_composite(frame, ov2)
        frame.paste(pip, (cx + img_off, ty))

        ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr3 = ImageDraw.Draw(ov3)
        dr3.text((cx + (box_w - cap_w) // 2, ty + ph + 12), note, font=f_sub,
                 fill=(125, 211, 252, int(255 * ease)) if in_s2 else (255, 224, 0, int(255 * ease)))
        pill_bg = (37, 99, 235, int(240 * ease)) if in_s2 else (225, 29, 72, int(240 * ease))
        draw_centered_pill(dr3, 36, cfg["pill"], f_pill, pill_bg, (255, 255, 255))
        frame = Image.alpha_composite(frame, ov3)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"FZ failed: {name}")
    print(f"BUILT FZ: {name} ({dur}s)")


build_fz_2stage(
    "FZ01", dur=12.5, split_t=6.0,
    s1={
        "vid": V_ADBG, "t": 37.0,
        "box": (1260, 80, 1760, 560), "pip_box": (1240, 60, 1780, 580), "pip_pos": (90, 260),
        "pill": "定格紅框拆解 #5｜聽到奇怪火車遊戲的困惑臉",
        "note": "2.2x 放大｜Keria 一聽立刻追問",
    },
    s2={
        "vid": V_ADBG, "t": 52.0,
        "box": (1285, 725, 1665, 1045), "pip_box": (1270, 710, 1680, 1055), "pip_pos": (90, 260),
        "pill": "定格紅框拆解 #5｜Faker 一臉正經護航",
        "note": "2.2x 放大｜急澄清：這只是小遊戲",
    },
)

build_fz_2stage(
    "FZ02", dur=13.5, split_t=6.5,
    s1={
        "vid": V_ZEUS, "t": 460.5,
        "box": (1625, 110, 1890, 445), "pip_box": (1600, 90, 1900, 470), "pip_pos": (90, 260),
        "pill": "定格紅框拆解 #4｜門縫監視器上線",
        "note": "2.2x 放大｜Oner 探頭偷看催下播",
    },
    s2={
        "vid": V_ZEUS, "t": 472.5,
        "box": (1110, 535, 1845, 845), "pip_box": (1100, 520, 1860, 855), "pip_pos": (90, 260),
        "pill": "定格紅框拆解 #4｜Oner 直接進房催吃飯",
        "note": "2.2x 放大｜綠圈 Oner：我們要去吃飯了",
    },
)

build_fz_2stage(
    "FZ03", dur=13.0, split_t=6.2,
    s1={
        "vid": V_JSBE, "t": 9.0,
        "box": (800, 80, 1790, 625), "pip_box": (1260, 280, 1810, 620), "pip_pos": (80, 260),
        "pill": "定格紅框拆解 #3｜52 根蠟燭的跨代反差",
        "note": "2.2x 放大｜官方塗鴉：今年 52 歲？？",
    },
    s2={
        "vid": V_JSBE, "t": 42.0,
        "box": (920, 140, 1520, 675), "pip_box": (910, 130, 1530, 680), "pip_pos": (90, 260),
        "pill": "定格紅框拆解 #3｜一臉認真接住大哥冷笑話",
        "note": "2.2x 放大｜Peyz 追問：長得跟哥一樣嗎？",
    },
)

build_fz_2stage(
    "FZ04", dur=13.0, split_t=6.2,
    s1={
        "vid": V_NSNR, "t": 721.5,
        "box": (440, 735, 1480, 910), "pip_box": (430, 725, 1490, 920), "pip_pos": (1280, 260),
        "pill": "定格紅框拆解 #2｜差點實施的冒充計畫",
        "note": "2.2x 放大｜官方小字：交換眼鏡（已駁回）",
    },
    s2={
        "vid": V_ZEUS, "t": 16.0,
        "box": (510, 55, 1185, 675), "pip_box": (500, 45, 1200, 690), "pip_pos": (1290, 260),
        "pill": "定格紅框拆解 #2｜坐椅子代班竟是學弟提議",
        "note": "2.2x 放大｜Peyz 主動破冰製造首播驚喜",
    },
)

build_fz_2stage(
    "FZ05", dur=13.5, split_t=6.5,
    s1={
        "vid": V_YHHZ, "t": 63.5,
        "box": (580, 130, 1310, 770), "pip_box": (560, 110, 1330, 780), "pip_pos": (1320, 260),
        "pill": "定格紅框拆解 #1｜聽完兩台車當場當機",
        "note": "2.2x 放大｜Oner 噘嘴：喔…原來是這樣？",
    },
    s2={
        "vid": V_YHHZ, "t": 429.5,
        "box": (420, 85, 1190, 765), "pip_box": (400, 70, 1210, 780), "pip_pos": (1310, 260),
        "pill": "定格紅框拆解 #1｜蹲草反被學弟看穿",
        "note": "2.2x 放大｜滿版睜眼問號：你怎麼知道的？",
    },
)


# ==============================================================================
# 3. Build 6 Multi-Stage Animated "熊博士觀點｜主觀評分" Infographics (OP01-OP06)
# ==============================================================================
def build_opinion_anim(
    name: str, dur: float, bg_vid: str, bg_t: float,
    rank_label: str, pair_name: str, score: float,
    accent_rgb: tuple[int, int, int],
    points: list[tuple[float, str, str]],
    hook_t: float, hook_text: str,
):
    bg = make_blur_bg(bg_vid, bg_t, name, dim=0.60)
    out_mp4 = OP_DIR / f"{name}.mp4"
    proc = open_writer(out_mp4)
    total = int(round(dur * FPS))

    for fi in range(total):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # Header badge + pair title (top safe area, never clashes with bottom subtitles y>=830)
        draw_badge(dr, (88, 52), "熊博士觀點｜主觀評分（非官方數據）", f_sub, (37, 99, 235, 240), (255, 255, 255))
        draw_badge(dr, (1520, 52), rank_label, f_sub, (*accent_rgb, 240), (15, 23, 42))
        dr.text((88, 126), pair_name, font=f_h1, fill=(255, 255, 255))

        # Left score gauge panel (x=88..590, y=220..730)
        dr.rounded_rectangle([88, 220, 590, 730], radius=24, fill=(15, 23, 42, 225),
                             outline=(*accent_rgb, 240), width=4)
        dr.text((130, 252), "化學反應指數", font=f_h2, fill=(203, 213, 225))
        prog = min(1.0, t / 1.8)
        ease_p = 1.0 - (1.0 - prog) ** 3
        cur_score = score * ease_p
        score_str = f"{cur_score:.1f}"
        bb = dr.textbbox((0, 0), score_str, font=f_score)
        sw = bb[2] - bb[0]
        dr.text((290 - sw // 2, 325), score_str, font=f_score, fill=(255, 224, 0))
        dr.text((442, 392), "/ 10", font=f_score_sm, fill=(148, 163, 184))

        # Horizontal meter bar inside score card
        bar_x1, bar_x2, bar_y1, bar_y2 = 130, 548, 495, 535
        dr.rounded_rectangle([bar_x1, bar_y1, bar_x2, bar_y2], radius=16, fill=(51, 65, 85, 255))
        fill_w = max(24, int((bar_x2 - bar_x1) * (cur_score / 10.0)))
        dr.rounded_rectangle([bar_x1, bar_y1, bar_x1 + fill_w, bar_y2], radius=16, fill=(*accent_rgb, 255))
        dr.text((130, 568), "評分依據：實況與官方短劇原聲互動", font=f_small, fill=(148, 163, 184))
        dr.text((130, 614), "聲明：屬熊博士個人推論與主觀評分", font=f_small, fill=(148, 163, 184))
        dr.text((130, 660), "非 T1 或 LCK 官方統計指標", font=f_small, fill=(148, 163, 184))

        # Right side analytical cards (x=630..1832, y=220..625)
        card_h = 122
        for idx, (show_t, tag, body) in enumerate(points):
            if t < show_t:
                continue
            lp = min(1.0, (t - show_t) / 0.35)
            le = 1.0 - (1.0 - lp) ** 3
            cy = 220 + idx * 140
            cx = int(630 + (1.0 - le) * 90)
            dr.rounded_rectangle([cx, cy, cx + 1200, cy + card_h], radius=18,
                                 fill=(15, 23, 42, int(230 * le)),
                                 outline=(*accent_rgb, int(220 * le)), width=3)
            draw_badge(dr, (cx + 24, cy + 32), tag, f_sub, (*accent_rgb, int(245 * le)), (15, 23, 42))
            dr.text((cx + 215, cy + 38), body, font=f_body, fill=(255, 255, 255, int(255 * le)))

        # Transition / Secondary Hook Banner (y=650..742, still well above subtitle y>=840!)
        if t >= hook_t:
            hp = min(1.0, (t - hook_t) / 0.40)
            he = 1.0 - (1.0 - hp) ** 3
            dr.rounded_rectangle([630, 650, 1830, 738], radius=16,
                                 fill=(225, 29, 72, int(235 * he)),
                                 outline=(255, 224, 0, int(245 * he)), width=3)
            dr.text((662, 672), hook_text, font=f_body, fill=(255, 255, 255, int(255 * he)))

        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"OP failed: {name}")
    print(f"BUILT OP: {name} ({dur}s)")


build_opinion_anim(
    "OP01", dur=14.5, bg_vid=V_ADBG, bg_t=83.0,
    rank_label="NO.5 老搭檔底盤", pair_name="Faker × Keria｜互虧零距離的冠軍默契",
    score=8.4, accent_rgb=(56, 189, 248),
    points=[
        (0.5, "實況證據", "聽到奇怪火車遊戲就敢直接開虧，大哥也照單全收"),
        (3.8, "短劇補刀", "一句「相赫哥呢？」瞬間引爆 287 歲聽歌年齡名場面"),
        (7.2, "熊博士推論", "默契早已成熟，是穩定全隊氛圍的最強基本盤"),
    ],
    hook_t=10.2, hook_text="下一組懸念 ▶ 離開兩年的 Zeus 回來，大家第一反應有多淡定？",
)

build_opinion_anim(
    "OP02", dur=14.5, bg_vid=V_ZEUS, bg_t=469.5,
    rank_label="NO.4 零客套重逢", pair_name="Oner × Zeus｜兩年空白一秒歸零",
    score=8.7, accent_rgb=(34, 197, 94),
    points=[
        (0.5, "實況自爆", "Zeus 笑稱回來見到大家，反應淡定像「你怎麼在這？」"),
        (3.8, "門縫盯梢", "Oner 門縫探頭帶 Peyz 進房，直接催 Zeus 下播去吃飯"),
        (7.2, "熊博士推論", "不演客套戲碼反而最真實，上野老戰友感情完全沒生疏"),
    ],
    hook_t=10.2, hook_text="中段懸念 ▶ 老隊友熟很合理，但大哥遇上新下路竟然更反差！",
)

build_opinion_anim(
    "OP03", dur=15.0, bg_vid=V_JSBE, bg_t=59.0,
    rank_label="NO.3 跨代冷幽默", pair_name="Faker × Peyz｜一本正經的喜劇反差",
    score=9.0, accent_rgb=(250, 204, 21),
    points=[
        (0.5, "聽歌年齡", "287 歲大哥淡定報出 52 根蠟燭，Peyz 戴生日帽傻眼"),
        (4.0, "認真接梗", "Faker 提維也納分身，Peyz 一臉認真追問長相細節"),
        (7.5, "熊博士推論", "一冷一認真的節奏天生合拍，同框自帶喜劇反差感"),
    ],
    hook_t=10.8, hook_text="前兩名懸念 ▶ 第二名見面 20 分鐘就有神秘計畫，第一名靠兩台車讓 Oner 當機！",
)

build_opinion_anim(
    "OP04", dur=14.5, bg_vid=V_NSNR, bg_t=715.0,
    rank_label="NO.2 光速破冰王", pair_name="Zeus × Peyz｜20 分鐘講平語還出整活點子",
    score=9.4, accent_rgb=(249, 115, 22),
    points=[
        (0.5, "主動破冰", "開播前 20 分鐘說好講平語，Peyz 主動提議先坐椅子代班"),
        (3.8, "加碼整活", "Zeus 還想借他戴眼鏡假裝自己，雖遭駁回足見投緣"),
        (7.2, "熊博士推論", "第一次當隊友就敢互相丟點子，磨合速度遠超預期"),
    ],
    hook_t=10.2, hook_text="壓軸倒數 ▶ 連光速破冰都只排第二，第一名到底有多鬧？",
)

build_opinion_anim(
    "OP05", dur=13.5, bg_vid=V_YHHZ, bg_t=495.5,
    rank_label="NO.1 化學反應冠軍", pair_name="Oner × Peyz｜從買兩台車鬧到單排互嘴",
    score=9.8, accent_rgb=(244, 63, 94),
    points=[
        (0.5, "反差爆擊", "家裡一台宿舍一台讓 Oner 噘嘴當機，立刻宣戰只抓他"),
        (3.8, "鬆弛互虧", "單排蹲草被識破、衝高地蒸發都能大笑，完全零包袱"),
        (7.2, "熊博士推論", "才剛同隊就敢毫無顧忌互虧，毫無疑問拿下本週第一名！"),
    ],
    hook_t=10.0, hook_text="最終總榜 ▶ 一次回顧 2027 T1 新五人五組化學反應總排名！",
)


# OP06: Animated 5-pair full scoreboard bar chart (8.5s)
def build_op06_scoreboard(dur=8.5):
    bg = make_blur_bg(V_JSBE, 64.0, "OP06", dim=0.64)
    out_mp4 = OP_DIR / "OP06.mp4"
    proc = open_writer(out_mp4)
    total = int(round(dur * FPS))
    ranks = [
        ("NO.1", "Oner × Peyz（兩台車＋單排互虧）", 9.8, (244, 63, 94)),
        ("NO.2", "Zeus × Peyz（20 分鐘破冰＋坐椅子）", 9.4, (249, 115, 22)),
        ("NO.3", "Faker × Peyz（52 蠟燭＋維也納分身）", 9.0, (250, 204, 21)),
        ("NO.4", "Oner × Zeus（門縫探頭＋零客套催飯）", 8.7, (34, 197, 94)),
        ("NO.5", "Faker × Keria（火車小遊戲＋287 歲）", 8.4, (56, 189, 248)),
    ]
    for fi in range(total):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (88, 48), "熊博士主觀評分總榜｜非官方數據", f_sub, (37, 99, 235, 240))
        dr.text((88, 118), "2027 T1 新五人化學反應最終排行", font=f_h1, fill=(255, 255, 255))

        for idx, (rk, title, sc, col) in enumerate(ranks):
            # Reveal from NO.5 up to NO.1!
            rev_order = 4 - idx
            start_t = 0.25 + rev_order * 0.55
            if t < start_t:
                continue
            p = min(1.0, (t - start_t) / 0.70)
            ease = 1.0 - (1.0 - p) ** 3
            y = 215 + idx * 116
            dr.rounded_rectangle([88, y, 1832, y + 96], radius=16,
                                 fill=(15, 23, 42, 228), outline=(*col, 220), width=3)
            draw_badge(dr, (112, y + 20), rk, f_sub, (*col, 245), (15, 23, 42))
            dr.text((258, y + 26), title, font=f_body, fill=(255, 255, 255))
            # Animated bar
            bx1, bx2 = 1090, 1660
            dr.rounded_rectangle([bx1, y + 30, bx2, y + 66], radius=14, fill=(51, 65, 85, 255))
            fw = max(24, int((bx2 - bx1) * (sc / 10.0) * ease))
            dr.rounded_rectangle([bx1, y + 30, bx1 + fw, y + 66], radius=14, fill=(*col, 255))
            dr.text((1685, y + 22), f"{sc * ease:.1f}", font=f_score_sm, fill=(255, 224, 0))

        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("OP06 failed")
    print(f"BUILT OP06 ({dur}s)")


build_op06_scoreboard(dur=8.5)


# ==============================================================================
# 4. Build 3 High-CTR 1280x720 Thumbnails (<=4 Chinese chars, clear open faces)
# ==============================================================================
TW, TH = 1280, 720
ft_big = ImageFont.truetype(FONT_BOLD, 148)
ft_tag = ImageFont.truetype(FONT_BOLD, 38)


def crop_half(im: Image.Image, focus_x=0.5, crop_bottom=0.14) -> Image.Image:
    """Crop a 16:9 frame into 640x720 half-panel while removing bottom burned-in subtitles."""
    iw, ih = im.size
    use_h = int(ih * (1.0 - crop_bottom))
    im = im.crop((0, 0, iw, use_h))
    iw, ih = im.size
    target_ar = 640 / 720
    cur_ar = iw / ih
    if cur_ar > target_ar:
        nw = int(ih * target_ar)
        x0 = int(max(0, min(iw - nw, iw * focus_x - nw / 2)))
        im = im.crop((x0, 0, x0 + nw, ih))
    else:
        nh = int(iw / target_ar)
        im = im.crop((0, 0, iw, nh))
    return im.resize((640, 720), Image.Resampling.LANCZOS)


def make_split_thumb(
    out_name: str,
    left_vid: str, left_t: float, left_fx: float, left_cb: float,
    right_vid: str, right_t: float, right_fx: float, right_cb: float,
    big_text: str, big_fill: tuple, tag_text: str, tag_bg: tuple,
):
    assert len(big_text) <= 4, f"縮圖大字不可超過 4 字：{big_text}"
    il = crop_half(grab_frame(left_vid, left_t, THUMB_DIR / f"{out_name}_l.png").convert("RGB"), left_fx, left_cb)
    ir = crop_half(grab_frame(right_vid, right_t, THUMB_DIR / f"{out_name}_r.png").convert("RGB"), right_fx, right_cb)
    canvas = Image.new("RGBA", (TW, TH), (0, 0, 0, 255))
    canvas.paste(il, (0, 0))
    canvas.paste(ir, (640, 0))

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    # Center divider bolt line
    dr.rectangle([635, 0, 645, TH], fill=(255, 224, 0, 235))
    # Bottom dark gradient band for ultra-high readability (never covers faces)
    for y in range(470, TH):
        a = int(235 * ((y - 470) / (TH - 470)) ** 1.25)
        dr.line([(0, y), (TW, y)], fill=(8, 12, 22, a))

    # Top-left clean badge
    draw_badge(dr, (28, 24), tag_text, ft_tag, (*tag_bg, 245), (255, 255, 255), pad_x=22, pad_y=10, radius=12)

    # Big <=4-char punchline text centered at bottom with thick black stroke + shadow
    bb = dr.textbbox((0, 0), big_text, font=ft_big)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = (TW - tw) // 2 - bb[0]
    ty = TH - th - 32 - bb[1]
    dr.text((tx + 6, ty + 6), big_text, font=ft_big, fill=(0, 0, 0, 230), stroke_width=14, stroke_fill=(0, 0, 0, 255))
    dr.text((tx, ty), big_text, font=ft_big, fill=big_fill, stroke_width=10, stroke_fill=(0, 0, 0, 255))

    final = Image.alpha_composite(canvas, ov).convert("RGB")
    out_path = THUMB_DIR / out_name
    final.save(out_path, format="PNG")
    print(f"BUILT THUMB: {out_path} ({big_text})")


make_split_thumb(
    "thumbnail_V1.png",
    V_YHHZ, 55.5, 0.50, 0.16,   # Oner shocked frowning closeup
    V_YHHZ, 60.5, 0.50, 0.16,   # Peyz hands behind head calm
    big_text="買兩台車", big_fill=(255, 230, 0),
    tag_text="T1排行", tag_bg=(225, 29, 72),
)

make_split_thumb(
    "thumbnail_V2.png",
    V_ZEUS, 36.0, 0.48, 0.18,   # Zeus black suit + red flower smiling
    V_ZEUS, 16.0, 0.48, 0.18,   # Peyz sitting in Zeus's chair smiling
    big_text="誰最快熟", big_fill=(255, 255, 255),
    tag_text="T1新五人", tag_bg=(37, 99, 235),
)

make_split_thumb(
    "thumbnail_V3.png",
    V_JSBE, 33.0, 0.55, 0.02,   # Faker deadpan 287 yrs closeup
    V_JSBE, 9.0, 0.56, 0.02,    # Peyz birthday hat 52 yrs puzzled
    big_text="誰最反差", big_fill=(163, 255, 51),
    tag_text="287歲vs52歲", tag_bg=(16, 185, 129),
)

shutil.copy2(THUMB_DIR / "thumbnail_V1.png", THUMB_DIR / "thumbnail.png")
print("ALL ASSETS BUILT SUCCESSFULLY!")
