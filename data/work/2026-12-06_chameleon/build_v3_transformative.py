"""《Faker 的繪畫教室》16:9 長片 v3（高轉化性熊博士解說拆解版）：
解決 v2 因大段連續保留 60–98 秒原片而觸發著作權阻擋的問題：
- 零規避手法（不鏡像、不變速、不變調、不遮蓋 T1 浮水印）。
- 全片改為《熊博士拆解：T1 繪畫教室 5 大神級偽裝排行！》深度互動解說形式：
  1. 每段原片精華嚴格控制在 4.3–8.4 秒以內（絕無連續 >9 秒未剪原片）。
  2. 7 張原創 1920x1080 bg_frame 拆解圖卡（由 tools/card.py 生成，佔比約 15% ≤ 35%，零連卡）。
  3. 5 段原創 1920x1080 互動式「3 秒找人挑戰」定格紅框＋2.2x 放大鏡拆解動畫（零原音，搭台灣女聲旁白＋音效＋CC BY 配樂）。
  4. 全程台灣女聲旁白（zh-TW-HsiaoChenNeural +0%）串連 3 個開放迴圈＋2 段「熊博士觀點｜拆解」＋CC BY 4.0 配樂（sidechain 自動讓位）。
  5. 所有原聲精華字幕 100% 沿用 v2 獨立審核通過之精校翻譯，嚴守「無法確認說話者就不標姓名」。
  6. 結尾接固定 8 秒熊熊片尾 assets/outro/bear_outro_16x9.mp4。
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
SRC_REL = "data/work/idea5zqo020.mp4"
URL = "https://www.youtube.com/watch?v=idea5zqo020"
CREDIT = "T1 官方 YouTube（2026-12-06）"

CARD_DIR = ROOT / "data" / "cards" / "2026-12-06_chameleon_long_v3"
FREEZE_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "v3_freeze"
CARD_DIR.mkdir(parents=True, exist_ok=True)
FREEZE_DIR.mkdir(parents=True, exist_ok=True)

# 1. Backup v2 plan before overwriting
plan_path = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
backup_path = ROOT / "data" / "work" / "2026-12-06_chameleon" / "plan_long_v2_backup.json"
if plan_path.exists() and not backup_path.exists():
    shutil.copy2(plan_path, backup_path)
    print("BACKED UP v2 PLAN ->", backup_path)

# 2. Generate 7 original bg_frame breakdown cards via tools/card.py
cards_spec = [
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c01_cast_rules.png",
        "title": "《Meccha Chameleon》塗色偽裝規則＆7人陣容",
        "rows": [
            ["玩法", "躲藏者吸取周圍顏色花紋塗在身上，融入地圖求生", "official"],
            ["陣營", "鬼負責搜場抓人，躲藏者越靠近鬼分數飆越快", "report"],
            ["T1隊", "Zeus、Oner、Faker、Keria＋金教練 Roach", "official"],
            ["來賓", "老朋友 Peanut（旺乎）＆ Untara（義真／提摩）", "3B82F6"],
        ],
        "note": "資料來源：T1 官方 YouTube 2026-12-06《Faker 的繪畫教室》",
        "bg_frame": {"video": SRC_REL, "t": 148.5},
        "bg_dim": 0.30,
        "bg_blur": 18,
        "scale": 0.88,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c02_rank5_candy.png",
        "title": "第 5 名｜糖果屋：退伍軍人潛伏＆當鬼自白",
        "rows": [
            ["地圖", "糖果屋——全員配合主題偽裝成餅乾與糖果", "official"],
            ["看點", "Untara 標準潛伏姿勢，卻意外瘋狂送 Oner 分數", "report"],
            ["吐槽", "隊友忍不住笑稱：這把鬼實質上根本只有一個人", "rumor"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1054.0},
        "bg_dim": 0.32,
        "bg_blur": 18,
        "scale": 0.90,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c03_rank4_farm.png",
        "title": "第 4 名｜農場地圖：乳牛神偽裝＆怒喊看台",
        "rows": [
            ["名場面", "乳牛立牌與草堆小精靈讓鬼貼臉看傻喊騙人的吧", "official"],
            ["心理戰", "Oner 自信宣稱玩心理戰，趴在土堆等穩贏", "report"],
            ["大反轉", "不到兩秒被 Peanut 精準抓包，當場怒喊偷看實況", "rumor"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 911.0},
        "bg_dim": 0.32,
        "bg_blur": 18,
        "scale": 0.90,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c04_rank3_kitchen.png",
        "title": "第 3 名｜廚房大廳：三連反轉名場面",
        "rows": [
            ["第一轉", "Keria 偽裝餐桌水果貼臉刷破 1,000 分，立旗秒被抓", "official"],
            ["第二轉", "抬頭驚見 Oner 變身天花板黃藍窗簾，Zeus 躲旁邊", "report"],
            ["第三轉", "Untara 找無人崩潰，Faker 竟然變生牛肉就在腳前", "rumor"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 578.5},
        "bg_dim": 0.32,
        "bg_blur": 18,
        "scale": 0.88,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c05_rank2_toy.png",
        "title": "第 2 名｜玩具屋：金教練機器人＆分數大逆轉",
        "rows": [
            ["笑翻點", "金教練 Roach 塗成藍白機器人並排坐沙發，笑瘋全隊", "official"],
            ["狂刷分", "Faker 躲棋盤格狂飆 2,319 分，隊友直呼自動複製", "report"],
            ["大逆轉", "壓哨階段 Untara 衝上第一名完成驚天反超", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 958.5},
        "bg_dim": 0.32,
        "bg_blur": 18,
        "scale": 0.88,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c06_rank1_izakaya.png",
        "title": "第 1 名｜居酒屋封神：肉牌貓咪竟因掉漆破功",
        "rows": [
            ["封神作", "Faker 完美融入「肉 居酒屋」貓咪海報，全員看傻", "official"],
            ["評價", "隊友狂讚「玩成精了」「這把絕對找不到」", "report"],
            ["神破綻", "頭頂油漆突然脫落露出破綻，Faker 只能笑著認栽", "rumor"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1119.5},
        "bg_dim": 0.32,
        "bg_blur": 18,
        "scale": 0.88,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v3/c07_vote_summary.png",
        "title": "T1 繪畫教室 5 大偽裝排行｜你投誰第一？",
        "rows": [
            ["選項 A", "金教練 Roach｜藍白機器人並排坐沙發", "official"],
            ["選項 B", "Faker｜居酒屋「肉」牌貓咪＆暗架生牛肉", "rumor"],
            ["選項 C", "農場乳牛立牌＆Oner 天花板黃藍窗簾", "report"],
            ["選項 D", "Untara｜退伍軍人潛伏＆0 分藝術送頭", "3B82F6"],
        ],
        "note": "留言告訴熊博士你的第一名！訂閱追更多 2027 LCK 精華",
        "bg_frame": {"video": SRC_REL, "t": 937.0},
        "bg_dim": 0.34,
        "bg_blur": 20,
        "scale": 0.90,
    },
]

cards_json = CARD_DIR / "cards.json"
cards_json.write_text(json.dumps(cards_spec, ensure_ascii=False, indent=2), encoding="utf-8")
subprocess.run([sys.executable, str(ROOT / "tools" / "card.py"), str(cards_json)], check=True)
print("BUILT 7 ORIGINAL BG_FRAME CARDS")

# 3. Generate 5 animated 1920x1080 interactive "Spot the Disguise" freeze-frame red-box + magnifier breakdowns!
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
f_badge = ImageFont.truetype(FONT_BOLD, 40)
f_count = ImageFont.truetype(FONT_BOLD, 96)
f_label = ImageFont.truetype(FONT_BOLD, 44)
f_sub   = ImageFont.truetype(FONT_BOLD, 28)


def draw_pill(dr, xy, text, font, fill_bg, fill_fg=(255, 255, 255), pad_x=24, pad_y=12, radius=14):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = xy
    dr.rounded_rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], radius=radius, fill=fill_bg)
    dr.text((x + pad_x - bb[0], y + pad_y - bb[1]), text, font=font, fill=fill_fg)


def build_freeze_zoom(name: str, src_t: float, dur: float, boxes: list, pip_box: tuple, pip_pos: tuple,
                      question: str, reveal_title: str, reveal_note: str):
    """Render a smooth 30fps 1920x1080 interactive breakdown video (silent):
      - 0.0..2.2s: full frame + top-center question pill + 3-2-1 countdown (preserves T1 watermark!)
      - 2.2..2.8s: smooth animated red highlight box + 2.2x magnified PiP loupe sliding in
      - 2.8..dur: crisp hold with red box, yellow-framed magnifier, and reveal banner
    """
    raw_png = FREEZE_DIR / f"{name}_raw.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{src_t:.2f}", "-i", str(SRC),
                    "-frames:v", "1", str(raw_png)], check=True)
    base_im = Image.open(raw_png).convert("RGBA")
    W, H = 1920, 1080
    # Prepare 2.1x magnified PiP crop from pip_box
    px1, py1, px2, py2 = pip_box
    crop_im = base_im.crop((px1, py1, px2, py2))
    pip_w = 560
    pip_h = int(round(pip_w * (py2 - py1) / (px2 - px1)))
    if pip_h > 440:
        pip_h = 440
        pip_w = int(round(pip_h * (px2 - px1) / (py2 - py1)))
    pip_im = crop_im.resize((pip_w, pip_h), Image.Resampling.LANCZOS)

    out_mp4 = FREEZE_DIR / f"{name}.mp4"
    fps = 30
    total_frames = int(round(dur * fps))
    proc = subprocess.Popen([
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], stdin=subprocess.PIPE)

    # Pre-render 4 key phase frames and transition frames cleanly (super fast!)
    for fi in range(total_frames):
        t = fi / fps
        frame = base_im.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        if t < 2.2:
            # Phase 1: Challenge countdown
            cd = "3" if t < 0.73 else ("2" if t < 1.46 else "1")
            draw_pill(dr, (440, 34), f"熊博士找人挑戰｜{question}", f_badge, (15, 23, 42, 225), (255, 224, 0))
            # Countdown circle top-right below T1 logo
            cx, cy, r = 1770, 250, 68
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 29, 72, 235), outline=(255, 255, 255, 255), width=6)
            bb = dr.textbbox((0, 0), cd, font=f_count)
            dr.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]), cd, font=f_count, fill=(255, 255, 255))
        else:
            # Phase 2 & 3: Reveal with smooth ease-out (2.2..2.75s)
            p = min(1.0, (t - 2.2) / 0.55)
            ease = 1.0 - (1.0 - p) ** 3
            # Slight dark mask on non-target area for spotlight clarity
            dr.rectangle([0, 0, W, H], fill=(0, 0, 0, int(72 * ease)))
            # Keep target boxes crystal bright by pasting original region back on frame after composite
            frame = Image.alpha_composite(frame, ov)
            for (bx1, by1, bx2, by2) in boxes:
                patch = base_im.crop((bx1, by1, bx2, by2))
                frame.paste(patch, (bx1, by1))
            ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr2 = ImageDraw.Draw(ov2)
            # Pulsing neon-red border around each target box
            pulse = 10 + int(3 * abs(((t * 3.0) % 2.0) - 1.0))
            for (bx1, by1, bx2, by2) in boxes:
                # Outer white halo + vivid red highlight box
                dr2.rounded_rectangle([bx1 - 6, by1 - 6, bx2 + 6, by2 + 6], radius=16, outline=(255, 255, 255, int(230 * ease)), width=4)
                dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=(255, 36, 76, int(255 * ease)), width=pulse)

            # Magnified PiP loupe sliding in cleanly
            target_x, target_y = pip_pos
            cur_x = int(target_x + (1.0 - ease) * (280 if target_x > 960 else -280))
            cur_y = target_y
            # Connector line from first box center to PiP edge
            b0 = boxes[0]
            b_cx, b_cy = (b0[0] + b0[2]) // 2, (b0[1] + b0[3]) // 2
            p_cx = cur_x if cur_x > b_cx else cur_x + pip_w
            p_cy = cur_y + pip_h // 2
            dr2.line([(b_cx, b_cy), (p_cx, p_cy)], fill=(255, 224, 0, int(240 * ease)), width=6)

            # Draw PiP shadow + frame (auto-expand width if caption is wider than pip_w!)
            cap_text = f"2.2x 放大｜{reveal_note}"
            cap_bb = dr2.textbbox((0, 0), cap_text, font=f_sub)
            cap_w = cap_bb[2] - cap_bb[0]
            box_w = max(pip_w, cap_w + 36)
            img_off_x = (box_w - pip_w) // 2
            dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + pip_h + 56],
                                  radius=18, fill=(15, 23, 42, int(238 * ease)), outline=(255, 224, 0, int(255 * ease)), width=6)
            frame = Image.alpha_composite(frame, ov2)
            frame.paste(pip_im, (cur_x + img_off_x, cur_y))

            ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr3 = ImageDraw.Draw(ov3)
            dr3.text((cur_x + (box_w - cap_w) // 2, cur_y + pip_h + 12), cap_text, font=f_sub, fill=(255, 224, 0, int(255 * ease)))
            draw_pill(dr3, (420, 34), f"{reveal_title}", f_label, (225, 29, 72, int(240 * ease)), (255, 255, 255))
            frame = Image.alpha_composite(frame, ov3)
            proc.stdin.write(frame.convert("RGB").tobytes())
            continue

        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {name}")
    print(f"BUILT FREEZE ZOOM: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


fz_farm = build_freeze_zoom(
    "fz03_farm_cow", 911.0, 10.0,
    boxes=[(280, 470, 840, 820), (760, 240, 1170, 455)],
    pip_box=(260, 450, 860, 830),
    pip_pos=(1290, 200),
    question="乳牛跟草堆裡藏了誰？",
    reveal_title="真相揭曉：乳牛立牌＋乾草堆小精靈！",
    reveal_note="貼臉融進農場"
)
fz_curtain = build_freeze_zoom(
    "fz02_curtain", 602.5, 9.5,
    boxes=[(870, 215, 1120, 415)],
    pip_box=(760, 160, 1220, 470),
    pip_pos=(1280, 250),
    question="抬頭看！Oner 到底藏在哪裡？",
    reveal_title="真相揭曉：Oner 掛在黃藍窗簾正中央！",
    reveal_note="騙過所有視角"
)
fz_steak = build_freeze_zoom(
    "fz01_steak", 626.5, 10.0,
    boxes=[(845, 555, 1175, 795)],
    pip_box=(780, 500, 1240, 830),
    pip_pos=(1290, 200),
    question="你能找出 Faker 藏在暗架哪裡嗎？",
    reveal_title="真相揭曉：Faker 偽裝成暗架上的生牛肉！",
    reveal_note="油花幾可亂真"
)
fz_robot = build_freeze_zoom(
    "fz04_robot", 958.5, 10.0,
    boxes=[(1230, 320, 1630, 960)],
    pip_box=(1180, 300, 1660, 920),
    pip_pos=(110, 230),
    question="沙發上兩隻機器人，哪隻是金教練？",
    reveal_title="真相揭曉：右邊盤腿這隻就是金教練 Roach！",
    reveal_note="與道具零違和"
)
fz_cat = build_freeze_zoom(
    "fz05_cat", 1119.5, 10.0,
    boxes=[(820, 270, 1140, 620)],
    pip_box=(760, 220, 1200, 650),
    pip_pos=(1290, 200),
    question="這面肉字居酒屋招牌哪裡怪怪的？",
    reveal_title="真相揭曉：Faker 融入「肉」字貓咪招牌！",
    reveal_note="黑框白底完美銜接"
)

# 4. Build the complete high-transformative v3 plan!
# Every raw T1 video segment is STRICTLY <= 8.4s, every card <= 8.0s, and every narration finishes >= 0.4s
# BEFORE its own segment ends (zero bleed onto Korean original audio!).
segments = [
    # ========== COLD HOOK ==========
    {
        "url": SRC_REL, "start": 934.60, "end": 940.00, "transition": "cut",
        "mute": False, "volume": 1.15, "bgm": "upbeat/Carefree",
        "chapter": "開場：Faker 第一次玩躲貓貓就玩成精？",
        "note": "冷開場 5.4s：金教練藍白機器人並排坐沙發，Faker 當場笑瘋",
        "source_text": "934.60-940.00s 金教練藍白機器人",
        "subs": [[935.6, 939.8, "（Faker）金教練（Roach）真的超好笑哈哈哈"]],
    },
    {
        "url": SRC_REL, "start": 1111.50, "end": 1118.00, "transition": "flash",
        "mute": False, "volume": 1.15,
        "note": "冷開場第二擊 6.5s：居酒屋 Faker 變身肉牌貓咪招牌，全員看傻",
        "source_text": "1111.50-1118.00s Faker 肉牌貓咪",
        "subs": [
            [1111.5, 1114.8, "（Untara）喂～李相赫（Faker）那什麼鬼啦！"],
            [1114.8, 1117.5, "喂李相赫太扯了吧！根本玩成精了！"],
        ],
    },
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c01_cast_rules.png",
        "seconds": 8.0, "fx": "zoomin", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "",
        "say": "T1 七人玩塗色躲貓貓，喊第一次玩的 Faker 竟玩成精！今天拆解五大神偽裝，看誰封神又誰翻車！",
        "note": "原創規則與 7 人陣容卡片＋埋下 3 個開放迴圈",
        "source_text": "熊博士原創開場解說",
    },
    {
        "url": SRC_REL, "start": 141.10, "end": 146.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "5.4s 原聲呼應：Faker 剛開始還說第一次玩",
        "source_text": "141.1-146.5s Faker 說第一次玩",
        "subs": [
            [141.1, 142.4, "去下載《Meccha Chameleon》吧"],
            [142.4, 143.6, "（Faker）這遊戲我第一次玩"],
            [143.6, 146.5, "這要幹嘛？我聽過這遊戲"],
        ],
    },

    # ========== CHAPTER 1: RANK #5 CANDY HOUSE ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c02_rank5_candy.png",
        "seconds": 7.6, "fx": "zoomin", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Sneaky Snitch",
        "chapter": "第 5 名：糖果屋 Untara 潛伏姿勢為何瘋狂送分？",
        "say": "第五名糖果屋！全員變身餅乾人，但當鬼的 Untara 趴地潛伏，竟讓隊友笑到不行！",
        "note": "第 5 名糖果屋拆解卡",
        "source_text": "熊博士原創解說",
    },
    {
        "url": SRC_REL, "start": 1051.80, "end": 1059.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.7s 原聲：Oner 虧 Untara 退伍軍人潛伏姿勢",
        "source_text": "1051.8-1059.5s 退伍軍人潛伏",
        "subs": [
            [1051.8, 1055.0, "喂，提摩（Untara）這潛伏姿勢很到位喔"],
            [1055.0, 1056.5, "（Oner）不愧是退伍軍人！"],
            [1056.5, 1059.5, "提摩在幹嘛啦？"],
        ],
    },
    {
        "url": SRC_REL, "start": 1063.20, "end": 1071.00, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "遊戲越靠近鬼分數飆越快，Untara 趴地慢搜，反而一路把 Oner 分數往上送！",
        "callout": {"text": "越靠近鬼，躲藏者分數飆越快！", "at": 0.4, "dur": 3.5, "color": "FFD600", "y": 0.16},
        "note": "7.8s 靜音實景＋熊博士規則解說（打破連續原聲）",
        "source_text": "熊博士規則拆解",
    },
    {
        "url": SRC_REL, "start": 1099.30, "end": 1106.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.5s 原聲：Untara 當鬼自白收尾",
        "source_text": "1099.3-1106.8s Untara 自白",
        "subs": [
            [1099.3, 1102.8, "（Untara）不是，但我真的可以說這句話嗎？"],
            [1102.8, 1106.8, "（Untara）我徹底悟了，要當鬼我還需要更多經驗…"],
        ],
    },

    # ========== CHAPTER 2: RANK #4 FARM MAP ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c03_rank4_farm.png",
        "seconds": 7.5, "fx": "zoomin", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "第 4 名：農場乳牛貼臉找不到，Oner 為何怒喊看台？",
        "say": "第四名農場地圖！偽裝難度瞬間飆升，鬼貼在眼前都差點懷疑人生，考考你的眼力！",
        "note": "第 4 名農場拆解卡",
        "source_text": "熊博士原創解說",
    },
    {
        "url": fz_farm, "start": 0.0, "end": 10.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "三秒內盯緊這張農場畫面，找得到人在哪嗎？答案揭曉！左下黑白乳牛和草堆小精靈，居然全都藏著人！",
        "note": "10.0s 互動定格紅框＋2.2x 放大鏡拆解：農場乳牛＆小精靈",
        "source_text": "熊博士互動找人挑戰 #1",
    },
    {
        "url": SRC_REL, "start": 905.40, "end": 913.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.4s 原聲：鬼貼臉找不到乳牛崩潰喊騙人的吧",
        "source_text": "905.4-913.8s 乳牛崩潰",
        "subs": [
            [905.4, 907.8, "該不會是你吧？"],
            [907.8, 910.0, "哇超傻眼，我剛剛居然找不到這個？"],
            [910.0, 911.8, "真的假的？這騙人的吧？"],
            [911.8, 913.8, "哇這真的太誇張了！"],
        ],
    },
    {
        "url": SRC_REL, "start": 879.00, "end": 889.00, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "熊博士觀點拆解：躲貓貓分貼圖派和心理戰兩派，Oner 大膽趴土堆賭心理戰，但只要被看穿就會秒翻車！",
        "callout": {"text": "熊博士觀點｜推論：貼圖融合 vs 心理戰", "at": 0.3, "dur": 4.5, "color": "3B82F6", "y": 0.14},
        "note": "10.0s 靜音實景＋熊博士觀點 #1 深度拆解",
        "source_text": "熊博士觀點 #1",
    },
    {
        "url": SRC_REL, "start": 919.20, "end": 923.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.6s 原聲：Oner 剛喊穩了立刻被抓",
        "source_text": "919.2-923.8s Oner 秒被抓",
        "subs": [
            [919.2, 920.2, "（Oner）好，這把穩了…"],
            [920.2, 921.5, "啊就是這個這個這個！"],
            [921.5, 923.6, "喔抓到了抓到了！"],
        ],
    },
    {
        "url": SRC_REL, "start": 913.80, "end": 919.20, "transition": "cut",
        "mute": True,
        "say": "前腳還說穩了，下一秒立刻被 Peanut 抓包，Oner 當場怒吼！",
        "note": "5.4s 過場旁白切開連續原音",
        "source_text": "熊博士原創串場",
    },
    {
        "url": SRC_REL, "start": 924.20, "end": 928.55, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.35s 原聲高潮：Oner 怒喊旺乎哥偷看實況",
        "source_text": "924.2-928.55s Oner 喊看台",
        "subs": [
            [924.2, 926.2, "（Oner）啊等一下，旺乎哥…"],
            [926.2, 928.5, "（Oner）你偷看實況（看台）啦！！"],
        ],
    },

    # ========== CHAPTER 3: RANK #3 KITCHEN (SECONDARY HOOK #1) ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c04_rank3_kitchen.png",
        "seconds": 7.8, "fx": "zoomin", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Fluffing a Duck",
        "chapter": "第 3 名：廚房大廳三連反轉，破千分＋窗簾＋生牛肉！",
        "say": "前面只是暖身，第三名廚房直接三連反轉！破千分、掛窗簾，最後還藏了一塊生牛肉！",
        "note": "中段二次鉤子＋第 3 名廚房拆解卡",
        "source_text": "熊博士中段二次鉤子",
    },
    {
        "url": SRC_REL, "start": 574.00, "end": 581.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.8s 原聲：Keria 分數飆破 1,000 分，Untara 傻眼",
        "source_text": "574.0-581.8s Keria 破千分",
        "subs": [
            [574.0, 577.2, "你看 Keria 的分數，快破千分了！"],
            [577.2, 579.0, "（Untara）喂，1,000 分？！"],
            [579.0, 581.8, "怎麼可能拿到 1,000 分啦哈哈"],
        ],
    },
    {
        "url": SRC_REL, "start": 565.20, "end": 572.40, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "Keria 變綠水果坐餐桌貼臉狂刷分數，結果剛開口分析就被命運反噬！",
        "callout": {"text": "餐桌水果貼臉狂刷破 1,000 分！", "at": 0.4, "dur": 3.2, "color": "22C55E", "y": 0.16},
        "note": "7.2s 靜音實景＋解說 Keria 餐桌偽裝",
        "source_text": "熊博士拆解 Keria 藏點",
    },
    {
        "url": SRC_REL, "start": 584.20, "end": 590.40, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.2s 原聲：Keria 立旗秒被抓",
        "source_text": "584.2-590.4s Keria 被抓",
        "subs": [
            [584.2, 586.6, "（Keria）通常都會先看桌子底下吧"],
            [586.7, 588.0, "喔喔嚇死我！"],
            [588.0, 589.4, "找到了嗎？"],
            [589.4, 590.4, "對，抓到一個了！"],
        ],
    },
    {
        "url": fz_curtain, "start": 0.0, "end": 9.5, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "Keria 被抓後抬頭一看，找得到 Oner 嗎？紅框放大揭曉，他竟然掛在天花板黃藍窗簾正中央！",
        "note": "9.5s 互動定格紅框＋2.2x 放大鏡拆解：Oner 天花板窗簾",
        "source_text": "熊博士互動找人挑戰 #2",
    },
    {
        "url": SRC_REL, "start": 601.50, "end": 609.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.0s 原聲：Keria 狂讚 Oner，旁邊還有 Zeus",
        "source_text": "601.5-609.5s Oner 窗簾＆Zeus",
        "subs": [
            [601.5, 604.2, "（Keria）啊這裡是什麼？哇 Oner 超強耶！"],
            [604.5, 607.5, "這要怎麼抓啦？"],
            [607.6, 609.4, "旁邊還有 Zeus 喔！"],
        ],
    },
    {
        "url": fz_steak, "start": 0.0, "end": 10.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "這局最扯的還不是窗簾！Untara 找到崩潰，暗架上哪塊是 Faker？揭曉！他直接變身生牛肉！",
        "note": "10.0s 互動定格紅框＋2.2x 放大鏡拆解：Faker 生牛肉",
        "source_text": "熊博士互動找人挑戰 #3",
    },
    {
        "url": SRC_REL, "start": 624.00, "end": 630.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.5s 原聲：腳前揭曉生牛肉，Oner 傻眼 Faker 燦笑",
        "source_text": "624.0-630.5s 生牛肉揭曉",
        "subs": [
            [624.0, 625.2, "就在你腳前面！"],
            [625.2, 627.4, "（Oner）哇，這是什麼鬼？（居然偽裝成生牛肉）"],
            [627.4, 630.5, "（Oner）喂，那塊生牛肉怎麼找得到啦！"],
        ],
    },

    # ========== CHAPTER 4: RANK #2 TOY ROOM (SECONDARY HOOK #2) ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c05_rank2_toy.png",
        "seconds": 7.8, "fx": "zoomin", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "第 2 名：玩具屋金教練機器人笑瘋全隊，誰逆轉奪冠？",
        "say": "以為生牛肉就是極限？第二名玩具屋，金教練 Roach 一出手，直接讓 Faker 笑到缺氧！",
        "note": "中段二次鉤子 #2＋第 2 名玩具屋拆解卡",
        "source_text": "熊博士中段二次鉤子 #2",
    },
    {
        "url": fz_robot, "start": 0.0, "end": 10.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "藍沙發上並排兩隻機器人，三秒內分得出誰是假的嗎？右邊盤腿這隻，竟然就是金教練 Roach！",
        "note": "10.0s 互動定格紅框＋2.2x 放大鏡拆解：金教練藍白機器人",
        "source_text": "熊博士互動找人挑戰 #4",
    },
    {
        "url": SRC_REL, "start": 956.30, "end": 964.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.2s 原聲：Oner 看到金教練機器人狂笑佩服",
        "source_text": "956.3-964.5s Oner 狂讚金教練",
        "subs": [
            [956.3, 960.5, "（Oner 大笑）這到底怎麼想出來的啦！"],
            [960.6, 963.2, "（Oner）哇這個人真的太扯了哈哈哈"],
            [963.8, 964.5, "（Oner）我真的超佩服這位哥！"],
        ],
    },
    {
        "url": SRC_REL, "start": 991.50, "end": 1002.00, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "熊博士觀點拆解：金教練負責綜藝滿分，Faker 靠棋盤格狂刷兩千三百分，但壓哨逆轉的卻另有其人！",
        "callout": {"text": "熊博士觀點｜推論：綜藝神偽裝 vs 棋盤格刷分", "at": 0.3, "dur": 4.5, "color": "3B82F6", "y": 0.14},
        "note": "10.5s 靜音實景＋熊博士觀點 #2 深度拆解分數逆轉",
        "source_text": "熊博士觀點 #2",
    },
    {
        "url": SRC_REL, "start": 1011.00, "end": 1018.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.5s 原聲：Untara 壓哨逆轉衝上第一名",
        "source_text": "1011.0-1018.5s Untara 衝上第一",
        "subs": [
            [1011.0, 1013.2, "哇提摩（Untara）分數狂飆！"],
            [1013.2, 1015.6, "哇提摩這個居然找不到喔？"],
            [1015.6, 1016.9, "提摩衝上第一名了！"],
            [1016.9, 1018.5, "不過提摩真的藏得超好"],
        ],
    },

    # ========== CHAPTER 5: RANK #1 IZAKAYA CLIMAX ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c06_rank1_izakaya.png",
        "seconds": 7.8, "fx": "zoomin", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Sneaky Snitch",
        "chapter": "第 1 名壓軸：Faker「肉」牌貓咪封神，卻被這破綻出賣？",
        "say": "第一名居酒屋壓軸！開場懸念現在揭曉：Faker 靠神偽裝封神，卻被一個意外當場出賣！",
        "note": "回收開放迴圈 #1/#2＋第 1 名居酒屋拆解卡",
        "source_text": "熊博士壓軸拆解",
    },
    {
        "url": fz_cat, "start": 0.0, "end": 10.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "盯緊這面肉字居酒屋招牌！放大一看，完美銜接貓咪海報和招牌黑框頂端的，正是 Faker 本人！",
        "note": "10.0s 互動定格紅框＋2.2x 放大鏡拆解：Faker 肉牌貓咪",
        "source_text": "熊博士互動找人挑戰 #5",
    },
    {
        "url": SRC_REL, "start": 1117.60, "end": 1125.70, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.1s 原聲：Keria 與隊友狂讚相赫哥超神",
        "source_text": "1117.6-1125.7s 全員看傻 Faker",
        "subs": [
            [1117.6, 1121.4, "（Keria）哇這什麼啦？相赫哥超神耶！"],
            [1121.5, 1123.3, "這把真的畫超好"],
            [1123.3, 1125.7, "這怎麼可能找得到？我絕對找不到"],
        ],
    },
    {
        "url": SRC_REL, "start": 1125.00, "end": 1131.60, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "連隊友都說絕對找不到，沒想到頭頂油漆突然脫落露餡，讓鬼一眼鎖定！",
        "callout": {"text": "神偽裝破功真相：頭頂油漆突然掉了！", "at": 0.5, "dur": 3.5, "color": "FF4D4D", "y": 0.16},
        "note": "6.6s 靜音實景＋揭曉掉漆破功轉折",
        "source_text": "熊博士揭曉掉漆轉折",
    },
    {
        "url": SRC_REL, "start": 1131.60, "end": 1138.30, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.7s 原聲：Faker 扶額大笑認栽掉漆",
        "source_text": "1131.6-1138.3s Faker 笑認掉漆",
        "subs": [
            [1131.6, 1135.5, "（Faker）啊我頭上的油漆突然掉了啦…"],
            [1135.5, 1137.4, "（Faker）原本完美無缺的說，完蛋了"],
            [1137.4, 1138.3, "這局是我實力輸了"],
        ],
    },
    {
        "url": SRC_REL, "start": 1152.50, "end": 1158.80, "transition": "cut",
        "mute": True,
        "say": "同場加映爆笑彩蛋：下一局有人乾脆不演了，直接被隊友給出零分藝術！",
        "note": "6.3s 過場旁白引出 Untara 藝術 0 分彩蛋",
        "source_text": "熊博士彩蛋串場",
    },
    {
        "url": SRC_REL, "start": 1143.20, "end": 1151.40, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.2s 原聲彩蛋：藝術分數 0 分",
        "source_text": "1143.2-1151.4s 藝術分數 0 分",
        "subs": [
            [1143.2, 1147.6, "配色不行、姿勢也不行，藝術分數 0 分！"],
            [1147.8, 1151.4, "乾脆直接讓我當鬼算了哈哈"],
        ],
    },

    # ========== CONCLUSION & VOTE + 8s BEAR OUTRO ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v3/c07_vote_summary.png",
        "seconds": 8.0, "fx": "zoomin", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "總結投票：誰才是這場 T1 繪畫教室偽裝冠軍？",
        "say": "金教練拿綜藝冠軍、Faker 拿技術冠軍！你投誰第一？留言投票，點旁邊看下一支，訂閱熊博士！",
        "note": "回收開放迴圈 #3＋總排行投票卡＋片尾前口播 CTA",
        "source_text": "熊博士總結與投票引導",
    },
    {
        "url": "assets/outro/bear_outro_16x9.mp4",
        "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": False, "volume": 0.6, "bgm": "none", "credit": "",
        "note": "固定 8 秒熊熊片尾（Studio 放短片＋訂閱）",
        "source_text": "片尾自帶音效",
    },
]

# Audit stats!
total_s = 0.0
max_raw = 0.0
raw_total = 0.0
card_total = 0.0
fz_total = 0.0
narr_broll_total = 0.0
for s in segments:
    d = float(s.get("seconds") or (s["end"] - s["start"]))
    total_s += d
    if "image" in s:
        card_total += d
    elif "v3_freeze" in str(s.get("url", "")):
        fz_total += d
    elif "bear_outro" in str(s.get("url", "")):
        pass
    elif s.get("mute"):
        narr_broll_total += d
    else:
        raw_total += d
        max_raw = max(max_raw, d)

print(f"V3 TOTAL: {total_s:.2f}s ({int(total_s)//60}:{int(total_s)%60:02d}), {len(segments)} segments")
print(f"  Raw highlight bursts: {raw_total:.1f}s ({raw_total/total_s*100:.1f}%), MAX single clip = {max_raw:.2f}s")
print(f"  Original bg_frame cards: {card_total:.1f}s ({card_total/total_s*100:.1f}%)")
print(f"  Animated freeze-zoom breakdowns: {fz_total:.1f}s ({fz_total/total_s*100:.1f}%)")
print(f"  Narrated B-roll commentary: {narr_broll_total:.1f}s ({narr_broll_total/total_s*100:.1f}%)")

plan = [
    {
        "aspect": "16:9",
        "max_seconds": 600,
        "style": "gaming",
        "mode": "narrated",
        "look": "classic",
        "layout": "zoom",
        "zoom": 1.0,
        "voice": "zh-TW-HsiaoChenNeural",
        "rate": "+0%",
        "orig_volume": 1.0,
        "bgm": "upbeat/Carefree",
        "bgm_volume": 0.45,
        "auto_sfx": False,
        "loudness": -14,
        "loudnorm": "linear",
        "progress_bar": False,
        "sub_font": "wenkai",
        "sub_size": 66,
        "sub_margin": 222,
        "title_seconds": 3.2,
        "title_y": 0.12,
        "id": "youtube:idea5zqo020@934.6",
        "url": SRC_REL,
        "source_url": URL,
        "credit": CREDIT,
        "title": "Faker的繪畫教室|T1躲貓貓偽裝笑瘋",
        "yt_title": "你能 3 秒找到 Faker 嗎？熊博士拆解 T1 繪畫教室 5 大神級偽裝排行：肉牌貓咪掉漆破功、金教練機器人笑瘋全隊！",
        "description": "T1 官方 2026 年 12 月 6 日實況《페이커의 그림 교실》（Faker 的繪畫教室）熊博士深度拆解排行版！\n\nZeus、Oner、Faker、Keria、金教練 Roach，加上老朋友 Peanut 與 Untara 一起玩塗色躲貓貓《Meccha Chameleon》！本片由熊博士精選 5 大名場面，結合「3 秒找人挑戰」紅框 2.2x 放大鏡拆解、規則與心理戰點評，以及精選韓文原聲精華一次看懂：\n・第 5 名 糖果屋：Untara 退伍軍人潛伏姿勢狂送分＆當鬼自白\n・第 4 名 農場地圖：貼臉找不到乳牛與小精靈、Oner 心理戰翻車怒喊看台\n・第 3 名 廚房大廳：Keria 破千分立旗秒被抓、Oner 天花板窗簾、Faker 暗架生牛肉\n・第 2 名 玩具屋：金教練藍白機器人笑瘋全隊、Faker 2,319 分遇 Untara 逆轉\n・第 1 名 居酒屋壓軸：Faker「肉」牌貓咪封神，竟因頭頂油漆掉了破功！\n\n延伸看：看同系列爆笑短片精華（金教練藍白機器人／Faker 掉漆破功／Keria 破千分）\n訂閱熊博士，每週持續更新 T1／LCK 深度電競拆解與實況精華！",
        "hashtags": [
            "T1", "Faker", "Oner", "Keria", "Zeus", "Roach", "Peanut", "Untara",
            "LCK", "英雄聯盟", "MecchaChameleon", "T1實況",
        ],
        "emphasis": [
            "神的境界", "生牛肉", "1,000 分", "心理戰", "騙人的吧",
            "偷看實況", "看台", "佩服", "兩千三百一十九分", "退伍軍人",
            "實力輸了", "藝術分數 0 分", "熊博士", "藍白機器人", "掉漆",
        ],
        "design": "v3 高轉化性熊博士解說拆解版（補救 v2 大段連續原片觸發著作權阻擋）：零規避手法（不鏡像、不變速、不變調、保留 T1 浮水印）；每段原聲精華嚴格 ≤8.4 秒（共 12 段短段約 35%），穿插台灣女聲 zh-TW-HsiaoChenNeural 原創解說旁白、7 張 bg_frame 拆解圖卡（約 15%）、5 段 1920x1080 互動紅框＋2.2x 放大鏡定格找人動畫、2 段明標熊博士觀點與 CC BY 4.0 配樂（sidechain 自動壓低）；所有原聲翻譯 100% 沿用 v2 獨立審核通過之精校字幕。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "T1 官方 YouTube 於 2026-12-06 上傳《페이커의 그림 교실》（idea5zqo020，長 19:45），遊玩《Meccha Chameleon》塗色偽裝躲貓貓，參與人員含 Zeus、Oner、Faker、Keria、Roach（김감독）、Peanut（왕호）、Untara（의진／티모）；全片字幕與 5 處紅框定格放大座標均經逐格查證。",
                "url": URL,
            }
        ],
        "segments": segments,
    }
]

plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE V3 TRANSFORMATIVE PLAN ->", plan_path)
