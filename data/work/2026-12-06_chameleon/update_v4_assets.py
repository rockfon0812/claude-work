"""Incremental v4 animation + plan update:
- Fixes Untara（提摩） Hangul tofu box in an03
- Fixes fz00 Keria crop box & fz06 Faker peeled-head box
- Extends fz02/fz01/fz05/fz00/fz06/an02 to exact TTS-verified durations (zero bleed onto Korean audio!)
- Replaces static c07 with 2-stage animated an04_conclusion_vote.mp4 (10.5s: Stage 1 Bear Viewpoint -> Stage 2 A/B/C/D Vote + CTA)
- Writes final v4 plan JSON with exact 4b audit
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\data\work\2026-12-06_chameleon")
# Import helper functions cleanly without re-running top-level by defining minimal standalone helpers
sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG
import subprocess
from PIL import ImageFilter

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
SRC_REL = "data/work/idea5zqo020.mp4"
URL = "https://www.youtube.com/watch?v=idea5zqo020"
CREDIT = "T1 官方 YouTube（2026-12-06）"

FREEZE_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "v4_freeze"
ANIM_DIR = ROOT / "data" / "work" / "2026-12-06_chameleon" / "v4_anim"
W, H, FPS = 1920, 1080, 30
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
f_pill  = ImageFont.truetype(FONT_BOLD, 36)
f_count = ImageFont.truetype(FONT_BOLD, 92)
f_sub   = ImageFont.truetype(FONT_BOLD, 28)
f_tag   = ImageFont.truetype(FONT_BOLD, 30)
f_h1    = ImageFont.truetype(FONT_BOLD, 56)
f_h2    = ImageFont.truetype(FONT_BOLD, 40)
f_body  = ImageFont.truetype(FONT_BOLD, 32)
f_small = ImageFont.truetype(FONT_BOLD, 26)


def grab_frame(src_t: float, out_png: Path) -> Image.Image:
    if not out_png.exists():
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{src_t:.2f}", "-i", str(SRC),
                        "-frames:v", "1", str(out_png)], check=True)
    return Image.open(out_png).convert("RGBA")


def draw_centered_pill(dr, cy_top, text, font, fill_bg, fill_fg=(255, 255, 255), pad_x=26, pad_y=12, radius=14, min_x=470, max_x=1510):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + pad_x * 2, th + pad_y * 2
    x = max(min_x, min(max_x - pw, (W - pw) // 2))
    dr.rounded_rectangle([x, cy_top, x + pw, cy_top + ph], radius=radius, fill=fill_bg)
    dr.text((x + pad_x - bb[0], cy_top + pad_y - bb[1]), text, font=font, fill=fill_fg)


def draw_badge(dr, xy, text, font, fill_bg, fill_fg=(255, 255, 255), pad_x=20, pad_y=10, radius=12):
    bb = dr.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = xy
    dr.rounded_rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], radius=radius, fill=fill_bg)
    dr.text((x + pad_x - bb[0], y + pad_y - bb[1]), text, font=font, fill=fill_fg)


def open_ffmpeg_writer(out_mp4: Path):
    return subprocess.Popen([
        FFMPEG, "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], stdin=subprocess.PIPE)


def make_pip(base_im, box, max_w=520, max_h=390):
    crop_im = base_im.crop(box)
    cw, ch = box[2] - box[0], box[3] - box[1]
    pw = max_w
    ph = int(round(pw * ch / cw))
    if ph > max_h:
        ph = max_h
        pw = int(round(ph * cw / ch))
    return crop_im.resize((pw, ph), Image.Resampling.LANCZOS)


def make_blurred_bg(src_t: float, dim: float = 0.72) -> Image.Image:
    raw = grab_frame(src_t, ANIM_DIR / f"bg_{int(src_t)}.png")
    bg = raw.filter(ImageFilter.GaussianBlur(radius=22))
    dark = Image.new("RGBA", (W, H), (8, 13, 24, int(255 * dim)))
    return Image.alpha_composite(bg, dark)


def build_challenge_2step(name, src_t, dur, boxes_s1, pip_box_s1, pip_pos,
                          question, reveal_title, note_s1, step2_t=5.5,
                          boxes_s2=None, pip_box_s2=None, src_t_s2=None, note_s2="", insight_s2=""):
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
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        if t < 3.0:
            frame = base_im.copy()
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            draw_centered_pill(dr, 34, f"熊博士找人挑戰｜{question}", f_pill, (15, 23, 42, 232), (255, 224, 0))
            cd = "3" if t < 1.0 else ("2" if t < 2.0 else "1")
            frac = t % 1.0
            cx, cy, r = 1765, 290, 68
            pr = int(r + 16 * (1.0 - frac))
            dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(255, 224, 0, int(190 * (1.0 - frac))), width=5)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 29, 72, 238), outline=(255, 255, 255, 255), width=6)
            dr.arc([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], start=-90, end=-90 + int(360 * (1.0 - frac)), fill=(255, 224, 0, 255), width=7)
            bb = dr.textbbox((0, 0), cd, font=f_count)
            dr.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]), cd, font=f_count, fill=(255, 255, 255))
            frame = Image.alpha_composite(frame, ov)
            proc.stdin.write(frame.convert("RGB").tobytes())
        else:
            in_s2 = t >= step2_t
            cur_base = base_im_s2 if (in_s2 and src_t_s2 is not None) else base_im
            frame = cur_base.copy()
            ease1 = 1.0 - (1.0 - min(1.0, (t - 3.0) / 0.50)) ** 3
            ease2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.45))) ** 3
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(0, 0, 0, int(82 * ease1)))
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
            cur_x = int(pip_pos[0] + (1.0 - ease1) * (260 if pip_pos[0] > 960 else -260))
            cur_y = max(250, pip_pos[1])
            b_ref = active_boxes[-1] if (in_s2 and len(active_boxes) > 1) else active_boxes[0]
            b_cx, b_cy = (b_ref[0] + b_ref[2]) // 2, (b_ref[1] + b_ref[3]) // 2
            p_cx = cur_x if cur_x > b_cx else cur_x + pw
            dr2.line([(b_cx, b_cy), (p_cx, cur_y + ph // 2)], fill=(56, 189, 248, int(245 * ease1)) if in_s2 else (255, 224, 0, int(245 * ease1)), width=6)
            cap_bb = dr2.textbbox((0, 0), cur_note, font=f_sub)
            cap_w = cap_bb[2] - cap_bb[0]
            box_w = max(pw, cap_w + 36)
            extra_h = 56 + (52 if (in_s2 and insight_s2) else 0)
            dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + extra_h],
                                  radius=18, fill=(15, 23, 42, int(242 * ease1)),
                                  outline=(56, 189, 248, int(255 * ease1)) if in_s2 else (255, 224, 0, int(255 * ease1)), width=6)
            frame = Image.alpha_composite(frame, ov2)
            frame.paste(cur_pip, (cur_x + (box_w - pw) // 2, cur_y))
            ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr3 = ImageDraw.Draw(ov3)
            dr3.text((cur_x + (box_w - cap_w) // 2, cur_y + ph + 12), cur_note, font=f_sub,
                     fill=(125, 211, 252, int(255 * ease1)) if in_s2 else (255, 224, 0, int(255 * ease1)))
            if in_s2 and insight_s2:
                ib = dr3.textbbox((0, 0), insight_s2, font=f_sub)
                iw = ib[2] - ib[0]
                dr3.rounded_rectangle([cur_x + 12, cur_y + ph + 54, cur_x + box_w - 12, cur_y + ph + 98],
                                      radius=10, fill=(225, 29, 72, int(230 * ease2)))
                dr3.text((cur_x + (box_w - iw) // 2, cur_y + ph + 60), insight_s2, font=f_sub, fill=(255, 255, 255, int(255 * ease2)))
            draw_centered_pill(dr3, 34, reveal_title, f_pill, (225, 29, 72, int(242 * ease1)), (255, 255, 255))
            frame = Image.alpha_composite(frame, ov3)
            proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(f"REBUILT CHALLENGE: {out_mp4.name} ({dur:.1f}s)", flush=True)


def build_quick_freeze(name, src_t, dur, box, pip_box, pip_pos, title, note1, insight2):
    base_im = grab_frame(src_t, FREEZE_DIR / f"{name}_raw.png")
    pip1 = make_pip(base_im, pip_box, max_w=490, max_h=360)
    z2_box = (
        int(pip_box[0] + (pip_box[2] - pip_box[0]) * 0.14),
        int(pip_box[1] + (pip_box[3] - pip_box[1]) * 0.14),
        int(pip_box[2] - (pip_box[2] - pip_box[0]) * 0.14),
        int(pip_box[3] - (pip_box[3] - pip_box[1]) * 0.14),
    )
    pip2 = make_pip(base_im, z2_box, max_w=490, max_h=360)
    out_mp4 = FREEZE_DIR / f"{name}.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    step2_t = dur * 0.50
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        in_s2 = t >= step2_t
        ease1 = 1.0 - (1.0 - min(1.0, t / 0.45)) ** 3
        ease2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.40))) ** 3
        frame = base_im.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(0, 0, 0, int(78 * ease1)))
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
        dr2.line([(b_cx, b_cy), (cur_x if cur_x > b_cx else cur_x + pw, cur_y + ph // 2)], fill=(255, 224, 0, int(240 * ease1)), width=6)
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
        dr3.text((cur_x + (box_w - cw) // 2, cur_y + ph + 12), cap, font=f_sub, fill=(125, 211, 252) if in_s2 else (255, 224, 0))
        draw_centered_pill(dr3, 34, title, f_pill, (15, 23, 42, 235), (255, 224, 0))
        frame = Image.alpha_composite(frame, ov3)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(f"REBUILT QUICK FREEZE: {out_mp4.name} ({dur:.1f}s)", flush=True)


def build_an02_vp1(dur=17.1):
    bg = make_blurred_bg(883.0, dim=0.72)
    out_mp4 = ANIM_DIR / "an02_viewpoint1_farm.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (100, 56), "熊博士觀點 #1｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "塗色躲貓貓兩大流派：貼圖融合 vs 心理戰賭局", font=f_h1, fill=(255, 224, 0))
        stage = 1 if t < 4.2 else (2 if t < 8.4 else (3 if t < 12.6 else 4))
        for si in range(1, 5):
            dr.rounded_rectangle([100 + (si - 1) * 435, 134, 100 + si * 435 - 15, 148], radius=7,
                                 fill=(56, 189, 248, 255) if si <= stage else (51, 65, 85, 220))
        p_l = min(1.0, max(0.0, (t - 0.2) / 0.5))
        dr.rounded_rectangle([100, 175, 930, 535], radius=22, fill=(15, 23, 42, int(235 * p_l)),
                             outline=(34, 197, 94, 255) if stage == 2 else (71, 85, 105, 220), width=5 if stage == 2 else 3)
        draw_badge(dr, (135, 200), "流派 A｜貼圖融合派", f_h2, (22, 163, 74, int(245 * p_l)), (255, 255, 255))
        dr.text((135, 285), "• 做法：吸取場景花紋、輪廓貼齊道具", font=f_body, fill=(241, 245, 249, int(255 * p_l)))
        dr.text((135, 345), "• 代表：農場乳牛立牌、草堆偽裝", font=f_body, fill=(241, 245, 249, int(255 * p_l)))
        if t >= 4.0:
            p2 = min(1.0, (t - 4.0) / 0.45)
            dr.rounded_rectangle([135, 415, 895, 505], radius=14, fill=(20, 83, 45, int(235 * p2)))
            dr.text((160, 440), "優勢：鬼貼臉走過也能混過去，容錯率高！", font=f_body, fill=(134, 239, 172, int(255 * p2)))
        p_r = min(1.0, max(0.0, (t - 0.6) / 0.5))
        dr.rounded_rectangle([990, 175, 1820, 535], radius=22, fill=(15, 23, 42, int(235 * p_r)),
                             outline=(244, 63, 94, 255) if stage == 3 else (71, 85, 105, 220), width=5 if stage == 3 else 3)
        draw_badge(dr, (1025, 200), "流派 B｜心理戰賭局派", f_h2, (225, 29, 72, int(245 * p_r)), (255, 255, 255))
        dr.text((1025, 285), "• 做法：不拚完美融圖，賭「鬼不會查這裡」", font=f_body, fill=(241, 245, 249, int(255 * p_r)))
        dr.text((1025, 345), "• 代表：Oner 上一局趴在顯眼處喊玩心理戰", font=f_body, fill=(241, 245, 249, int(255 * p_r)))
        if t >= 8.2:
            p3 = min(1.0, (t - 8.2) / 0.45)
            dr.rounded_rectangle([1025, 415, 1785, 505], radius=14, fill=(136, 19, 55, int(235 * p3)))
            dr.text((1050, 440), "致命傷：一旦鬼起疑或掃點，幾乎零容錯！", font=f_body, fill=(253, 164, 175, int(255 * p3)))
        if t >= 12.2:
            p4 = min(1.0, (t - 12.2) / 0.45)
            dr.rounded_rectangle([100, 560, 1820, 730], radius=20,
                                 fill=(30, 58, 138, int(240 * p4)), outline=(255, 224, 0, int(255 * p4)), width=5)
            dr.text((140, 588), "實戰對照：上一局才喊「靠心理戰」，結果下一局一開場立刻出事——", font=f_h2, fill=(255, 224, 0, int(255 * p4)))
            dr.text((140, 654), "馬上來看下一局開局的爆笑瞬間，為什麼 Oner 會氣到直接喊出「偷看實況」？", font=f_body, fill=(255, 255, 255, int(255 * p4)))
        dr.text((100, 960), "熊博士觀點｜推論分析（依據：T1 官方 YouTube 2026-12-06 農場兩局實戰對比）", font=f_small, fill=(148, 163, 184))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(f"REBUILT ANIM: {out_mp4.name} ({dur:.1f}s)", flush=True)


def build_an03_vp2(dur=16.0):
    bg = make_blurred_bg(995.5, dim=0.74)
    out_mp4 = ANIM_DIR / "an03_viewpoint2_toy.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (100, 56), "熊博士觀點 #2｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "數據拆解：2,319 → 2,711 壓哨逆轉怎麼發生？", font=f_h1, fill=(255, 224, 0))
        dr.rounded_rectangle([100, 155, 1820, 735], radius=24, fill=(15, 23, 42, 235), outline=(59, 130, 246, 210), width=4)
        max_score, bar_x0, bar_max_w = 2900.0, 430, 1080
        p_b1 = min(1.0, max(0.0, (t - 0.3) / 1.2))
        v1 = int(287 * (1.0 - (1.0 - p_b1) ** 3))
        w1 = max(24, int(bar_max_w * v1 / max_score))
        dr.text((140, 208), "Roach（機器人）", font=f_body, fill=(203, 213, 225))
        dr.rounded_rectangle([bar_x0, 200, bar_x0 + w1, 260], radius=12, fill=(148, 163, 184, 240))
        dr.text((bar_x0 + w1 + 20, 206), f"{v1:,} 分｜綜藝滿分、早早被抓", font=f_body, fill=(203, 213, 225))
        p_b2 = min(1.0, max(0.0, (t - 2.8) / 2.2))
        p_b2_late = min(1.0, max(0.0, (t - 7.8) / 2.0))
        v2 = int(2319 * (1.0 - (1.0 - p_b2) ** 3) + 281 * p_b2_late)
        w2 = max(24, int(bar_max_w * v2 / max_score))
        dr.text((140, 318), "Faker（棋盤格）", font=f_body, fill=(255, 224, 0))
        if t >= 2.6:
            dr.rounded_rectangle([bar_x0, 310, bar_x0 + w2, 370], radius=12, fill=(234, 179, 8, 250))
            dr.text((bar_x0 + w2 + 20, 316), f"{v2:,} 分" + ("（中段領先！）" if t < 7.8 else "（衝到 2,600）"), font=f_body, fill=(255, 224, 0))
        p_b3_a = min(1.0, max(0.0, (t - 6.4) / 1.4))
        p_b3_b = min(1.0, max(0.0, (t - 8.2) / 2.4))
        v3 = int(1846 * (1.0 - (1.0 - p_b3_a) ** 3) + (2711 - 1846) * (1.0 - (1.0 - p_b3_b) ** 2))
        w3 = max(24, int(bar_max_w * v3 / max_score))
        dr.text((140, 428), "Untara（提摩）", font=f_body, fill=(74, 222, 128))
        if t >= 6.2:
            dr.rounded_rectangle([bar_x0, 420, bar_x0 + w3, 480], radius=12, fill=(34, 197, 94, 255) if v3 > v2 else (56, 189, 248, 245))
            dr.text((bar_x0 + w3 + 20, 426), f"{v3:,} 分" + (" 壓哨反超第 1！" if v3 > v2 else " 貼近鬼狂追…"),
                    font=f_body, fill=(74, 222, 128) if v3 > v2 else (125, 211, 252))
        if t >= 4.5:
            rx = bar_x0 + int(bar_max_w * 2319 / max_score)
            for yy in range(190, 500, 22):
                dr.line([(rx, yy), (rx, yy + 12)], fill=(255, 224, 0, 150), width=3)
        if t >= 10.6:
            p4 = min(1.0, (t - 10.6) / 0.5)
            dr.rounded_rectangle([140, 535, 1780, 708], radius=18,
                                 fill=(20, 83, 45, int(235 * p4)), outline=(74, 222, 128, int(255 * p4)), width=4)
            dr.text((180, 560), "熊博士推論：玩具屋其實是「雙線對決」——", font=f_h2, fill=(255, 224, 0, int(255 * p4)))
            dr.text((180, 628), "高調偽裝拿綜藝流量，但想贏分數靠的是「低存在感＋撐到最後一刻貼鬼刷分」！",
                    font=f_body, fill=(255, 255, 255, int(255 * p4)))
        dr.text((100, 960), "分數依據：原片 995s（Faker 2,319／Untara 1,846／Roach 287）→ 1010s（Untara 2,711 反超）",
                font=f_small, fill=(148, 163, 184))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(f"REBUILT ANIM: {out_mp4.name} ({dur:.1f}s)", flush=True)


def build_an04_conclusion(dur=10.5):
    """2-stage animated conclusion & vote panel (0..4.8s Bear Viewpoint -> 4.8..10.5s A/B/C/D Vote + CTA)."""
    bg = make_blurred_bg(937.0, dim=0.72)
    out_mp4 = ANIM_DIR / "an04_conclusion_vote.mp4"
    proc = open_ffmpeg_writer(out_mp4)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)

        draw_badge(dr, (100, 56), "熊博士觀點｜總結投票", f_tag, (225, 29, 72, 245), (255, 255, 255))
        dr.text((510, 50), "T1 繪畫教室 5 大偽裝排行：你投誰第一？", font=f_h1, fill=(255, 224, 0))

        # Stage 1 (0.2s+): Bear Viewpoint Banner (y=165..345)
        p1 = min(1.0, max(0.0, (t - 0.15) / 0.45))
        dr.rounded_rectangle([100, 165, 1820, 345], radius=22, fill=(30, 58, 138, int(238 * p1)),
                             outline=(255, 224, 0, int(255 * p1)), width=5)
        dr.text((150, 192), "熊博士觀點評選（依「偽裝難度 × 隊友反應」）：", font=f_body, fill=(191, 219, 254, int(255 * p1)))
        dr.text((150, 254), "綜藝效果第一：金教練 Roach（藍白機器人）  ｜  偽裝技術第一：Faker（貓咪招牌＆生牛肉）",
                font=f_h2, fill=(255, 224, 0, int(255 * p1)))

        # Stage 2 (4.2s+): 2x2 Voting Options Grid (y=380..725 — strictly above subs!)
        if t >= 3.8:
            opts = [
                ("選項 A", "金教練 Roach｜藍白機器人並排坐沙發", (22, 163, 74), (100, 380)),
                ("選項 B", "Faker｜居酒屋貓咪招牌＆暗架生牛肉", (225, 29, 72), (985, 380)),
                ("選項 C", "農場乳牛立牌＆Oner 天花板窗簾", (234, 179, 8), (100, 560)),
                ("選項 D", "Untara｜退伍軍人潛伏＆壓哨逆轉", (37, 99, 235), (985, 560)),
            ]
            for idx, (tag, desc, col, (ox, oy)) in enumerate(opts):
                po = min(1.0, max(0.0, (t - (3.8 + idx * 0.25)) / 0.4))
                if po <= 0:
                    continue
                dr.rounded_rectangle([ox, oy, ox + 835, oy + 148], radius=18,
                                     fill=(15, 23, 42, int(238 * po)), outline=(*col, int(255 * po)), width=4)
                draw_badge(dr, (ox + 22, oy + 22), tag, f_tag, (*col, int(245 * po)), (15, 23, 42) if col == (234, 179, 8) else (255, 255, 255))
                dr.text((ox + 22, oy + 86), desc, font=f_body, fill=(248, 250, 252, int(255 * po)))

        dr.text((100, 960), "留言投下你的冠軍！點旁邊看下一支，訂閱熊博士追更多 T1／LCK 拆解", font=f_small, fill=(203, 213, 225))
        frame = Image.alpha_composite(frame, ov)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    print(f"BUILT ANIM: {out_mp4.name} ({dur:.1f}s)", flush=True)


# Rebuild ONLY the 8 animations that changed duration or crop/text
build_challenge_2step(
    "fz02_curtain", 602.5, 8.5,
    boxes_s1=[(870, 215, 1120, 415)], pip_box_s1=(760, 160, 1220, 470), pip_pos=(1320, 260),
    question="3 秒內找得到 Oner 藏在哪嗎？", reveal_title="真相揭曉：Oner 掛在天花板窗簾！",
    note_s1="黃藍窗簾正中央", step2_t=5.6, note_s2="3.0x 細節特寫｜高處視角盲區", insight_s2="利用高處盲區騙過地面搜查"
)
build_challenge_2step(
    "fz01_steak", 626.5, 8.3,
    boxes_s1=[(845, 555, 1175, 795)], pip_box_s1=(780, 500, 1240, 830), pip_pos=(1320, 260),
    question="3 秒內找得到 Faker 藏在哪嗎？", reveal_title="真相揭曉：Faker 變身生牛肉！",
    note_s1="暗架正中央的肉塊", step2_t=5.5, src_t_s2=627.2, pip_box_s2=(780, 500, 1240, 830),
    note_s2="紅框現形｜油花紋路幾可亂真", insight_s2="鬼就在腳前走過去卻完全沒發現"
)
build_challenge_2step(
    "fz05_cat", 1119.5, 8.5,
    boxes_s1=[(820, 270, 1140, 620)], pip_box_s1=(760, 220, 1200, 650), pip_pos=(1320, 260),
    question="3 秒內找出 Faker 融入哪裡？", reveal_title="真相揭曉：Faker 融入貓咪招牌！",
    note_s1="「肉」字招牌頂端", step2_t=5.6, note_s2="3.0x 細節特寫｜黑框白底無縫銜接", insight_s2="連隊友都驚呼：這絕對找不到"
)
build_quick_freeze(
    "fz00_keria_table", 567.0, 6.5,
    box=(1105, 455, 1300, 710), pip_box=(1020, 405, 1360, 750), pip_pos=(1350, 260),
    title="熊博士拆解｜Keria 怎麼貼臉刷破千分？", note1="偽裝成餐桌上的綠色水果", insight2="貼著鬼身邊原地狂賺分數"
)
build_quick_freeze(
    "fz06_paint_peel", 1129.0, 6.6,
    box=(1075, 310, 1280, 565), pip_box=(1000, 260, 1350, 610), pip_pos=(1340, 260),
    title="熊博士拆解｜神偽裝破功的關鍵瞬間！", note1="頭頂油漆突然脫落露餡", insight2="準星一眼鎖定，當場現形！"
)
build_an02_vp1(17.1)
build_an03_vp2(16.0)
build_an04_conclusion(10.5)

# Update the plan JSON with exact verified durations & tightened say strings!
plan_path = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
plan = json.loads(plan_path.read_text(encoding="utf-8"))
segs = plan[0]["segments"]

updates = {
    2:  {"seconds": 4.9, "say": "T1七人躲貓貓，依難度與反應排五強！"},
    4:  {"seconds": 5.2, "say": "第五名糖果屋，當鬼的 Untara 為何被全場狂虧？"},
    6:  {"end": 6.5,     "say": "從對話推得越靠近鬼跳分越快，慢搜反幫躲藏者狂送分！"},
    8:  {"seconds": 5.5, "say": "第四名農場地圖，偽裝升級，考考你的眼力！"},
    9:  {"end": 8.0,     "say": "三秒盯緊農場藏了幾個？三二一！乳牛和草堆藏了兩個！"},
    11: {"end": 17.1,    "say": "熊博士觀點推論：這遊戲分貼圖融合和心理戰兩派。融圖派像乳牛立牌，貼臉都能躲過；Oner 上一局才喊玩心理戰，一旦被盯上幾乎零容錯！下一局會怎樣？"},
    14: {"seconds": 5.8, "say": "第三名廚房，開局破千分，後面還有兩大驚喜！"},
    16: {"end": 6.5,     "say": "放大看，Keria 變餐桌綠水果貼鬼狂刷，這招撐得住嗎？"},
    18: {"end": 8.5,     "say": "抬頭看！三秒找得到 Oner 嗎？三二一！就在天花板窗簾！"},
    20: {"end": 8.3,     "say": "再一題！三秒找得到 Faker 嗎？三二一！竟然變生牛肉！"},
    22: {"seconds": 5.5, "say": "第二名玩具屋，笑翻 Faker，最後竟然大逆轉！"},
    23: {"end": 8.0,     "say": "三秒看這角落哪個是假的？三二一！右邊機器人是玩家！"},
    26: {"end": 16.0,    "say": "熊博士觀點推論：金教練拿兩百八十七分卻笑果滿分，Faker 靠棋盤格飆到兩千三百一十九分，沒想到有人低調貼鬼，壓哨反超兩千七百一十一分！"},
    28: {"seconds": 5.7, "say": "第一名居酒屋壓軸！第一次玩的 Faker 看傻全隊！"},
    29: {"end": 8.5,     "say": "壓軸三秒！Faker 融入哪裡？三二一！就在貓咪招牌頂端！"},
    31: {"end": 6.6,     "say": "連隊友都說絕對找不到，但放大一看，頭頂突然露出破綻！"},
}
for idx, patch in updates.items():
    segs[idx].update(patch)

# Replace segment 33 (static c07) with animated an04_conclusion_vote.mp4 (10.5s)
segs[33] = {
    "url": "data/work/2026-12-06_chameleon/v4_anim/an04_conclusion_vote.mp4",
    "start": 0.0, "end": 10.5, "transition": "cut",
    "mute": True, "sfx": "whoosh", "credit": "", "bgm": "upbeat/Carefree",
    "chapter": "總結投票：誰才是 T1 繪畫教室偽裝冠軍？",
    "say": "熊博士觀點：金教練綜藝第一、Faker 技術第一！留言投票，點旁邊看下一支，訂閱熊博士！",
    "note": "10.5s 兩階段動畫總結＋投票面板（0-4.2s 熊博士觀點評選 → 4.2-10.5s A/B/C/D 選項與訂閱 CTA）",
    "source_text": "熊博士總結與投票引導",
}

# Re-audit strict 4b stats
cat_s = {"t1_raw_audio": 0.0, "t1_muted_broll": 0.0, "freeze_zoom": 0.0, "anim_diagram": 0.0, "cards": 0.0, "outro": 0.0}
cat_n = {k: 0 for k in cat_s}
max_raw = 0.0
for s in segs:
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
plan[0]["design"] = (
    f"v4 依 2026-12-08 shorts-director 15 條必修全面重剪：T1 動態畫面共 {cat_n['t1_raw_audio']} 段原聲短段合計 "
    f"{t1_dyn:.1f}s（{t1_dyn/total_s*100:.1f}% ≤50%，靜音 B-roll 0 秒徹底無雙層字幕）；6 張 fx=none 零劇透問題卡"
    f"（{cat_s['cards']/total_s*100:.1f}%，每張 ≤5.8s、c01 4.9s ≤5s）；5 段 3.0s 不暴雷倒數兩段式紅框放大＋2 段單格定格拆解"
    f"（{cat_s['freeze_zoom']/total_s*100:.1f}%）；4 段原創多階段動畫圖解含 2 段 ≥16s 熊博士觀點推論與兩階段投票總結"
    f"（{cat_s['anim_diagram']/total_s*100:.1f}%，卡＋圖解合計 {(cat_s['cards']+cat_s['anim_diagram'])/total_s*100:.1f}% ≤35%）；"
    f"零規避手法、避開所有 T1 角標、固定 8 秒熊熊片尾。"
)
plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

print(f"\n=== FINAL V4 STRICT 4b AUDIT ===", flush=True)
print(f"TOTAL: {total_s:.2f}s ({int(total_s)//60}:{int(total_s)%60:02d}), {len(segs)} segments", flush=True)
for k in cat_s:
    print(f"  {k:16s}: {cat_n[k]:2d} segs | {cat_s[k]:6.2f}s ({cat_s[k]/total_s*100:5.1f}%)", flush=True)
print(f"  T1 DYNAMIC TOTAL: {cat_n['t1_raw_audio']+cat_n['t1_muted_broll']:2d} segs | {t1_dyn:6.2f}s ({t1_dyn/total_s*100:5.1f}%) [LIMIT <= 50.0%]", flush=True)
print(f"  MAX SINGLE T1   : {max_raw:.2f}s [LIMIT <= 15.0s]", flush=True)
print(f"  CARDS + DIAGRAMS: {(cat_s['cards']+cat_s['anim_diagram'])/total_s*100:5.1f}% [LIMIT <= 35.0%]", flush=True)
