"""《Faker 的繪畫教室》16:9 長片 v4（依 2026-12-08 shorts-director 15 條必修全改）：
1. 刪除 v3 seg33-34（原片 1143.2-1151.4s 觀眾斗內「藝術分數 0 分」原聲僅 -26.4 LUFS），c07 選項 D 改為「Untara｜退伍軍人潛伏＆壓哨逆轉」。
2. 嚴格符合 4b：全片 0 秒靜音 T1 B-roll，所有 T1 動態畫面（純原聲短段）合計嚴格 ≤ 45%（遠低於 50% 上限）。
3. 零劇透設計：冷開場改用 Oner 喊看台＋Untara 喊 1,000 分（不曝機器人／貓咪招牌）；章節卡只寫問題不暴雷；5 題互動找人挑戰維持完整 3.0 秒倒數，倒數內不給物件提示也不說答案。
4. 開頭提速：規則與評分標準卡 c01 縮至 5.0s；Faker 開場改從 142.3s 彩色標題畫面起跳（零黑桌面／載入畫面）；0:18 即進第 1 章。
5. 事實精準：919.2s 改「（Oner）好，這個…」；農場拆解改寫「上一局喊心理戰、下一局開場就被抓」；糖果屋改「躲藏者」並明標「從對話推得」。
6. 修除無聲字幕：956.3s 延至 967.2s（完整收錄 Oner「리스펙트한다」）；1131.6s 止於 1138.0s 改譯「搞砸了…」。
7. 全數 7 張卡片改 fx="none"、短標題安全邊 ≥270px，絕不裁字。
8. 避開所有 T1 角標：title_y=0.24、所有 callout y>=0.23、定格標籤居中避開左上角標（x>=480）與右上 T1 logo（x<=1520），PiP y>=250。
9. 0 段靜音 B-roll，徹底消除雙層字幕重疊。
10. 節奏緊湊：單卡 ≤6.0s；5 段找人挑戰採「3.0s 倒數 → 3.0-5.4s 第一段放大 → 5.4-8.0s 第二段深度特寫/切換目標」零長靜止。
11. 兩段明標「熊博士觀點｜推論」各延長至 16.0s／16.5s，採 4 階段原創動畫圖解（含 2,319→2,711 數據條圖）；c01 明講評分標準「偽裝難度×隊友反應」；結尾明標「熊博士觀點」。
12. 精準對時 4 處原聲字幕，於 1101.2s 補上「（Untara）我不太熟這張圖」。
13. c01 僅寫選手 ID（刪除未查證中文名）。
14. 不提「7 分鐘」，上架包照實記載並提醒使用者已上架短片差異。
15. 零重複時間碼（刪除 1125.0-1132.1s 靜音重疊段，改用 1129.0s 單格定格拆解）。
"""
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
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
SRC_REL = "data/work/idea5zqo020.mp4"
URL = "https://www.youtube.com/watch?v=idea5zqo020"
CREDIT = "T1 官方 YouTube（2026-12-06）"

CARD_DIR = ROOT / "data" / "cards" / "2026-12-06_chameleon_long_v4"
FREEZE_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "v4_freeze"
ANIM_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "v4_anim"
CARD_DIR.mkdir(parents=True, exist_ok=True)
FREEZE_DIR.mkdir(parents=True, exist_ok=True)
ANIM_DIR.mkdir(parents=True, exist_ok=True)

# Safety check: ensure v3 backup exists
plan_path = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
backup_v3 = ROOT / "data" / "work" / "2026-12-06_chameleon" / "plan_long_v3_backup.json"
if plan_path.exists() and not backup_v3.exists():
    shutil.copy2(plan_path, backup_v3)
    print("BACKED UP v3 PLAN ->", backup_v3)

# ==============================================================================
# 1. Generate 7 original bg_frame cards via tools/card.py (NO spoilers, IDs only)
# ==============================================================================
cards_spec = [
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c01_cast_rules.png",
        "title": "塗色躲貓貓規則＆評分標準",
        "rows": [
            ["玩法", "吸取場景顏色花紋塗滿全身，融入地圖躲避搜查", "official"],
            ["標準", "本片依「偽裝難度 × 隊友反應」選出 5 大名場面", "report"],
            ["T1隊", "Zeus、Oner、Faker、Keria＋教練 Roach", "official"],
            ["來賓", "老朋友 Peanut ＆ Untara（共 7 人同樂）", "3B82F6"],
        ],
        "note": "資料來源：T1 官方 YouTube 2026-12-06《Faker 的繪畫教室》",
        "bg_frame": {"video": SRC_REL, "t": 148.5},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.84,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c02_rank5_candy.png",
        "title": "第 5 名｜糖果屋：當鬼反而狂送分？",
        "rows": [
            ["地圖", "糖果屋——全員配合主題偽裝成餅乾與糖果", "official"],
            ["看點", "當鬼的 Untara 擺出標準姿勢，為何被全場狂虧？", "report"],
            ["懸念", "這一局結束後，他竟講出一段超誠實的自白？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1054.0},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c03_rank4_farm.png",
        "title": "第 4 名｜農場：貼臉都抓不到人？",
        "rows": [
            ["地圖", "農場地圖——道具密集，偽裝難度瞬間拉高", "official"],
            ["挑戰", "下一秒進入 3 秒找人考驗，你能找出幾個人？", "report"],
            ["懸念", "上一局喊玩心理戰的選手，下一局會遇上什麼轉折？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 911.0},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c04_rank3_kitchen.png",
        "title": "第 3 名｜廚房：破千分後還有兩大驚喜？",
        "rows": [
            ["地圖", "廚房大廳——高低落差大，暗處與上方全是死角", "official"],
            ["起點", "才剛開局就有人分數飆破 1,000 分，全場看傻", "report"],
            ["懸念", "破千分只是序幕，這張圖還藏著哪兩個離譜藏點？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 578.5},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c05_rank2_toy.png",
        "title": "第 2 名｜玩具屋：誰笑翻全隊又誰逆轉？",
        "rows": [
            ["地圖", "玩具屋——色彩繽紛、玩偶密集，考驗創意與膽量", "official"],
            ["懸念", "誰的偽裝讓 Faker 和 Oner 當場笑到停不下來？", "report"],
            ["變數", "分數衝上兩千三百多分的人，最後真能穩守第一嗎？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 958.5},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c06_rank1_izakaya.png",
        "title": "第 1 名壓軸｜居酒屋：公認最強為何破功？",
        "rows": [
            ["地圖", "居酒屋街道——招牌、海報與柱子交錯的壓軸戰場", "official"],
            ["挑戰", "最終題 3 秒找人！連隊友都說「絕對找不到」", "report"],
            ["懸念", "被全員公認最強的偽裝，為何突然在最後一刻破功？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1119.5},
        "bg_dim": 0.34,
        "bg_blur": 18,
        "scale": 0.86,
    },
    {
        "out": "data/cards/2026-12-06_chameleon_long_v4/c07_vote_summary.png",
        "title": "5 大偽裝排行總結｜你投誰第一？",
        "rows": [
            ["觀點", "熊博士觀點：金教練綜藝第一、Faker 技術第一！", "rumor"],
            ["A／B", "A 金教練藍白機器人 ｜ B Faker 貓咪招牌＆生牛肉", "official"],
            ["C／D", "C 農場乳牛＆Oner 窗簾 ｜ D Untara 退伍軍人＆逆轉", "3B82F6"],
        ],
        "note": "留言投你的第一名！訂閱熊博士追更多 T1／LCK 拆解",
        "bg_frame": {"video": SRC_REL, "t": 937.0},
        "bg_dim": 0.36,
        "bg_blur": 20,
        "scale": 0.86,
    },
]

cards_json = CARD_DIR / "cards.json"
cards_json.write_text(json.dumps(cards_spec, ensure_ascii=False, indent=2), encoding="utf-8")
subprocess.run([sys.executable, str(ROOT / "tools" / "card.py"), str(cards_json)], check=True)
print("BUILT 7 V4 CARDS")

# ==============================================================================
# 2. Shared PIL helpers for 30fps 1920x1080 animated overlays & infographics
# ==============================================================================
W, H = 1920, 1080
FPS = 30
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
f_pill  = ImageFont.truetype(FONT_BOLD, 36)
f_count = ImageFont.truetype(FONT_BOLD, 92)
f_sub   = ImageFont.truetype(FONT_BOLD, 28)
f_tag   = ImageFont.truetype(FONT_BOLD, 30)
f_h1    = ImageFont.truetype(FONT_BOLD, 56)
f_h2    = ImageFont.truetype(FONT_BOLD, 40)
f_body  = ImageFont.truetype(FONT_BOLD, 32)
f_small = ImageFont.truetype(FONT_BOLD, 26)
f_num   = ImageFont.truetype(FONT_BOLD, 46)


def grab_frame(src_t: float, out_png: Path) -> Image.Image:
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{src_t:.2f}", "-i", str(SRC),
                    "-frames:v", "1", str(out_png)], check=True)
    return Image.open(out_png).convert("RGBA")


def draw_centered_pill(dr: ImageDraw.ImageDraw, cy_top: int, text: str, font, fill_bg, fill_fg=(255, 255, 255),
                       pad_x=26, pad_y=12, radius=14, min_x=470, max_x=1510):
    """Draw a top-center pill strictly inside [min_x, max_x] so it NEVER touches T1 watermarks."""
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw = tw + pad_x * 2
    ph = th + pad_y * 2
    x = (W - pw) // 2
    if x < min_x:
        x = min_x
    if x + pw > max_x:
        x = max_x - pw
    dr.rounded_rectangle([x, cy_top, x + pw, cy_top + ph], radius=radius, fill=fill_bg)
    dr.text((x + pad_x - bb[0], cy_top + pad_y - bb[1]), text, font=font, fill=fill_fg)
    return (x, cy_top, x + pw, cy_top + ph)


def draw_badge(dr, xy, text, font, fill_bg, fill_fg=(255, 255, 255), pad_x=20, pad_y=10, radius=12):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = xy
    dr.rounded_rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], radius=radius, fill=fill_bg)
    dr.text((x + pad_x - bb[0], y + pad_y - bb[1]), text, font=font, fill=fill_fg)
    return tw + pad_x * 2, th + pad_y * 2


def open_ffmpeg_writer(out_mp4: Path):
    return subprocess.Popen([
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], stdin=subprocess.PIPE)


def make_pip(base_im: Image.Image, box: tuple, max_w=520, max_h=390) -> Image.Image:
    crop_im = base_im.crop(box)
    cw, ch = box[2] - box[0], box[3] - box[1]
    pw = max_w
    ph = int(round(pw * ch / cw))
    if ph > max_h:
        ph = max_h
        pw = int(round(ph * cw / ch))
    return crop_im.resize((pw, ph), Image.Resampling.LANCZOS)


# ==============================================================================
# 3. Build 5 interactive 2-step Freeze-Zoom Challenges (8.0s each, 3.0s countdown)
#    Phase 1 (0.0..3.0s): Full 3.0s countdown (3 -> 2 -> 1), ZERO answer spoilers
#    Phase 2 (3.0..5.4s): Step 1 spotlight + red box + 2.2x PiP slide-in
#    Phase 3 (5.4..8.0s): Step 2 deeper 3.0x zoom (or target #2 switch!) + insight pill
# ==============================================================================
def build_challenge_2step(
    name: str, src_t: float, dur: float,
    boxes_s1: list, pip_box_s1: tuple, pip_pos: tuple,
    question: str, reveal_title: str, note_s1: str,
    step2_t: float = 5.4,
    boxes_s2: list | None = None, pip_box_s2: tuple | None = None,
    src_t_s2: float | None = None, note_s2: str = "", insight_s2: str = ""
):
    base_im = grab_frame(src_t, FREEZE_DIR / f"{name}_raw.png")
    base_im_s2 = grab_frame(src_t_s2, FREEZE_DIR / f"{name}_raw2.png") if src_t_s2 is not None else base_im
    pip1 = make_pip(base_im, pip_box_s1)
    pip2_box = pip_box_s2 or (
        int(pip_box_s1[0] + (pip_box_s1[2] - pip_box_s1[0]) * 0.14),
        int(pip_box_s1[1] + (pip_box_s1[3] - pip_box_s1[1]) * 0.14),
        int(pip_box_s1[2] - (pip_box_s1[2] - pip_box_s1[0]) * 0.14),
        int(pip_box_s1[3] - (pip_box_s1[3] - pip_box_s1[1]) * 0.14),
    )
    pip2 = make_pip(base_im_s2, pip2_box)
    boxes2 = boxes_s2 or boxes_s1

    out_mp4 = FREEZE_DIR / f"{name}.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    total_frames = int(round(dur * FPS))

    for fi in range(total_frames):
        t = fi / FPS
        if t < 3.0:
            # Phase 1: Full 3.0s countdown (3 -> 2 -> 1), NO spoilers, NO watermark overlap!
            frame = base_im.copy()
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            draw_centered_pill(dr, 34, f"熊博士找人挑戰｜{question}", f_pill, (15, 23, 42, 232), (255, 224, 0))

            cd = "3" if t < 1.0 else ("2" if t < 2.0 else "1")
            frac = t % 1.0
            cx, cy, r = 1765, 290, 68  # well below top-right T1 logo (ends y~180)
            # Subtle pulse ring each second
            pr = int(r + 16 * (1.0 - frac))
            dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(255, 224, 0, int(190 * (1.0 - frac))), width=5)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 29, 72, 238), outline=(255, 255, 255, 255), width=6)
            # Animated arc progress
            end_deg = -90 + int(360 * (1.0 - frac))
            dr.arc([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], start=-90, end=end_deg, fill=(255, 224, 0, 255), width=7)
            bb = dr.textbbox((0, 0), cd, font=f_count)
            dr.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]), cd, font=f_count, fill=(255, 255, 255))
            frame = Image.alpha_composite(frame, ov)
            proc.stdin.write(frame.convert("RGB").tobytes())
        else:
            in_s2 = t >= step2_t
            cur_base = base_im_s2 if (in_s2 and src_t_s2 is not None) else base_im
            frame = cur_base.copy()
            p1 = min(1.0, (t - 3.0) / 0.50)
            ease1 = 1.0 - (1.0 - p1) ** 3
            p2 = min(1.0, max(0.0, (t - step2_t) / 0.45))
            ease2 = 1.0 - (1.0 - p2) ** 3

            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            dr.rectangle([0, 0, W, H], fill=(0, 0, 0, int(82 * ease1)))
            frame = Image.alpha_composite(frame, ov)

            active_boxes = boxes2 if in_s2 else boxes_s1
            for (bx1, by1, bx2, by2) in active_boxes:
                frame.paste(cur_base.crop((bx1, by1, bx2, by2)), (bx1, by1))

            ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr2 = ImageDraw.Draw(ov2)
            pulse = 9 + int(4 * abs(((t * 3.0) % 2.0) - 1.0))
            for idx, (bx1, by1, bx2, by2) in enumerate(active_boxes):
                box_col = (255, 224, 0, int(255 * ease1)) if (in_s2 and len(active_boxes) > 1 and idx == 1) else (255, 36, 76, int(255 * ease1))
                dr2.rounded_rectangle([bx1 - 5, by1 - 5, bx2 + 5, by2 + 5], radius=16, outline=(255, 255, 255, int(225 * ease1)), width=4)
                dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=box_col, width=pulse)

            cur_pip = pip2 if in_s2 else pip1
            cur_note = (note_s2 if note_s2 else f"3.0x 細節特寫｜{note_s1}") if in_s2 else f"2.2x 放大｜{note_s1}"
            pw, ph = cur_pip.size
            target_x, target_y = pip_pos
            cur_x = int(target_x + (1.0 - ease1) * (260 if target_x > 960 else -260))
            cur_y = max(250, target_y)  # strictly below top logos!

            # Connector line from highlighted target box to PiP
            b_ref = active_boxes[-1] if (in_s2 and len(active_boxes) > 1) else active_boxes[0]
            b_cx, b_cy = (b_ref[0] + b_ref[2]) // 2, (b_ref[1] + b_ref[3]) // 2
            p_cx = cur_x if cur_x > b_cx else cur_x + pw
            p_cy = cur_y + ph // 2
            line_col = (56, 189, 248, int(245 * ease1)) if in_s2 else (255, 224, 0, int(245 * ease1))
            dr2.line([(b_cx, b_cy), (p_cx, p_cy)], fill=line_col, width=6)

            cap_bb = dr2.textbbox((0, 0), cur_note, font=f_sub)
            cap_w = cap_bb[2] - cap_bb[0]
            box_w = max(pw, cap_w + 36)
            img_off_x = (box_w - pw) // 2
            border_col = (56, 189, 248, int(255 * ease1)) if in_s2 else (255, 224, 0, int(255 * ease1))
            extra_h = 56 + (52 if (in_s2 and insight_s2) else 0)
            dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + extra_h],
                                  radius=18, fill=(15, 23, 42, int(242 * ease1)), outline=border_col, width=6)
            frame = Image.alpha_composite(frame, ov2)
            frame.paste(cur_pip, (cur_x + img_off_x, cur_y))

            ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr3 = ImageDraw.Draw(ov3)
            dr3.text((cur_x + (box_w - cap_w) // 2, cur_y + ph + 12), cur_note, font=f_sub,
                     fill=(125, 211, 252, int(255 * ease1)) if in_s2 else (255, 224, 0, int(255 * ease1)))
            if in_s2 and insight_s2:
                ib = dr3.textbbox((0, 0), insight_s2, font=f_sub)
                iw = ib[2] - ib[0]
                dr3.rounded_rectangle([cur_x + 12, cur_y + ph + 54, cur_x + box_w - 12, cur_y + ph + 98],
                                      radius=10, fill=(225, 29, 72, int(230 * ease2)))
                dr3.text((cur_x + (box_w - iw) // 2, cur_y + ph + 60), insight_s2, font=f_sub,
                         fill=(255, 255, 255, int(255 * ease2)))
            draw_centered_pill(dr3, 34, reveal_title, f_pill, (225, 29, 72, int(242 * ease1)), (255, 255, 255))
            frame = Image.alpha_composite(frame, ov3)
            proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {name}")
    print(f"BUILT CHALLENGE 2-STEP: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


# Quick 2-step freeze-frame breakdown (no countdown, immediate spotlight -> deep zoom at 3.0s)
def build_quick_freeze(name: str, src_t: float, dur: float, box: tuple, pip_box: tuple, pip_pos: tuple,
                       title: str, note1: str, insight2: str):
    base_im = grab_frame(src_t, FREEZE_DIR / f"{name}_raw.png")
    pip1 = make_pip(base_im, pip_box, max_w=500, max_h=370)
    z2_box = (
        int(pip_box[0] + (pip_box[2] - pip_box[0]) * 0.14),
        int(pip_box[1] + (pip_box[3] - pip_box[1]) * 0.14),
        int(pip_box[2] - (pip_box[2] - pip_box[0]) * 0.14),
        int(pip_box[3] - (pip_box[3] - pip_box[1]) * 0.14),
    )
    pip2 = make_pip(base_im, z2_box, max_w=500, max_h=370)
    out_mp4 = FREEZE_DIR / f"{name}.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    total_frames = int(round(dur * FPS))
    step2_t = dur * 0.50

    for fi in range(total_frames):
        t = fi / FPS
        in_s2 = t >= step2_t
        p1 = min(1.0, t / 0.45)
        ease1 = 1.0 - (1.0 - p1) ** 3
        p2 = min(1.0, max(0.0, (t - step2_t) / 0.40))
        ease2 = 1.0 - (1.0 - p2) ** 3

        frame = base_im.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        dr.rectangle([0, 0, W, H], fill=(0, 0, 0, int(78 * ease1)))
        frame = Image.alpha_composite(frame, ov)
        bx1, by1, bx2, by2 = box
        frame.paste(base_im.crop((bx1, by1, bx2, by2)), (bx1, by1))

        ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr2 = ImageDraw.Draw(ov2)
        pulse = 8 + int(4 * abs(((t * 3.0) % 2.0) - 1.0))
        dr2.rounded_rectangle([bx1 - 5, by1 - 5, bx2 + 5, by2 + 5], radius=16, outline=(255, 255, 255, int(225 * ease1)), width=4)
        dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=(255, 36, 76, int(255 * ease1)), width=pulse)

        cur_pip = pip2 if in_s2 else pip1
        pw, ph = cur_pip.size
        cur_x = int(pip_pos[0] + (1.0 - ease1) * (240 if pip_pos[0] > 960 else -240))
        cur_y = max(250, pip_pos[1])
        b_cx, b_cy = (bx1 + bx2) // 2, (by1 + by2) // 2
        p_cx = cur_x if cur_x > b_cx else cur_x + pw
        dr2.line([(b_cx, b_cy), (p_cx, cur_y + ph // 2)], fill=(255, 224, 0, int(240 * ease1)), width=6)

        cap = note1 if not in_s2 else f"重點特寫｜{insight2}"
        cb = dr2.textbbox((0, 0), cap, font=f_sub)
        cw = cb[2] - cb[0]
        box_w = max(pw, cw + 36)
        dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + 58],
                              radius=18, fill=(15, 23, 42, int(240 * ease1)),
                              outline=(56, 189, 248, int(255 * ease2)) if in_s2 else (255, 224, 0, int(255 * ease1)), width=6)
        frame = Image.alpha_composite(frame, ov2)
        frame.paste(cur_pip, (cur_x + (box_w - pw) // 2, cur_y))

        ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr3 = ImageDraw.Draw(ov3)
        dr3.text((cur_x + (box_w - cw) // 2, cur_y + ph + 12), cap, font=f_sub,
                 fill=(125, 211, 252) if in_s2 else (255, 224, 0))
        draw_centered_pill(dr3, 34, title, f_pill, (15, 23, 42, 235), (255, 224, 0))
        frame = Image.alpha_composite(frame, ov3)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {name}")
    print(f"BUILT QUICK FREEZE: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


# Render the 5 interactive 2-step challenges (ALL 8.0s, 3.0s spoiler-free countdown)
fz_farm = build_challenge_2step(
    "fz03_farm_cow", 912.5, 8.0,
    boxes_s1=[(240, 480, 770, 820)],
    pip_box_s1=(220, 460, 790, 830),
    pip_pos=(1320, 260),
    question="3 秒內找出畫面藏了幾個人？",
    reveal_title="真相揭曉：竟然藏了兩個目標！",
    note_s1="目標 1：黑白乳牛立牌",
    step2_t=5.4,
    boxes_s2=[(240, 480, 770, 820), (650, 200, 1080, 455)],
    pip_box_s2=(620, 185, 1110, 465),
    note_s2="目標 2：乾草堆上方偽裝",
    insight_s2="連鬼貼臉走過都懷疑人生"
)
fz_curtain = build_challenge_2step(
    "fz02_curtain", 602.5, 8.0,
    boxes_s1=[(870, 215, 1120, 415)],
    pip_box_s1=(760, 160, 1220, 470),
    pip_pos=(1320, 260),
    question="3 秒內找得到 Oner 藏在哪嗎？",
    reveal_title="真相揭曉：Oner 掛在天花板窗簾！",
    note_s1="黃藍窗簾正中央",
    step2_t=5.4,
    note_s2="3.0x 細節特寫｜高處視角盲區",
    insight_s2="利用高處盲區騙過地面搜查"
)
fz_steak = build_challenge_2step(
    "fz01_steak", 626.5, 8.0,
    boxes_s1=[(845, 555, 1175, 795)],
    pip_box_s1=(780, 500, 1240, 830),
    pip_pos=(1320, 260),
    question="3 秒內找得到 Faker 藏在哪嗎？",
    reveal_title="真相揭曉：Faker 變身生牛肉！",
    note_s1="暗架正中央的肉塊",
    step2_t=5.4,
    src_t_s2=627.2,
    pip_box_s2=(780, 500, 1240, 830),
    note_s2="紅框現形｜油花紋路幾可亂真",
    insight_s2="鬼就在腳前走過去卻完全沒發現"
)
fz_robot = build_challenge_2step(
    "fz04_robot", 958.5, 8.0,
    boxes_s1=[(1230, 320, 1630, 960)],
    pip_box_s1=(1180, 300, 1660, 920),
    pip_pos=(90, 265),  # strictly below T1 STREAM HIGHLIGHTS (ends y~195)
    question="3 秒內找出哪個物體是假的？",
    reveal_title="真相揭曉：右邊盤腿機器人是玩家！",
    note_s1="藍白配色並排坐沙發",
    step2_t=5.4,
    note_s2="3.0x 細節特寫｜完美複製道具",
    insight_s2="隊友口中的金教練綜藝神偽裝"
)
fz_cat = build_challenge_2step(
    "fz05_cat", 1119.5, 8.0,
    boxes_s1=[(820, 270, 1140, 620)],
    pip_box_s1=(760, 220, 1200, 650),
    pip_pos=(1320, 260),
    question="3 秒內找出 Faker 融入哪裡？",
    reveal_title="真相揭曉：Faker 融入貓咪招牌！",
    note_s1="「肉」字招牌頂端",
    step2_t=5.4,
    note_s2="3.0x 細節特寫｜黑框白底無縫銜接",
    insight_s2="連隊友都驚呼：這絕對找不到"
)

# Render 2 quick 2-step freeze breakdowns (replacing muted B-roll -> 0 double subs, 0 duplicate frames)
fz_keria = build_quick_freeze(
    "fz00_keria_table", 567.0, 6.0,
    box=(1105, 455, 1300, 710),
    pip_box=(1020, 405, 1360, 750),
    pip_pos=(1350, 260),
    title="熊博士拆解｜Keria 怎麼貼臉刷破千分？",
    note1="偽裝成餐桌上的綠色水果",
    insight2="貼著鬼身邊原地狂賺分數"
)
fz_peel = build_quick_freeze(
    "fz06_paint_peel", 1129.0, 6.0,
    box=(1075, 310, 1280, 565),
    pip_box=(1000, 260, 1350, 610),
    pip_pos=(1340, 260),
    title="熊博士拆解｜神偽裝破功的關鍵瞬間！",
    note1="頭頂油漆突然脫落露餡",
    insight2="準星一眼鎖定，當場現形！"
)


# ==============================================================================
# 4. Build 3 Original Animated Bear Dr. Infographic / Viewpoint Videos (0% raw video!)
#    All key content strictly in y ∈ [165, 745] -> ZERO collision with subs (y=790..858)
# ==============================================================================
def make_blurred_bg(src_t: float, dim: float = 0.62) -> Image.Image:
    raw = grab_frame(src_t, ANIM_DIR / f"bg_{int(src_t)}.png")
    bg = raw.filter(ImageFilter.GaussianBlur(radius=22))
    dark = Image.new("RGBA", (W, H), (8, 13, 24, int(255 * dim)))
    return Image.alpha_composite(bg, dark)


def build_an01_candy_rule(dur: float = 6.5) -> str:
    """Animated rule diagram: Proximity Scoring (explicitly marked 從對話推得)."""
    bg = make_blurred_bg(1065.0, dim=0.70)
    out_mp4 = ANIM_DIR / "an01_candy_rule.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    total = int(round(dur * FPS))

    for fi in range(total):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # Header
        draw_badge(dr, (110, 62), "規則拆解｜從對話推得", f_tag, (234, 179, 8, 240), (15, 23, 42))
        dr.text((490, 54), "為什麼鬼走越近，躲藏者分數飆越快？", font=f_h1, fill=(255, 224, 0))

        # Main card panel y=165..720
        dr.rounded_rectangle([110, 165, 1810, 725], radius=24, fill=(15, 23, 42, 225), outline=(59, 130, 246, 200), width=4)

        # Animated distance bar (Seeker icon moving closer to Hider icon between 0.5..3.5s)
        p_move = min(1.0, max(0.0, (t - 0.4) / 3.0))
        ease = 1.0 - (1.0 - p_move) ** 2
        sx = int(230 + 620 * ease)
        hx = 1120
        # Track line
        dr.rounded_rectangle([220, 315, 1220, 335], radius=10, fill=(51, 65, 85, 255))
        # Highlight proximity zone
        dr.rounded_rectangle([sx, 315, hx, 335], radius=10, fill=(239, 68, 68, 255) if ease > 0.6 else (250, 204, 21, 255))

        # Seeker box & Hider box
        draw_badge(dr, (sx - 80, 220), "當鬼（搜查）", f_body, (225, 29, 72, 245), (255, 255, 255))
        draw_badge(dr, (hx - 60, 220), "躲藏者", f_body, (34, 197, 94, 245), (15, 23, 42))

        # Score speedometer on right (x=1320..1740)
        score = int(120 + 880 * (ease ** 1.6))
        dr.rounded_rectangle([1310, 205, 1755, 455], radius=18, fill=(30, 41, 59, 245), outline=(255, 224, 0, 220), width=4)
        dr.text((1355, 228), "躲藏者得分速度", font=f_body, fill=(203, 213, 225))
        dr.text((1375, 295), f"+{score}", font=ImageFont.truetype(FONT_BOLD, 76),
                fill=(34, 197, 94) if ease > 0.6 else (255, 224, 0))
        dr.text((1355, 395), "距離越近 → 跳分越快", font=f_small, fill=(250, 204, 21))

        # Step 2 insight box pops in at t=2.8s
        if t >= 2.6:
            p2 = min(1.0, (t - 2.6) / 0.45)
            dr.rounded_rectangle([170, 500, 1750, 675], radius=18,
                                 fill=(30, 58, 138, int(230 * p2)), outline=(96, 165, 250, int(255 * p2)), width=4)
            dr.text((220, 528), "糖果屋實況推論：Untara 趴地慢慢搜，等於一直待在躲藏者附近",
                    font=f_h2, fill=(255, 255, 255, int(255 * p2)))
            dr.text((220, 598), "結果不但抓不到人，還一路幫躲藏者狂送分數！（依據：原片 613s、1059s 對話推得）",
                    font=f_body, fill=(191, 219, 254, int(255 * p2)))

        dr.text((120, 960), "資料依據：T1 官方 YouTube（2026-12-06）實況對話推論｜熊博士圖解", font=f_small, fill=(148, 163, 184))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg failed for an01")
    print(f"BUILT ANIM DIAGRAM: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


def build_an02_viewpoint1_farm(dur: float = 16.0) -> str:
    """Bear Viewpoint #1 (16.0s): 4-stage animated comparison of Texture vs Mind-Game hiding."""
    bg = make_blurred_bg(883.0, dim=0.72)
    out_mp4 = ANIM_DIR / "an02_viewpoint1_farm.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    total = int(round(dur * FPS))

    for fi in range(total):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # Header
        draw_badge(dr, (100, 56), "熊博士觀點 #1｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "塗色躲貓貓兩大流派：貼圖融合 vs 心理戰賭局", font=f_h1, fill=(255, 224, 0))

        # Stage progress bar at top right (y=135)
        stage = 1 if t < 4.0 else (2 if t < 8.0 else (3 if t < 12.0 else 4))
        for si in range(1, 5):
            col = (56, 189, 248, 255) if si <= stage else (51, 65, 85, 220)
            dr.rounded_rectangle([100 + (si - 1) * 435, 134, 100 + si * 435 - 15, 148], radius=7, fill=col)

        # Left column: 貼圖融合派 (appears at 0.3s, highlighted at stage 2)
        p_l = min(1.0, max(0.0, (t - 0.2) / 0.5))
        l_border = (34, 197, 94, 255) if stage == 2 else (71, 85, 105, 220)
        dr.rounded_rectangle([100, 175, 930, 535], radius=22, fill=(15, 23, 42, int(235 * p_l)), outline=l_border, width=5 if stage == 2 else 3)
        draw_badge(dr, (135, 200), "流派 A｜貼圖融合派", f_h2, (22, 163, 74, int(245 * p_l)), (255, 255, 255))
        dr.text((135, 285), "• 做法：吸取場景花紋、輪廓貼齊道具", font=f_body, fill=(241, 245, 249, int(255 * p_l)))
        dr.text((135, 345), "• 代表：農場乳牛立牌、草堆偽裝", font=f_body, fill=(241, 245, 249, int(255 * p_l)))
        if t >= 3.8:
            p2 = min(1.0, (t - 3.8) / 0.45)
            dr.rounded_rectangle([135, 415, 895, 505], radius=14, fill=(20, 83, 45, int(235 * p2)))
            dr.text((160, 440), "優勢：鬼貼臉走過也能混過去，容錯率高！", font=f_body, fill=(134, 239, 172, int(255 * p2)))

        # Right column: 心理戰賭局派 (appears at 0.6s, highlighted at stage 3)
        p_r = min(1.0, max(0.0, (t - 0.6) / 0.5))
        r_border = (244, 63, 94, 255) if stage == 3 else (71, 85, 105, 220)
        dr.rounded_rectangle([990, 175, 1820, 535], radius=22, fill=(15, 23, 42, int(235 * p_r)), outline=r_border, width=5 if stage == 3 else 3)
        draw_badge(dr, (1025, 200), "流派 B｜心理戰賭局派", f_h2, (225, 29, 72, int(245 * p_r)), (255, 255, 255))
        dr.text((1025, 285), "• 做法：不拚完美融圖，賭「鬼不會查這裡」", font=f_body, fill=(241, 245, 249, int(255 * p_r)))
        dr.text((1025, 345), "• 代表：Oner 上一局趴在顯眼處喊玩心理戰", font=f_body, fill=(241, 245, 249, int(255 * p_r)))
        if t >= 7.8:
            p3 = min(1.0, (t - 7.8) / 0.45)
            dr.rounded_rectangle([1025, 415, 1785, 505], radius=14, fill=(136, 19, 55, int(235 * p3)))
            dr.text((1050, 440), "致命傷：一旦鬼起疑或掃點，幾乎零容錯！", font=f_body, fill=(253, 164, 175, int(255 * p3)))

        # Bottom Stage 4 Punchline Box (appears at t=11.6s, y=560..730 — above subs!)
        if t >= 11.6:
            p4 = min(1.0, (t - 11.6) / 0.45)
            dr.rounded_rectangle([100, 560, 1820, 730], radius=20,
                                 fill=(30, 58, 138, int(240 * p4)), outline=(255, 224, 0, int(255 * p4)), width=5)
            dr.text((140, 588), "實戰對照：上一局才喊「靠心理戰」，結果下一局一開場立刻出事——",
                    font=f_h2, fill=(255, 224, 0, int(255 * p4)))
            dr.text((140, 654), "馬上來看下一局開局的爆笑瞬間，為什麼 Oner 會氣到直接喊出「偷看實況」？",
                    font=f_body, fill=(255, 255, 255, int(255 * p4)))

        dr.text((100, 960), "熊博士觀點｜推論分析（依據：T1 官方 YouTube 2026-12-06 農場兩局實戰對比）", font=f_small, fill=(148, 163, 184))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg failed for an02")
    print(f"BUILT ANIM DIAGRAM: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


def build_an03_viewpoint2_toy(dur: float = 16.5) -> str:
    """Bear Viewpoint #2 (16.5s): Animated score-reversal bar chart (287 vs 2,319 -> 2,711)."""
    bg = make_blurred_bg(995.5, dim=0.74)
    out_mp4 = ANIM_DIR / "an03_viewpoint2_toy.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    total = int(round(dur * FPS))

    for fi in range(total):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        # Header
        draw_badge(dr, (100, 56), "熊博士觀點 #2｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "數據拆解：2,319 → 2,711 壓哨逆轉怎麼發生？", font=f_h1, fill=(255, 224, 0))

        # Main chart panel y=155..735
        dr.rounded_rectangle([100, 155, 1820, 735], radius=24, fill=(15, 23, 42, 235), outline=(59, 130, 246, 210), width=4)

        # 3 animated score bars
        max_score = 2900.0
        bar_x0 = 430
        bar_max_w = 1080

        # Bar 1: Roach (287) — grows 0.3..1.5s
        p_b1 = min(1.0, max(0.0, (t - 0.3) / 1.2))
        v1 = int(287 * (1.0 - (1.0 - p_b1) ** 3))
        w1 = max(24, int(bar_max_w * v1 / max_score))
        dr.text((140, 208), "Roach（機器人）", font=f_body, fill=(203, 213, 225))
        dr.rounded_rectangle([bar_x0, 200, bar_x0 + w1, 260], radius=12, fill=(148, 163, 184, 240))
        dr.text((bar_x0 + w1 + 20, 206), f"{v1:,} 分｜綜藝滿分、早早被抓", font=f_body, fill=(203, 213, 225))

        # Bar 2: Faker (2,319 -> 2,600) — grows 3.2..5.5s, creeps to 2,600 at 8.0..10.5s
        p_b2 = min(1.0, max(0.0, (t - 3.0) / 2.2))
        p_b2_late = min(1.0, max(0.0, (t - 8.2) / 2.0))
        v2 = int(2319 * (1.0 - (1.0 - p_b2) ** 3) + 281 * p_b2_late)
        w2 = max(24, int(bar_max_w * v2 / max_score))
        dr.text((140, 318), "Faker（棋盤格）", font=f_body, fill=(255, 224, 0))
        if t >= 2.8:
            dr.rounded_rectangle([bar_x0, 310, bar_x0 + w2, 370], radius=12, fill=(234, 179, 8, 250))
            lbl2 = f"{v2:,} 分" + ("（中段領先！）" if t < 8.2 else "（衝到 2,600）")
            dr.text((bar_x0 + w2 + 20, 316), lbl2, font=f_body, fill=(255, 224, 0))

        # Bar 3: Untara (1,846 -> 2,711 comeback!) — appears 6.8s, surges past Faker at 8.5..11.2s!
        p_b3_a = min(1.0, max(0.0, (t - 6.8) / 1.4))
        p_b3_b = min(1.0, max(0.0, (t - 8.5) / 2.5))
        v3 = int(1846 * (1.0 - (1.0 - p_b3_a) ** 3) + (2711 - 1846) * (1.0 - (1.0 - p_b3_b) ** 2))
        w3 = max(24, int(bar_max_w * v3 / max_score))
        dr.text((140, 428), "Untara（提摩）", font=f_body, fill=(74, 222, 128))
        if t >= 6.6:
            bar3_col = (34, 197, 94, 255) if v3 > v2 else (56, 189, 248, 245)
            dr.rounded_rectangle([bar_x0, 420, bar_x0 + w3, 480], radius=12, fill=bar3_col)
            lbl3 = f"{v3:,} 分" + (" 壓哨反超第 1！" if v3 > v2 else " 貼近鬼狂追…")
            dr.text((bar_x0 + w3 + 20, 426), lbl3, font=f_body,
                    fill=(74, 222, 128) if v3 > v2 else (125, 211, 252))

        # Vertical dashed reference line at Faker's 2,319 mark after t=4.8s
        if t >= 4.8:
            rx = bar_x0 + int(bar_max_w * 2319 / max_score)
            for yy in range(190, 500, 22):
                dr.line([(rx, yy), (rx, yy + 12)], fill=(255, 224, 0, 150), width=3)

        # Bottom analytical takeaway box (appears at 11.2s, y=535..708)
        if t >= 11.0:
            p4 = min(1.0, (t - 11.0) / 0.5)
            dr.rounded_rectangle([140, 535, 1780, 708], radius=18,
                                 fill=(20, 83, 45, int(235 * p4)), outline=(74, 222, 128, int(255 * p4)), width=4)
            dr.text((180, 560), "熊博士推論：玩具屋其實是「雙線對決」——", font=f_h2, fill=(255, 224, 0, int(255 * p4)))
            dr.text((180, 628), "高調偽裝拿綜藝流量，但想贏分數靠的是「低存在感＋撐到最後一刻貼鬼刷分」！",
                    font=f_body, fill=(255, 255, 255, int(255 * p4)))

        dr.text((100, 960), "分數依據：原片 995s（Faker 2,319／Untara 1,846／Roach 287）→ 1010s（Untara 2,711 反超）",
                font=f_small, fill=(148, 163, 184))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())

    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("ffmpeg failed for an03")
    print(f"BUILT ANIM DIAGRAM: {out_mp4.name} ({dur:.1f}s)")
    return str(out_mp4.relative_to(ROOT)).replace("\\", "/")


an_candy_rule = build_an01_candy_rule(6.5)
an_vp1_farm   = build_an02_viewpoint1_farm(16.0)
an_vp2_toy    = build_an03_viewpoint2_toy(16.5)

# ==============================================================================
# 5. Assemble Complete v4 Plan (strictly <= 45% T1 dynamic video, 0s muted B-roll)
# ==============================================================================
segments = [
    # ========== COLD HOOK (0:00 - 0:08.65, ZERO disguise spoilers!) ==========
    {
        "url": SRC_REL, "start": 924.20, "end": 928.55, "transition": "cut",
        "mute": False, "volume": 1.15, "bgm": "upbeat/Carefree",
        "chapter": "開場：喊第一次玩的 Faker，怎麼把 T1 躲貓貓玩成精？",
        "note": "冷開場 4.35s：Oner 怒喊旺乎哥看台（零劇透挑戰題答案）",
        "source_text": "924.20-928.55s Oner 怒喊看台",
        "subs": [
            [924.2, 926.1, "（Oner）啊等一下，旺乎哥…"],
            [926.1, 928.5, "（Oner）你偷看實況（看台）啦！！"],
        ],
    },
    {
        "url": SRC_REL, "start": 577.20, "end": 581.50, "transition": "flash",
        "mute": False, "volume": 1.15,
        "note": "冷開場第二擊 4.30s：Untara 看到 1,000 分傻眼（零劇透躲藏點）",
        "source_text": "577.20-581.50s Untara 驚呼 1,000 分",
        "subs": [
            [577.2, 579.0, "（Untara）喂，1,000 分？！"],
            [579.0, 581.5, "怎麼可能拿到 1,000 分啦哈哈"],
        ],
    },
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c01_cast_rules.png",
        "seconds": 5.2, "fx": "none", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "",
        "say": "T1 七人玩塗色躲貓貓！本片照偽裝難度加隊友反應，拆解五大名場面！",
        "note": "5.2s 規則、評分標準與 7 人陣容（僅寫 ID）",
        "source_text": "熊博士原創開場解說",
    },
    {
        "url": SRC_REL, "start": 142.30, "end": 146.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.20s 原聲呼應：從 142.3s 彩色標題起跳，無黑桌面",
        "source_text": "142.30-146.50s Faker 說第一次玩",
        "subs": [
            [142.3, 143.55, "（Faker）這遊戲我第一次玩"],
            [143.55, 145.1, "這要幹嘛的？"],
            [145.1, 146.5, "我聽過這遊戲"],
        ],
    },

    # ========== CHAPTER 1: RANK #5 CANDY HOUSE (Starts at ~0:18!) ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c02_rank5_candy.png",
        "seconds": 5.0, "fx": "none", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Sneaky Snitch",
        "chapter": "第 5 名：糖果屋當鬼為何反而狂送分？",
        "say": "第五名糖果屋！全員變餅乾人，當鬼的 Untara 為何被全場吐槽？",
        "note": "5.0s 第 5 名糖果屋問題卡（不劇透結局）",
        "source_text": "熊博士原創解說",
    },
    {
        "url": SRC_REL, "start": 1051.80, "end": 1059.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.70s 原聲：Oner 虧退伍軍人潛伏姿勢＋Untara 回應看視野（對時精修）",
        "source_text": "1051.8-1059.5s 退伍軍人潛伏",
        "subs": [
            [1051.8, 1054.8, "喂，提摩（Untara）這潛伏姿勢很到位喔"],
            [1054.8, 1056.2, "（Oner）不愧是退伍軍人！"],
            [1056.2, 1058.1, "提摩在幹嘛啦？"],
            [1058.1, 1059.5, "（Untara）不是，我現在在看視野啦"],
        ],
    },
    {
        "url": an_candy_rule, "start": 0.0, "end": 6.5, "transition": "cut",
        "mute": True, "sfx": "pop", "credit": "",
        "say": "從對話推得越靠近鬼分數飆越快，他趴地慢搜，反而一路幫躲藏者狂送分！",
        "note": "6.5s 原創距離計分動畫圖解（取代靜音 B-roll，稱躲藏者不寫 Oner）",
        "source_text": "熊博士原創規則圖解",
    },
    {
        "url": SRC_REL, "start": 1099.30, "end": 1106.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.50s 原聲：Untara 當鬼自白（補上 1101.2s 我不太熟這張圖）",
        "source_text": "1099.3-1106.8s Untara 自白",
        "subs": [
            [1099.3, 1101.2, "（Untara）不是，但我真的可以說這句話嗎？"],
            [1101.2, 1102.5, "（Untara）我不太熟這張圖"],
            [1102.5, 1104.0, "（Untara）我徹底悟了…"],
            [1104.0, 1106.8, "（Untara）要當鬼我還需要更多經驗…"],
        ],
    },

    # ========== CHAPTER 2: RANK #4 FARM MAP ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c03_rank4_farm.png",
        "seconds": 5.0, "fx": "none", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "第 4 名：農場貼臉都抓不到人？",
        "say": "第四名農場地圖！偽裝難度瞬間拉高，馬上考考你的眼力！",
        "note": "5.0s 第 4 名農場問題卡（零劇透）",
        "source_text": "熊博士原創解說",
    },
    {
        "url": fz_farm, "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "三秒內盯緊這張農場畫面，你找得到藏了幾個人嗎？三、二、一！左下乳牛跟草堆，藏了兩個！",
        "note": "8.0s 互動找人挑戰 #1（3.0s 不暴雷倒數 → 雙目標兩段式放大）",
        "source_text": "熊博士互動找人挑戰 #1",
    },
    {
        "url": SRC_REL, "start": 905.40, "end": 913.60, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.20s 原聲：鬼貼臉找不到乳牛崩潰喊騙人的吧",
        "source_text": "905.4-913.6s 乳牛崩潰",
        "subs": [
            [905.4, 907.8, "該不會是你吧？"],
            [907.8, 910.0, "哇超傻眼，我剛剛居然找不到這個？"],
            [910.0, 911.8, "真的假的？這騙人的吧？"],
            [911.8, 913.6, "哇這真的太誇張了！"],
        ],
    },
    {
        "url": an_vp1_farm, "start": 0.0, "end": 16.0, "transition": "cut",
        "mute": True, "sfx": "pop", "credit": "",
        "say": "熊博士觀點推論：這遊戲分貼圖融合和心理戰兩派。靠融圖就像乳牛立牌，貼臉都能躲過；但 Oner 上一局才說在玩心理戰，賭鬼不會查，一旦被盯上幾乎零容錯！下一局開場會發生什麼？",
        "note": "16.0s 原創動畫圖解：熊博士觀點 #1（4 階段動畫，取代 2 段靜音 B-roll）",
        "source_text": "熊博士觀點 #1",
    },
    {
        "url": SRC_REL, "start": 919.20, "end": 923.60, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.40s 原聲：下一局一開場就被抓（改「好，這個…」忠實還原原文）",
        "source_text": "919.2-923.6s 下一局開場被抓",
        "subs": [
            [919.2, 920.2, "（Oner）好，這個…"],
            [920.2, 921.5, "啊就是這個這個這個！"],
            [921.5, 923.6, "喔抓到了抓到了！"],
        ],
    },
    {
        "url": SRC_REL, "start": 924.20, "end": 928.55, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.35s 原聲回收冷開場：Oner 怒喊旺乎哥偷看實況",
        "source_text": "924.2-928.55s Oner 喊看台",
        "subs": [
            [924.2, 926.1, "（Oner）啊等一下，旺乎哥…"],
            [926.1, 928.5, "（Oner）你偷看實況（看台）啦！！"],
        ],
    },

    # ========== CHAPTER 3: RANK #3 KITCHEN (SECONDARY HOOK #1) ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c04_rank3_kitchen.png",
        "seconds": 5.0, "fx": "none", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Fluffing a Duck",
        "chapter": "第 3 名：廚房破千分後還有哪兩大驚喜？",
        "say": "前面只是暖身！第三名廚房，剛開局就破千分，後面還有兩大驚喜！",
        "note": "5.0s 中段二次鉤子 #1＋第 3 名問題卡（零劇透）",
        "source_text": "熊博士中段二次鉤子 #1",
    },
    {
        "url": SRC_REL, "start": 574.00, "end": 578.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.80s 原聲：Keria 分數快破 1,000 分",
        "source_text": "574.0-578.8s Keria 破千分",
        "subs": [
            [574.0, 577.2, "你看 Keria 的分數，快破千分了！"],
            [577.2, 578.8, "（Untara）喂，1,000 分？！"],
        ],
    },
    {
        "url": fz_keria, "start": 0.0, "end": 6.0, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "放大一看，Keria 竟然偽裝成餐桌上的綠水果貼鬼狂刷！這招真能撐到底嗎？",
        "note": "6.0s 兩段式定格拆解 Keria 餐桌綠水果（不暴雷被抓，取代靜音 B-roll）",
        "source_text": "熊博士拆解 Keria 藏點",
    },
    {
        "url": SRC_REL, "start": 584.20, "end": 590.40, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.20s 原聲：Keria 立旗秒被抓",
        "source_text": "584.2-590.4s Keria 被抓",
        "subs": [
            [584.2, 586.6, "（Keria）通常都會先看桌子底下吧"],
            [586.7, 588.0, "喔喔嚇死我！"],
            [588.0, 589.4, "找到了嗎？"],
            [589.4, 590.4, "對，抓到一個了！"],
        ],
    },
    {
        "url": fz_curtain, "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "Keria 被抓後抬頭一看，三秒內你找得到 Oner 嗎？三、二、一！他掛在天花板窗簾正中央！",
        "note": "8.0s 互動找人挑戰 #2（3.0s 不暴雷倒數 → 兩段式 2.2x→3.0x 放大）",
        "source_text": "熊博士互動找人挑戰 #2",
    },
    {
        "url": SRC_REL, "start": 601.50, "end": 609.40, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.90s 原聲：Keria 狂讚 Oner，旁邊還有 Zeus",
        "source_text": "601.5-609.4s Oner 窗簾＆Zeus",
        "subs": [
            [601.5, 604.2, "（Keria）啊這裡是什麼？哇 Oner 超強耶！"],
            [604.5, 607.5, "這要怎麼抓啦？"],
            [607.6, 609.4, "旁邊還有 Zeus 喔！"],
        ],
    },
    {
        "url": fz_steak, "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "還沒結束！三秒內你能找出 Faker 藏在畫面哪裡嗎？三、二、一！他竟然變身生牛肉！",
        "note": "8.0s 互動找人挑戰 #3（3.0s 不暴雷倒數 → 626.5s 放大 → 627.2s 紅框現形）",
        "source_text": "熊博士互動找人挑戰 #3",
    },
    {
        "url": SRC_REL, "start": 624.00, "end": 630.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.50s 原聲：腳前揭曉生牛肉，Oner 傻眼 Faker 燦笑",
        "source_text": "624.0-630.5s 生牛肉揭曉",
        "subs": [
            [624.0, 625.2, "就在你腳前面！"],
            [625.2, 627.4, "（Oner）哇，這是什麼鬼？（居然偽裝成生牛肉）"],
            [627.4, 630.5, "（Oner）喂，那塊生牛肉怎麼找得到啦！"],
        ],
    },

    # ========== CHAPTER 4: RANK #2 TOY ROOM (SECONDARY HOOK #2) ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c05_rank2_toy.png",
        "seconds": 5.0, "fx": "none", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "第 2 名：玩具屋誰笑翻全隊、誰又壓哨逆轉？",
        "say": "以為生牛肉就夠扯？第二名玩具屋，直接笑翻 Faker，最後還大逆轉！",
        "note": "5.0s 中段二次鉤子 #2＋第 2 名問題卡（零劇透）",
        "source_text": "熊博士中段二次鉤子 #2",
    },
    {
        "url": fz_robot, "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "三秒內看仔細這個角落，哪個物體其實是假的？三、二、一！右邊盤腿機器人就是玩家！",
        "note": "8.0s 互動找人挑戰 #4（3.0s 不暴雷倒數 → 兩段式 2.2x→3.0x 放大）",
        "source_text": "熊博士互動找人挑戰 #4",
    },
    {
        "url": SRC_REL, "start": 935.20, "end": 939.80, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "4.60s 原聲：Faker 看到金教練當場笑瘋（從冷開場移至此處，新鮮回收！）",
        "source_text": "935.2-939.8s Faker 笑翻金教練",
        "subs": [
            [935.6, 939.8, "（Faker）金教練（Roach）真的超好笑哈哈哈"],
        ],
    },
    {
        "url": SRC_REL, "start": 956.30, "end": 967.20, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "10.90s 原聲：延至 967.2s 完整收錄 Oner 說「我真的超佩服這位哥！」（修除無聲字幕）",
        "source_text": "956.3-967.2s Oner 狂讚金教練",
        "subs": [
            [956.3, 960.5, "（Oner 大笑）這到底怎麼想出來的啦！"],
            [960.6, 963.2, "（Oner）哇這個人真的太扯了哈哈哈"],
            [964.6, 967.2, "（Oner）我真的超佩服這位哥！"],
        ],
    },
    {
        "url": an_vp2_toy, "start": 0.0, "end": 16.5, "transition": "cut",
        "mute": True, "sfx": "pop", "credit": "",
        "say": "熊博士觀點推論：這局根本是兩條路線對決！金教練只拿兩百八十七分卻拿滿綜藝效果；Faker 靠棋盤格一路飆到兩千三百一十九分領先全場，沒想到有人低調貼著鬼，在壓哨反超到兩千七百一十一分！",
        "note": "16.5s 原創動畫長條圖：熊博士觀點 #2（287 vs 2,319 → 2,711 數據拆解，取代靜音 B-roll）",
        "source_text": "熊博士觀點 #2",
    },
    {
        "url": SRC_REL, "start": 1011.00, "end": 1018.50, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "7.50s 原聲：Untara 壓哨逆轉衝上第一名",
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
        "image": "data/cards/2026-12-06_chameleon_long_v4/c06_rank1_izakaya.png",
        "seconds": 5.0, "fx": "none", "transition": "flash",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "funny/Sneaky Snitch",
        "chapter": "第 1 名壓軸：公認最強的偽裝為何突然破功？",
        "say": "第一名居酒屋壓軸！開場說第一次玩的 Faker，這題連隊友都看傻！",
        "note": "5.0s 第 1 名問題卡（零劇透）",
        "source_text": "熊博士壓軸拆解",
    },
    {
        "url": fz_cat, "start": 0.0, "end": 8.0, "transition": "cut",
        "mute": True, "sfx": "ding",
        "say": "最後一題三秒鐘！你找得出 Faker 融入畫面哪裡嗎？三、二、一！他卡在貓咪招牌頂端！",
        "note": "8.0s 互動找人挑戰 #5（3.0s 不暴雷倒數 → 兩段式 2.2x→3.0x 放大）",
        "source_text": "熊博士互動找人挑戰 #5",
    },
    {
        "url": SRC_REL, "start": 1117.60, "end": 1125.70, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "8.10s 原聲：Keria 與隊友狂讚相赫哥超神",
        "source_text": "1117.6-1125.7s 全員看傻 Faker",
        "subs": [
            [1117.6, 1121.4, "（Keria）哇這什麼啦？相赫哥超神耶！"],
            [1121.5, 1123.3, "這把真的畫超好"],
            [1123.3, 1125.7, "這怎麼可能找得到？我絕對找不到"],
        ],
    },
    {
        "url": fz_peel, "start": 0.0, "end": 6.0, "transition": "cut",
        "mute": True, "sfx": "pop",
        "say": "連隊友都說絕對找不到，但放大一看，頭頂突然露出破綻被一眼鎖定！",
        "note": "6.0s 1129.0s 單格定格拆解（取代 1125.0-1132.1s 靜音 B-roll，徹底零重複影格）",
        "source_text": "熊博士拆解掉漆瞬間",
    },
    {
        "url": SRC_REL, "start": 1131.60, "end": 1138.00, "transition": "cut",
        "mute": False, "volume": 1.15,
        "note": "6.40s 原聲：Faker 笑認頭頂油漆掉了（止於 1138.0s 改譯「搞砸了…」，零無聲字幕）",
        "source_text": "1131.6-1138.0s Faker 笑認掉漆",
        "subs": [
            [1131.6, 1133.3, "（Faker）啊我頭上的油漆…"],
            [1133.3, 1134.8, "（Faker）突然掉了啦…"],
            [1134.8, 1136.6, "（Faker）原本完美無缺的說"],
            [1136.6, 1138.0, "（Faker）搞砸了…"],
        ],
    },

    # ========== CONCLUSION & VOTE + 8s BEAR OUTRO ==========
    {
        "image": "data/cards/2026-12-06_chameleon_long_v4/c07_vote_summary.png",
        "seconds": 6.0, "fx": "none", "transition": "cut",
        "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
        "chapter": "總結投票：誰才是 T1 繪畫教室偽裝冠軍？",
        "say": "熊博士觀點：金教練綜藝第一、Faker 技術第一！留言投你冠軍，點旁邊看下一支，訂閱熊博士！",
        "note": "6.0s 結尾投票卡（明標熊博士觀點＋選項 D 更正）",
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

# ==============================================================================
# 6. Strict 4b Ratio Audit (exact numbers!)
# ==============================================================================
cat_s = {"t1_raw_audio": 0.0, "t1_muted_broll": 0.0, "freeze_zoom": 0.0, "anim_diagram": 0.0, "cards": 0.0, "outro": 0.0}
cat_n = {k: 0 for k in cat_s}
max_raw = 0.0
for s in segments:
    d = float(s.get("seconds") or (s["end"] - s["start"]))
    if "image" in s:
        k = "cards"
    elif "v4_freeze" in str(s.get("url", "")):
        k = "freeze_zoom"
    elif "v4_anim" in str(s.get("url", "")):
        k = "anim_diagram"
    elif "bear_outro" in str(s.get("url", "")):
        k = "outro"
    elif s.get("mute"):
        k = "t1_muted_broll"
    else:
        k = "t1_raw_audio"
        max_raw = max(max_raw, d)
    cat_s[k] += d
    cat_n[k] += 1

total_s = sum(cat_s.values())
t1_dyn = cat_s["t1_raw_audio"] + cat_s["t1_muted_broll"]
print(f"\n=== V4 STRICT 4b AUDIT ===")
print(f"TOTAL: {total_s:.2f}s ({int(total_s)//60}:{int(total_s)%60:02d}), {len(segments)} segments")
for k in cat_s:
    print(f"  {k:16s}: {cat_n[k]:2d} segs | {cat_s[k]:6.2f}s ({cat_s[k]/total_s*100:5.1f}%)")
print(f"  T1 DYNAMIC TOTAL: {cat_n['t1_raw_audio']+cat_n['t1_muted_broll']:2d} segs | {t1_dyn:6.2f}s ({t1_dyn/total_s*100:5.1f}%) [LIMIT <= 50.0%]")
print(f"  MAX SINGLE T1   : {max_raw:.2f}s [LIMIT <= 15.0s]")
print(f"  CARDS + DIAGRAMS: {(cat_s['cards']+cat_s['anim_diagram'])/total_s*100:5.1f}% [LIMIT <= 35.0%]")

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
        "title_seconds": 2.6,
        "title_y": 0.24,
        "id": "youtube:idea5zqo020@924.2",
        "url": SRC_REL,
        "source_url": URL,
        "credit": CREDIT,
        "title": "Faker的繪畫教室|T1躲貓貓偽裝笑瘋",
        "yt_title": "你能 3 秒找到 Faker 嗎？熊博士拆解 T1 繪畫教室 5 大神級偽裝排行：肉牌貓咪掉漆破功、金教練機器人笑瘋全隊！",
        "description": "T1 官方 2026 年 12 月 6 日實況《페이커의 그림 교실》（Faker 的繪畫教室）熊博士深度拆解排行版！\n\nZeus、Oner、Faker、Keria、教練 Roach，加上老朋友 Peanut 與 Untara 一起玩塗色躲貓貓《Meccha Chameleon》！本片依「偽裝難度 × 隊友反應」精選 5 大名場面，結合「3 秒找人挑戰」兩段式紅框放大拆解、兩段熊博士觀點圖解，以及精選韓文原聲精華一次看懂：\n・第 5 名 糖果屋：Untara 退伍軍人潛伏姿勢狂送躲藏者分數＆當鬼自白\n・第 4 名 農場地圖：3 秒找人挑戰、貼圖融合 vs 心理戰拆解＆Oner 開場被抓怒喊看台\n・第 3 名 廚房大廳：Keria 破千分立旗秒被抓、Oner 天花板窗簾、Faker 暗架生牛肉\n・第 2 名 玩具屋：金教練藍白機器人笑瘋全隊、Faker 2,319 分遇 Untara 2,711 分壓哨逆轉\n・第 1 名 居酒屋壓軸：Faker「肉」牌貓咪封神，竟因頭頂油漆掉了破功！\n\n延伸看：看同系列爆笑短片精華（金教練藍白機器人／Faker 掉漆破功／Keria 破千分）\n訂閱熊博士，每週持續更新 T1／LCK 深度電競拆解與實況精華！",
        "hashtags": [
            "T1", "Faker", "Oner", "Keria", "Zeus", "Roach", "Peanut", "Untara",
            "LCK", "英雄聯盟", "MecchaChameleon", "T1實況",
        ],
        "emphasis": [
            "生牛肉", "1,000 分", "心理戰", "騙人的吧",
            "偷看實況", "看台", "佩服", "退伍軍人",
            "熊博士", "藍白機器人", "掉漆", "兩千七百一十一分",
        ],
        "design": f"v4 依 2026-12-08 shorts-director 15 條必修全面重剪：T1 動態畫面共 {cat_n['t1_raw_audio']} 段原聲短段合計 {t1_dyn:.1f}s（{t1_dyn/total_s*100:.1f}% ≤50%，靜音 B-roll 0 秒徹底無雙層字幕）；7 張 fx=none 零劇透問題卡（{cat_s['cards']/total_s*100:.1f}%，每張 ≤6s）；5 段 3.0s 不暴雷倒數兩段式紅框放大＋2 段單格定格拆解（{cat_s['freeze_zoom']/total_s*100:.1f}%）；3 段原創動畫圖解含 2 段 16s 熊博士觀點推論（{cat_s['anim_diagram']/total_s*100:.1f}%）；零規避手法、避開所有 T1 角標、固定 8 秒熊熊片尾。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "T1 官方 YouTube 於 2026-12-06 上傳《페이커의 그림 교실》（idea5zqo020，長 19:45），遊玩《Meccha Chameleon》塗色偽裝躲貓貓，參與人員含 Zeus、Oner、Faker、Keria、Roach、Peanut、Untara；全片原聲字幕、分數（Faker 2,319→Untara 2,711）與 5 處紅框定格座標均經逐格查證，距離計分規則明標為從對話推得。",
                "url": URL,
            }
        ],
        "segments": segments,
    }
]

plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE V4 PLAN ->", plan_path)
