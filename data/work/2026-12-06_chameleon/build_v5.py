"""《Faker 的繪畫教室》16:9 長片 v5（Claude Code 依 data/pipeline_kr/2026-12-08/fix_chameleon_long_v5.md 修改）。

v4 → v5 重點（逐條見交件說明）：
1. 農場改回「同一局」：找人題用 906.3s 畫面（乳牛立牌清楚可見）；Peanut 912.6s 找到金教練（乳牛立牌）→ 剩 Oner 一人 → 922.0s 탐색 시간 7 → 922.8s 找到 Oner → 923.3s 승자 헌터。
2. 農場找人題只有一個答案：乳牛立牌＝金教練（擊殺訊息「피넛이 김감독을 찾았다」）。
3. 5 題找人題：先用 make_short.tts 量出旁白逐詞時間，畫面倒數 3/2/1 跟著旁白的「三、二、一」跳，
   揭曉時間＝旁白念完「一」與開始念答案的中點（≥ 念完「一」）。不寫死 3.0 秒。
4–5、7. 字幕依 T1 燒錄字幕（韓文原句）逐句重對，說話者只標鏡頭上的人；鏡頭外標（隊友）／（鏡頭外）或不標。
6. an03 只放原片 995.5s 與 1011.3s 畫面上的分數，長條變形時不顯示中間數字；an01 數字標「示意」。
10. 601.5–609.4 段砍到 605.4（後半是 T1 剪輯的緊張橋段，底噪／低頻和前後不同，疑似加了配樂或音效）。

用法： python data/work/2026-12-06_chameleon/build_v5.py   （會覆寫 plan；v4 備份在 plan_long_v4_backup.json）
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(r"d:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402
from make_short import tts  # noqa: E402

SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
SRC_REL = "data/work/idea5zqo020.mp4"
URL = "https://www.youtube.com/watch?v=idea5zqo020"
CREDIT = "T1 官方 YouTube（2026-12-06）"
VOICE, RATE = "zh-TW-HsiaoChenNeural", "+0%"
SAY_AT = 0.15            # make_short 把旁白放在片段起點 +0.15 秒

WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
CARD_DIR = ROOT / "data" / "cards" / "2026-12-06_chameleon_long_v5"
FREEZE_DIR = WORK / "v5_freeze"
ANIM_DIR = WORK / "v5_anim"
TTS_DIR = WORK / "v5_tts"
for d in (CARD_DIR, FREEZE_DIR, ANIM_DIR, TTS_DIR):
    d.mkdir(parents=True, exist_ok=True)
PLAN = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
BACKUP = WORK / "plan_long_v4_backup.json"
if not BACKUP.exists():
    raise SystemExit("先備份 v4 plan 到 plan_long_v4_backup.json")

ONLY = set(sys.argv[1:])   # 可只重做部分素材：cards fz anim plan


def want(k: str) -> bool:
    return not ONLY or k in ONLY


# ==============================================================================
# 1. 問題卡（card.py）
# ==============================================================================
def rel(p: Path) -> str:
    return str(p.relative_to(ROOT)).replace("\\", "/")


cards_spec = [
    {
        "out": rel(CARD_DIR / "c01_cast_rules.png"),
        "title": "塗色躲貓貓規則＆評分標準",
        "rows": [
            ["玩法", "吸取場景顏色花紋塗滿全身，融入地圖躲避搜查", "official"],
            ["標準", "本片依「偽裝難度 × 隊友反應」選出 5 大名場面", "report"],
            ["T1隊", "Zeus、Oner、Faker、Keria＋教練 Roach", "official"],
            ["來賓", "老朋友 Peanut ＆ Untara（共 7 人同樂）", "3B82F6"],
        ],
        "note": "資料來源：T1 官方 YouTube 2026-12-06《Faker 的繪畫教室》",
        "bg_frame": {"video": SRC_REL, "t": 148.5}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.84,
    },
    {
        "out": rel(CARD_DIR / "c02_rank5_candy.png"),
        "title": "第 5 名｜糖果屋：當鬼反而狂送分？",
        "rows": [
            ["地圖", "糖果屋——全員配合主題偽裝成餅乾與糖果", "official"],
            ["看點", "當鬼的 Untara 擺出標準姿勢，為何被全場吐槽？", "report"],
            ["懸念", "這一局結束後，他竟講出一段超誠實的自白？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1054.0}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": rel(CARD_DIR / "c03_rank4_farm.png"),
        "title": "第 4 名｜農場：貼臉都抓不到人？",
        "rows": [
            ["地圖", "農場地圖——道具密集，偽裝難度瞬間拉高", "official"],
            ["挑戰", "下一秒進入 3 秒找人考驗：這裡藏了誰？", "report"],
            ["懸念", "說自己在「玩心理戰」的選手，能撐到最後一個嗎？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 911.0}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": rel(CARD_DIR / "c04_rank3_kitchen.png"),
        "title": "第 3 名｜廚房：破千分後還有兩大驚喜？",
        "rows": [
            ["地圖", "廚房大廳——高低落差大，暗處與上方全是死角", "official"],
            ["起點", "才剛開局就有人分數飆破 1,000 分，全場看傻", "report"],
            ["懸念", "破千分只是序幕，這張圖還藏著哪兩個離譜藏點？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 578.5}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": rel(CARD_DIR / "c05_rank2_toy.png"),
        "title": "第 2 名｜玩具屋：誰笑翻全隊又誰逆轉？",
        "rows": [
            ["地圖", "玩具屋——色彩繽紛、玩偶密集，考驗創意與膽量", "official"],
            ["懸念", "誰的偽裝讓 Faker 和 Oner 當場笑到停不下來？", "report"],
            ["變數", "排行一度是 Faker 第一，最後真能守住嗎？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 958.5}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.86,
    },
    {
        "out": rel(CARD_DIR / "c06_rank1_izakaya.png"),
        "title": "第 1 名壓軸｜居酒屋：公認最強撐得住嗎？",
        "rows": [
            ["地圖", "居酒屋街道——招牌、海報與柱子交錯的壓軸戰場", "official"],
            ["挑戰", "最終題 3 秒找人！連隊友都說「絕對找不到」", "report"],
            ["懸念", "被全員公認最強的偽裝，能撐到最後嗎？", "3B82F6"],
        ],
        "note": "熊博士 5 大名場面拆解｜資料來源：T1 官方 YouTube（2026-12-06）",
        "bg_frame": {"video": SRC_REL, "t": 1119.5}, "bg_dim": 0.34, "bg_blur": 18, "scale": 0.86,
    },
]
if want("cards"):
    cj = CARD_DIR / "cards.json"
    cj.write_text(json.dumps(cards_spec, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools" / "card.py"), str(cj)], check=True)
    print("BUILT 6 V5 CARDS", flush=True)

# ==============================================================================
# 2. 共用繪圖
# ==============================================================================
W, H, FPS = 1920, 1080, 30
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
f_pill = ImageFont.truetype(FONT_BOLD, 36)
f_count = ImageFont.truetype(FONT_BOLD, 92)
f_sub = ImageFont.truetype(FONT_BOLD, 28)
f_tag = ImageFont.truetype(FONT_BOLD, 30)
f_h1 = ImageFont.truetype(FONT_BOLD, 54)
f_h2 = ImageFont.truetype(FONT_BOLD, 40)
f_body = ImageFont.truetype(FONT_BOLD, 32)
f_small = ImageFont.truetype(FONT_BOLD, 26)
f_big = ImageFont.truetype(FONT_BOLD, 64)


def grab_frame(src_t: float, out_png: Path) -> Image.Image:
    if not out_png.exists():
        subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{src_t:.2f}", "-i", str(SRC),
                        "-frames:v", "1", str(out_png)], check=True)
    return Image.open(out_png).convert("RGBA")


def draw_centered_pill(dr, cy_top, text, font, fill_bg, fill_fg=(255, 255, 255), pad_x=26, pad_y=12,
                       radius=14, min_x=470, max_x=1510):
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
    return tw + pad_x * 2, th + pad_y * 2


def writer(out_mp4: Path):
    return subprocess.Popen([
        FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out_mp4),
    ], stdin=subprocess.PIPE)


def close(proc, name):
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {name}")


def make_pip(base_im, box, max_w=520, max_h=390):
    crop_im = base_im.crop(box)
    cw, ch = box[2] - box[0], box[3] - box[1]
    pw = max_w
    ph = int(round(pw * ch / cw))
    if ph > max_h:
        ph = max_h
        pw = int(round(ph * cw / ch))
    return crop_im.resize((pw, ph), Image.Resampling.LANCZOS)


def shrink(box, k=0.14):
    w, h = box[2] - box[0], box[3] - box[1]
    return (int(box[0] + w * k), int(box[1] + h * k), int(box[2] - w * k), int(box[3] - h * k))


# ==============================================================================
# 3. 找人挑戰：倒數跟著旁白 TTS 的「三、二、一」走
# ==============================================================================
def countdown_timing(name: str, say: str) -> dict:
    """回傳片段內時間（已加 SAY_AT）：q_end、三/二/一 起點、一 的結束、答案開口、旁白結束、揭曉時間。"""
    words = tts(say, TTS_DIR / f"{name}.mp3", VOICE, RATE)
    toks = [w[2].strip() for w in words]
    idx = None
    for i in range(len(toks) - 2):
        if toks[i] == "三" and toks[i + 1] == "二" and toks[i + 2] == "一":
            idx = i
    if idx is None:
        raise RuntimeError(f"{name}: TTS 逐詞裡找不到「三、二、一」：{toks}")
    w3, w2, w1 = words[idx], words[idx + 1], words[idx + 2]
    ans = words[idx + 3] if idx + 3 < len(words) else None
    one_end = SAY_AT + w1[1]
    ans_start = SAY_AT + (ans[0] if ans else w1[1] + 0.6)
    reveal = max(one_end + 0.20, (one_end + ans_start) / 2)
    t = {
        "t3": SAY_AT + w3[0], "t2": SAY_AT + w2[0], "t1": SAY_AT + w1[0],
        "one_end": one_end, "ans_start": ans_start, "say_end": SAY_AT + words[-1][1],
        "reveal": round(reveal, 3),
    }
    print(f"  {name}: 三 {t['t3']:.2f}｜二 {t['t2']:.2f}｜一 {t['t1']:.2f}–{t['one_end']:.2f}｜答案開口 {t['ans_start']:.2f}"
          f"｜揭曉 {t['reveal']:.2f}｜旁白結束 {t['say_end']:.2f}", flush=True)
    return t


def build_challenge(name, src_t, say, boxes, pip_box, pip_pos, question, reveal_title, note_s1,
                    note_s2, insight_s2, src_t_s2=None, pip_box_s2=None, s1_len=2.3, s2_len=2.5):
    tm = countdown_timing(name, say)
    reveal = tm["reveal"]
    step2_t = reveal + s1_len
    dur = round(max(step2_t + s2_len, tm["say_end"] + 0.75), 2)
    base_im = grab_frame(src_t, FREEZE_DIR / f"{name}_raw.png")
    base_im_s2 = grab_frame(src_t_s2, FREEZE_DIR / f"{name}_raw2.png") if src_t_s2 is not None else base_im
    pip1 = make_pip(base_im, pip_box)
    pip2 = make_pip(base_im_s2, pip_box_s2 or shrink(pip_box))
    proc = writer(FREEZE_DIR / f"{name}.mp4")
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        if t < reveal:
            frame = base_im.copy()
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            draw_centered_pill(dr, 34, f"熊博士找人挑戰｜{question}", f_pill, (15, 23, 42, 232), (255, 224, 0))
            cx, cy, r = 1765, 290, 68
            if t < tm["t3"]:
                cd, frac, seg_len = "?", (t * 1.6) % 1.0, 1.0
            elif t < tm["t2"]:
                cd, seg_len = "3", tm["t2"] - tm["t3"]
                frac = (t - tm["t3"]) / seg_len
            elif t < tm["t1"]:
                cd, seg_len = "2", tm["t1"] - tm["t2"]
                frac = (t - tm["t2"]) / seg_len
            else:
                cd, seg_len = "1", reveal - tm["t1"]
                frac = min(1.0, (t - tm["t1"]) / max(seg_len, 0.01))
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
    print(f"BUILT CHALLENGE {name}: {dur:.2f}s（揭曉 {reveal:.2f}s）", flush=True)
    return {"file": rel(FREEZE_DIR / f"{name}.mp4"), "dur": dur, "timing": tm}


def build_quick_freeze(name, src_t, dur, box, pip_box, pip_pos, title, note1, insight2):
    base_im = grab_frame(src_t, FREEZE_DIR / f"{name}_raw.png")
    pip1 = make_pip(base_im, pip_box, max_w=490, max_h=360)
    pip2 = make_pip(base_im, shrink(pip_box), max_w=490, max_h=360)
    proc = writer(FREEZE_DIR / f"{name}.mp4")
    step2_t = dur * 0.50
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        in_s2 = t >= step2_t
        e1 = 1.0 - (1.0 - min(1.0, t / 0.45)) ** 3
        e2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.40))) ** 3
        frame = base_im.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(0, 0, 0, int(78 * e1)))
        frame = Image.alpha_composite(frame, ov)
        bx1, by1, bx2, by2 = box
        frame.paste(base_im.crop(box), (bx1, by1))
        ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr2 = ImageDraw.Draw(ov2)
        pulse = 8 + int(4 * abs(((t * 3.0) % 2.0) - 1.0))
        dr2.rounded_rectangle([bx1 - 5, by1 - 5, bx2 + 5, by2 + 5], radius=16, outline=(255, 255, 255, int(225 * e1)), width=4)
        dr2.rounded_rectangle([bx1, by1, bx2, by2], radius=14, outline=(255, 36, 76, int(255 * e1)), width=pulse)
        cur_pip = pip2 if in_s2 else pip1
        pw, ph = cur_pip.size
        cur_x = int(pip_pos[0] + (1.0 - e1) * (240 if pip_pos[0] > 960 else -240))
        cur_y = max(250, pip_pos[1])
        b_cx, b_cy = (bx1 + bx2) // 2, (by1 + by2) // 2
        dr2.line([(b_cx, b_cy), (cur_x if cur_x > b_cx else cur_x + pw, cur_y + ph // 2)], fill=(255, 224, 0, int(240 * e1)), width=6)
        cap = note1 if not in_s2 else f"重點特寫｜{insight2}"
        cb = dr2.textbbox((0, 0), cap, font=f_sub)
        cw = cb[2] - cb[0]
        box_w = max(pw, cw + 36)
        dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + 58], radius=18,
                              fill=(15, 23, 42, int(240 * e1)),
                              outline=(56, 189, 248, int(255 * e2)) if in_s2 else (255, 224, 0, int(255 * e1)), width=6)
        frame = Image.alpha_composite(frame, ov2)
        frame.paste(cur_pip, (cur_x + (box_w - pw) // 2, cur_y))
        ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr3 = ImageDraw.Draw(ov3)
        dr3.text((cur_x + (box_w - cw) // 2, cur_y + ph + 12), cap, font=f_sub, fill=(125, 211, 252) if in_s2 else (255, 224, 0))
        draw_centered_pill(dr3, 34, title, f_pill, (15, 23, 42, 235), (255, 224, 0))
        frame = Image.alpha_composite(frame, ov3)
        proc.stdin.write(frame.convert("RGB").tobytes())
    close(proc, name)
    print(f"BUILT QUICK FREEZE {name}: {dur:.1f}s", flush=True)
    return rel(FREEZE_DIR / f"{name}.mp4")


SAY = {
    "fz03": "三秒找出這裡藏了誰？三、二、一！乳牛立牌就是金教練！",
    "fz02": "抬頭看！三秒找得到 Oner 嗎？三、二、一！就在天花板窗簾！",
    "fz01": "再一題！三秒找得到 Faker 嗎？三、二、一！他變成一塊生牛肉！",
    "fz04": "三秒看這角落，哪個是假的？三、二、一！右邊機器人是玩家！",
    "fz05": "壓軸三秒！Faker 藏在哪？三、二、一！就在肉字招牌頂端！",
}

CH = {}
if want("fz"):
    CH["fz03"] = build_challenge(
        "fz03_farm_cow", 906.3, SAY["fz03"],
        boxes=[(470, 455, 1075, 1000)], pip_box=(440, 430, 1100, 1010), pip_pos=(1320, 250),
        question="3 秒內找出：這裡藏了誰？", reveal_title="真相揭曉：乳牛立牌就是金教練！",
        note_s1="黑白乳牛立牌", note_s2="3.0x 細節特寫｜黑白乳牛立牌",
        insight_s2="擊殺訊息：Peanut 找到金教練")
    CH["fz02"] = build_challenge(
        "fz02_curtain", 602.5, SAY["fz02"],
        boxes=[(870, 215, 1120, 415)], pip_box=(760, 160, 1220, 470), pip_pos=(1320, 260),
        question="3 秒內找得到 Oner 藏在哪嗎？", reveal_title="真相揭曉：Oner 掛在天花板窗簾！",
        note_s1="黃藍窗簾正中央", note_s2="3.0x 細節特寫｜高處視角盲區", insight_s2="利用高處盲區騙過地面搜查")
    CH["fz01"] = build_challenge(
        "fz01_steak", 626.5, SAY["fz01"],
        boxes=[(845, 555, 1175, 795)], pip_box=(780, 500, 1240, 830), pip_pos=(1320, 260),
        question="3 秒內找得到 Faker 藏在哪嗎？", reveal_title="真相揭曉：Faker 變身生牛肉！",
        note_s1="暗架正中央的肉塊", note_s2="紅框現形｜油花紋路幾可亂真", insight_s2="Oner 就在腳前走過去",
        src_t_s2=627.2, pip_box_s2=(780, 500, 1240, 830))
    CH["fz04"] = build_challenge(
        "fz04_robot", 958.5, SAY["fz04"],
        boxes=[(1230, 320, 1630, 960)], pip_box=(1180, 300, 1660, 920), pip_pos=(90, 265),
        question="3 秒內找出哪個物體是假的？", reveal_title="真相揭曉：右邊盤腿機器人是玩家！",
        note_s1="藍白配色並排坐沙發", note_s2="3.0x 細節特寫｜完美複製道具", insight_s2="隊友口中的金教練神偽裝")
    CH["fz05"] = build_challenge(
        "fz05_cat", 1119.5, SAY["fz05"],
        boxes=[(820, 270, 1140, 620)], pip_box=(760, 220, 1200, 650), pip_pos=(1320, 260),
        question="3 秒內找出 Faker 藏在哪？", reveal_title="真相揭曉：Faker 就在「肉」字招牌頂端！",
        note_s1="「肉」字招牌頂端", note_s2="3.0x 細節特寫｜「肉」字招牌頂端", insight_s2="連隊友都說：絕對找不到")
    (WORK / "v5_freeze" / "challenge_timing.json").write_text(
        json.dumps({k: v for k, v in CH.items()}, ensure_ascii=False, indent=2), encoding="utf-8")
    fz_keria = build_quick_freeze(
        "fz00_keria_table", 567.0, 6.5, box=(1105, 455, 1300, 710), pip_box=(1020, 405, 1360, 750), pip_pos=(1350, 260),
        title="熊博士拆解｜Keria 怎麼刷破千分？", note1="全身塗綠，蹲在餐桌旁", insight2="躲在餐桌旁原地刷分")
    fz_peel = build_quick_freeze(
        "fz06_paint_peel", 1129.0, 6.6, box=(1075, 310, 1280, 565), pip_box=(1000, 260, 1350, 610), pip_pos=(1340, 260),
        title="熊博士拆解｜神偽裝破功的關鍵瞬間！", note1="頭頂油漆突然脫落露餡", insight2="擊殺訊息：金教練找到 Faker")
else:
    CH = json.loads((WORK / "v5_freeze" / "challenge_timing.json").read_text(encoding="utf-8"))


# ==============================================================================
# 4. 原創動畫圖解
# ==============================================================================
def blurred_bg(src_t: float, dim: float = 0.72) -> Image.Image:
    raw = grab_frame(src_t, ANIM_DIR / f"bg_{int(src_t)}.png")
    bg = raw.filter(ImageFilter.GaussianBlur(radius=22))
    return Image.alpha_composite(bg, Image.new("RGBA", (W, H), (8, 13, 24, int(255 * dim))))


def fade(t, a, d=0.45):
    return min(1.0, max(0.0, (t - a) / d))


def build_an01(dur=6.5):
    """距離計分規則圖解（從對話推得；數字標示意）。"""
    bg = blurred_bg(1065.0, dim=0.70)
    proc = writer(ANIM_DIR / "an01_candy_rule.mp4")
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (110, 62), "規則拆解｜從對話推得", f_tag, (234, 179, 8, 240), (15, 23, 42))
        dr.text((490, 54), "為什麼鬼走越近，躲藏者分數跳越快？", font=f_h1, fill=(255, 224, 0))
        dr.rounded_rectangle([110, 165, 1810, 725], radius=24, fill=(15, 23, 42, 225), outline=(59, 130, 246, 200), width=4)
        p = min(1.0, max(0.0, (t - 0.4) / 3.0))
        ease = 1.0 - (1.0 - p) ** 2
        sx, hx = int(230 + 620 * ease), 1120
        dr.rounded_rectangle([220, 315, 1220, 335], radius=10, fill=(51, 65, 85, 255))
        dr.rounded_rectangle([sx, 315, hx, 335], radius=10, fill=(239, 68, 68, 255) if ease > 0.6 else (250, 204, 21, 255))
        draw_badge(dr, (sx - 80, 220), "當鬼（搜查）", f_body, (225, 29, 72, 245), (255, 255, 255))
        draw_badge(dr, (hx - 60, 220), "躲藏者", f_body, (34, 197, 94, 245), (15, 23, 42))
        score = int(120 + 880 * (ease ** 1.6))
        dr.rounded_rectangle([1310, 205, 1755, 455], radius=18, fill=(30, 41, 59, 245), outline=(255, 224, 0, 220), width=4)
        dr.text((1355, 228), "躲藏者得分速度", font=f_body, fill=(203, 213, 225))
        dr.text((1375, 292), f"+{score}", font=ImageFont.truetype(FONT_BOLD, 72), fill=(34, 197, 94) if ease > 0.6 else (255, 224, 0))
        draw_badge(dr, (1600, 300), "示意", f_small, (100, 116, 139, 245), (255, 255, 255), pad_x=12, pad_y=6)
        dr.text((1340, 395), "數字為示意，非原片分數", font=f_small, fill=(250, 204, 21))
        if t >= 2.6:
            a = fade(t, 2.6)
            dr.rounded_rectangle([170, 500, 1750, 675], radius=18, fill=(30, 58, 138, int(230 * a)), outline=(96, 165, 250, int(255 * a)), width=4)
            dr.text((220, 528), "糖果屋實況推論：Untara 趴地慢慢搜，等於一直待在躲藏者附近", font=f_h2, fill=(255, 255, 255, int(255 * a)))
            dr.text((220, 598), "結果不但抓不到人，還可能一路幫躲藏者送分（依據：原片對話推得）", font=f_body, fill=(191, 219, 254, int(255 * a)))
        dr.text((120, 960), "資料依據：T1 官方 YouTube（2026-12-06）實況對話推論｜熊博士圖解｜數字為示意", font=f_small, fill=(148, 163, 184))
        proc.stdin.write(Image.alpha_composite(frame, ov).convert("RGB").tobytes())
    close(proc, "an01")
    print(f"BUILT an01 {dur}s", flush=True)


def build_an02(dur):
    """熊博士觀點 #1：同一局兩種躲法（乳牛立牌 vs 心理戰），附原片時間軸。"""
    bg = blurred_bg(883.0, dim=0.74)
    proc = writer(ANIM_DIR / "an02_viewpoint1_farm.mp4")
    s2, s3, s4 = dur * 0.22, dur * 0.42, dur * 0.62
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (100, 56), "熊博士觀點 #1｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "同一局、兩種躲法：貼圖融合 vs 心理戰", font=f_h1, fill=(255, 224, 0))
        stage = 1 if t < s2 else (2 if t < s3 else (3 if t < s4 else 4))
        for si in range(1, 5):
            dr.rounded_rectangle([100 + (si - 1) * 435, 134, 100 + si * 435 - 15, 148], radius=7,
                                 fill=(56, 189, 248, 255) if si <= stage else (51, 65, 85, 220))
        a = fade(t, 0.2, 0.5)
        dr.rounded_rectangle([100, 175, 930, 520], radius=22, fill=(15, 23, 42, int(235 * a)),
                             outline=(34, 197, 94, 255) if stage == 2 else (71, 85, 105, 220), width=5 if stage == 2 else 3)
        draw_badge(dr, (135, 198), "流派 A｜貼圖融合", f_h2, (22, 163, 74, int(245 * a)), (255, 255, 255))
        dr.text((135, 280), "• 代表：金教練（黑白乳牛立牌）", font=f_body, fill=(241, 245, 249, int(255 * a)))
        dr.text((135, 335), "• 做法：輪廓貼齊道具，鬼貼臉也要多看兩眼", font=f_body, fill=(241, 245, 249, int(255 * a)))
        if t >= s2:
            b = fade(t, s2)
            dr.rounded_rectangle([135, 405, 895, 490], radius=14, fill=(20, 83, 45, int(235 * b)))
            dr.text((160, 428), "原片 912 秒：Peanut 找到金教練，場上剩 1 人", font=f_body, fill=(134, 239, 172, int(255 * b)))
        c = fade(t, 0.6, 0.5)
        dr.rounded_rectangle([990, 175, 1820, 520], radius=22, fill=(15, 23, 42, int(235 * c)),
                             outline=(244, 63, 94, 255) if stage == 3 else (71, 85, 105, 220), width=5 if stage == 3 else 3)
        draw_badge(dr, (1025, 198), "流派 B｜心理戰", f_h2, (225, 29, 72, int(245 * c)), (255, 255, 255))
        dr.text((1025, 280), "• 代表：Oner（原片 881 秒自己說）", font=f_body, fill=(241, 245, 249, int(255 * c)))
        dr.text((1025, 335), "• 做法：不拚完美融圖，賭鬼不會細查", font=f_body, fill=(241, 245, 249, int(255 * c)))
        if t >= s3:
            b = fade(t, s3)
            dr.rounded_rectangle([1025, 405, 1785, 490], radius=14, fill=(136, 19, 55, int(235 * b)))
            dr.text((1050, 428), "撐到全場最後一人，剩約 7 秒才被找到", font=f_body, fill=(253, 164, 175, int(255 * b)))
        if t >= s4:
            b = fade(t, s4)
            dr.rounded_rectangle([100, 545, 1820, 735], radius=20, fill=(30, 58, 138, int(240 * b)), outline=(255, 224, 0, int(255 * b)), width=5)
            dr.text((140, 562), "同一局時間軸（原片畫面：剩餘人數＋搜查倒數）", font=f_body, fill=(255, 224, 0, int(255 * b)))
            steps = [("890s", "剩 3 人", "倒數 108"), ("912s", "金教練被找到", "剩 1 人"),
                     ("922s", "倒數 7", "Oner 被找到"), ("923s", "鬼獲勝", "畫面顯示鬼方勝")]
            for k, (ts, l1, l2) in enumerate(steps):
                bk = fade(t, s4 + 0.35 + k * 0.45, 0.35)
                x0 = 140 + k * 420
                dr.rounded_rectangle([x0, 612, x0 + 380, 718], radius=14, fill=(15, 23, 42, int(240 * bk)),
                                     outline=(56, 189, 248, int(255 * bk)), width=3)
                dr.text((x0 + 18, 622), ts, font=f_h2, fill=(255, 224, 0, int(255 * bk)))
                dr.text((x0 + 150, 624), l1, font=f_body, fill=(255, 255, 255, int(255 * bk)))
                dr.text((x0 + 150, 668), l2, font=f_small, fill=(191, 219, 254, int(255 * bk)))
                if k < 3:
                    dr.text((x0 + 386, 640), "›", font=f_h2, fill=(255, 224, 0, int(255 * bk)))
        dr.text((100, 960), "熊博士觀點｜推論（依據：T1 官方 YouTube 2026-12-06 農場同一局的計時器、剩餘人數與擊殺訊息）",
                font=f_small, fill=(148, 163, 184))
        proc.stdin.write(Image.alpha_composite(frame, ov).convert("RGB").tobytes())
    close(proc, "an02")
    print(f"BUILT an02 {dur}s", flush=True)


# 原片排行（逐格讀取）：995.5s 與 1011.3s
RANK_995 = [("Faker", 2319), ("Oner", 2155), ("Keria", 1933), ("Untara", 1846), ("金教練", 287)]
RANK_1011 = [("Untara", 2711), ("Faker", 2606), ("Oner", 2375), ("Keria", 1933), ("金教練", 287)]


def build_an03(dur):
    """熊博士觀點 #2：兩張原片排行快照（995.5s → 1011.3s），長條變形時不顯示數字。"""
    bg = blurred_bg(995.5, dim=0.76)
    proc = writer(ANIM_DIR / "an03_viewpoint2_toy.mp4")
    order = ["Faker", "Oner", "Keria", "Untara", "金教練"]
    v1, v2 = dict(RANK_995), dict(RANK_1011)
    col = {"Faker": (234, 179, 8), "Untara": (34, 197, 94), "Oner": (96, 165, 250), "Keria": (148, 163, 184), "金教練": (203, 213, 225)}
    t_grow, t_snap1, t_morph, t_snap2, t_take = 0.3, 1.6, dur * 0.40, dur * 0.40 + 1.6, dur * 0.66
    max_score, x0, mw = 2900.0, 470, 1000
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        frame = bg.copy()
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dr = ImageDraw.Draw(ov)
        draw_badge(dr, (100, 56), "熊博士觀點 #2｜推論", f_tag, (37, 99, 235, 245), (255, 255, 255))
        dr.text((470, 50), "原片排行兩張快照：誰從第 4 衝到第 1？", font=f_h1, fill=(255, 224, 0))
        dr.rounded_rectangle([100, 150, 1820, 520 + 0], radius=24, fill=(15, 23, 42, 235), outline=(59, 130, 246, 210), width=4)
        snap2 = t >= t_morph
        label = "原片 1011 秒排行" if snap2 else "原片 995 秒排行"
        draw_badge(dr, (130, 165), label, f_small, (225, 29, 72, 240) if snap2 else (71, 85, 105, 240), (255, 255, 255), pad_x=14, pad_y=6)
        grow = 1.0 - (1.0 - min(1.0, max(0.0, (t - t_grow) / 1.2))) ** 3
        morph = 1.0 - (1.0 - min(1.0, max(0.0, (t - t_morph) / 1.4))) ** 3
        show_num = (t >= t_snap1 and t < t_morph) or t >= t_snap2
        ranked = sorted(order, key=lambda n: -(v2[n] if snap2 else v1[n]))
        for k, name in enumerate(ranked):
            y = 215 + k * 58
            val = v1[name] * grow if not snap2 else v1[name] + (v2[name] - v1[name]) * morph
            w = max(18, int(mw * val / max_score))
            c = col[name]
            dr.text((140, y + 6), f"#{k + 1}  {name}", font=f_body, fill=(*c, 255))
            dr.rounded_rectangle([x0, y, x0 + w, y + 44], radius=10, fill=(*c, 245))
            if show_num:
                num = (v2 if snap2 else v1)[name]
                dr.text((x0 + w + 18, y + 4), f"{num:,}", font=f_body, fill=(255, 255, 255))
        if t >= t_take:
            b = fade(t, t_take, 0.5)
            dr.rounded_rectangle([100, 545, 1820, 735], radius=18, fill=(20, 83, 45, int(235 * b)), outline=(74, 222, 128, int(255 * b)), width=4)
            dr.text((140, 565), "熊博士推論：高調偽裝拿笑點，低調貼鬼拿分數", font=f_h2, fill=(255, 224, 0, int(255 * b)))
            dr.text((140, 635), "金教練 287 分卻是全隊笑點；Untara 從第 4 名追到第 1，反超 Faker",
                    font=f_body, fill=(255, 255, 255, int(255 * b)))
            dr.text((140, 683), "（「貼鬼刷分」是從對話推得的規則，不是官方說明）", font=f_small, fill=(187, 247, 208, int(255 * b)))
        dr.text((100, 960), "分數依據：原片 995 秒、1011 秒畫面上的排行（反超後兩人分數還在變動，這裡不是最終成績）",
                font=f_small, fill=(148, 163, 184))
        proc.stdin.write(Image.alpha_composite(frame, ov).convert("RGB").tobytes())
    close(proc, "an03")
    print(f"BUILT an03 {dur}s", flush=True)


def build_an04(dur=10.5):
    bg = blurred_bg(937.0, dim=0.72)
    proc = writer(ANIM_DIR / "an04_conclusion_vote.mp4")
    opts = [
        ("選項 A", "金教練 Roach｜藍白機器人並排坐沙發", (22, 163, 74), (100, 380)),
        ("選項 B", "Faker｜「肉」字招牌＆暗架生牛肉", (225, 29, 72), (985, 380)),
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
    close(proc, "an04")
    print(f"BUILT an04 {dur}s", flush=True)


AN02_DUR, AN03_DUR = 17.0, 18.3   # TTS 實測 15.9s／17.5s（2026-12-08）
if want("anim"):
    build_an01(6.5)
    build_an02(AN02_DUR)
    build_an03(AN03_DUR)
    build_an04(10.5)

# ==============================================================================
# 5. plan
# ==============================================================================
FZ = "data/work/2026-12-06_chameleon/v5_freeze/"
AN = "data/work/2026-12-06_chameleon/v5_anim/"
CD = "data/cards/2026-12-06_chameleon_long_v5/"


def raw(start, end, note, subs, **kw):
    d = {"url": SRC_REL, "start": start, "end": end, "transition": kw.pop("transition", "cut"), "mute": False,
         "volume": 1.15, "note": note, "source_text": f"{start}-{end}s {note}", "subs": [list(s) for s in subs]}
    d.update(kw)
    return d


def card(img, seconds, say, chapter=None, bgm=None, transition="cut", note=""):
    d = {"image": CD + img, "seconds": seconds, "fx": "none", "transition": transition, "mute": True, "sfx": "whoosh",
         "credit": "", "say": say, "note": note, "source_text": "熊博士原創解說"}
    if bgm:
        d["bgm"] = bgm
    if chapter:
        d["chapter"] = chapter
    return d


def clip(path, dur, say, sfx="pop", note="", **kw):
    d = {"url": path, "start": 0.0, "end": round(dur, 2), "transition": "cut", "mute": True, "sfx": sfx, "credit": "",
         "say": say, "note": note, "source_text": note}
    d.update(kw)
    return d


def ch(key, n):
    c = CH[key]
    return clip(c["file"], c["dur"], SAY[key], sfx="ding",
                note=f"互動找人挑戰 #{n}：倒數跟旁白同步，揭曉 {c['timing']['reveal']:.2f}s（念完「一」{c['timing']['one_end']:.2f}s）")


OPEN_SUBS = [(924.2, 925.5, "（Oner）啊這個，等一下"), (925.5, 926.95, "（Oner）啊等一下，Peanut 哥…"),
             (926.95, 928.55, "（Oner）在偷看實況啦！")]

segments = [
    raw(924.2, 928.55, "冷開場：Oner 被找到後喊 Peanut 偷看實況", OPEN_SUBS, bgm="upbeat/Carefree",
        chapter="開場：喊第一次玩的 Faker，怎麼把 T1 躲貓貓玩成精？"),
    raw(577.2, 581.5, "冷開場第二擊：Untara 看到 1,000 分",
        [(577.2, 579.2, "（Untara）喂，1,000 分？！"), (579.2, 581.5, "（Untara）怎麼拿到 1,000 分的？")], transition="flash"),
    card("c01_cast_rules.png", 4.9, "T1七人躲貓貓，依難度與反應排五強！", note="規則、評分標準與 7 人陣容"),
    raw(142.3, 146.5, "Faker 說第一次玩（後兩句是鏡頭外的隊友）",
        [(142.3, 143.55, "（Faker）這遊戲我第一次玩"), (143.55, 145.1, "（隊友）這是要幹嘛的？"), (145.1, 146.5, "（隊友）我聽過這遊戲耶？")]),
    card("c02_rank5_candy.png", 5.2, "第五名糖果屋，當鬼的 Untara 為何被全場吐槽？",
         chapter="第 5 名：糖果屋當鬼為何反而狂送分？", bgm="funny/Sneaky Snitch"),
    raw(1051.8, 1059.5, "Untara 當鬼的姿勢被虧",
        [(1051.8, 1054.6, "啊，提摩（Untara）姿勢很好耶"), (1054.6, 1056.3, "（Oner）不愧是當過兵的！"),
         (1056.3, 1058.3, "提摩在幹嘛？"), (1058.3, 1059.5, "（Untara）不是，我在看視野啦")]),
    clip(AN + "an01_candy_rule.mp4", 6.5, "從對話推得越靠近鬼跳分越快，慢搜反幫躲藏者狂送分！",
         note="原創距離計分圖解（從對話推得，數字標示意）"),
    raw(1099.3, 1106.8, "Untara 當鬼自白",
        [(1099.3, 1101.1, "（Untara）不是，但我可以說這種話嗎？"), (1101.1, 1102.5, "（Untara）我不太熟這張圖"),
         (1102.5, 1104.6, "（Untara）我真的領悟了"), (1104.6, 1106.8, "（Untara）要當鬼，我還需要多一點經驗")]),
    card("c03_rank4_farm.png", 5.5, "第四名農場地圖，偽裝升級，考考你的眼力！",
         chapter="第 4 名：農場貼臉都抓不到人？", bgm="upbeat/Carefree"),
    ch("fz03", 1),
    raw(905.4, 913.6, "鏡頭外的找人者發現乳牛立牌（金教練）",
        [(905.4, 907.8, "該不會是你吧？"), (907.8, 910.0, "哇真的傻眼，我居然一直找不到這個？"),
         (910.0, 912.2, "真的假的？這是騙人的吧？"), (912.2, 913.6, "真的…這個，哇…")]),
    clip(AN + "an02_viewpoint1_farm.mp4", AN02_DUR,
         "熊博士觀點推論：同一局有兩種躲法。金教練走融圖派，變成乳牛立牌；Oner 說自己在玩心理戰。"
         "結果 Oner 撐到全場只剩他一人，最後約七秒才被 Peanut 找到！",
         note="熊博士觀點 #1：同一局兩種躲法＋原片時間軸"),
    raw(919.2, 923.6, "同一局最後約 7 秒：Oner 被找到",
        [(919.4, 920.5, "（Oner）好，這個…"), (920.5, 921.6, "（鏡頭外）啊，是這個！是這個！"),
         (921.6, 923.6, "（鏡頭外）喔，找到了找到了！")]),
    raw(924.2, 928.55, "回收冷開場：Oner 喊 Peanut 偷看實況", OPEN_SUBS),
    card("c04_rank3_kitchen.png", 5.8, "第三名廚房，開局破千分，後面還有兩大驚喜！",
         chapter="第 3 名：廚房破千分後還有哪兩大驚喜？", bgm="funny/Fluffing a Duck", transition="flash"),
    raw(574.0, 578.8, "Keria 分數破千",
        [(574.0, 575.9, "欸，你看 Keria 現在的分數"), (575.9, 577.2, "快破千分了！"), (577.2, 578.8, "（Untara）喂，1,000 分？！")]),
    clip(FZ + "fz00_keria_table.mp4", 6.5, "放大看，Keria 全身塗綠蹲在餐桌旁，這招撐得住嗎？",
         note="定格拆解 Keria 藏點（全身塗綠蹲在餐桌旁）"),
    raw(584.2, 590.4, "Keria 被找到",
        [(584.2, 586.6, "（Keria）通常都會先看桌子底下吧"), (586.7, 588.0, "喔，嚇死我了！"),
         (588.0, 589.4, "找到了嗎？"), (589.4, 590.4, "嗯，抓到一個了！")]),
    ch("fz02", 2),
    raw(601.5, 605.4, "Keria 稱讚 Oner 的窗簾（v5 砍掉 605.4 後的 T1 緊張橋段）",
        [(601.5, 603.4, "（Keria）啊什麼？哇，Oner 好強"), (603.4, 604.3, "（Keria）不會吧哈哈"),
         (604.3, 605.4, "（Keria）這要怎麼抓啦？")]),
    ch("fz01", 3),
    raw(624.0, 630.5, "生牛肉揭曉，Oner 傻眼、Faker 笑",
        [(624.0, 625.5, "在腳前面、腳前面那個！"), (625.5, 627.6, "（Oner）哇，什麼？"),
         (627.6, 629.0, "（Oner）喂，那要怎麼找啦？")]),
    card("c05_rank2_toy.png", 5.5, "第二名玩具屋，笑翻 Faker，最後竟然大逆轉！",
         chapter="第 2 名：玩具屋誰笑翻全隊、誰又後來居上？", bgm="upbeat/Carefree", transition="flash"),
    ch("fz04", 4),
    raw(935.2, 939.8, "Faker 笑金教練的偽裝", [(935.6, 939.8, "（Faker）金教練（Roach）真的很好笑哈哈哈")]),
    raw(956.3, 967.2, "Oner 笑翻、說佩服金教練",
        [(960.6, 963.0, "（Oner）哇，這個人真的是哈哈哈"), (964.0, 965.6, "（Oner）不是，哥，真的！"),
         (965.6, 967.2, "（Oner）我真的很佩服這位哥！")]),
    clip(AN + "an03_viewpoint2_toy.mp4", AN03_DUR,
         "熊博士觀點推論：排行一度是 Faker 領先，兩千三百一十九分，Untara 還在第四；後來 Untara 衝上來，"
         "兩千七百一十一分，反超 Faker 兩千六百零六分！金教練只有兩百八十七分，卻是全場笑點。",
         note="熊博士觀點 #2：原片 995s／1011s 兩張排行快照"),
    raw(1011.0, 1018.5, "Untara 衝上第一",
        [(1011.0, 1012.9, "哇，提摩（Untara）分數漲好多！"), (1012.9, 1015.2, "（Oner）哇，提摩這樣都找不到？哇"),
         (1015.2, 1016.8, "哇，提摩第一名了！"), (1016.8, 1018.5, "（Faker）不過提摩藏得真好")]),
    card("c06_rank1_izakaya.png", 5.7, "第一名居酒屋壓軸！第一次玩的 Faker 看傻全隊！",
         chapter="第 1 名壓軸：公認最強的偽裝撐得住嗎？", bgm="funny/Sneaky Snitch", transition="flash"),
    ch("fz05", 5),
    raw(1117.6, 1125.7, "全員看傻 Faker 的偽裝",
        [(1117.6, 1119.0, "（Keria）哇，這是什麼？"), (1119.0, 1121.4, "（Keria）相赫哥也太猛了吧？"),
         (1121.4, 1123.2, "（Oner）對啊，這次做得很好"), (1123.2, 1124.3, "（Keria）這要怎麼找？"),
         (1124.3, 1125.7, "（Keria）我絕對找不到")]),
    clip(FZ + "fz06_paint_peel.mp4", 6.6, "連隊友都說絕對找不到，但放大一看，頭頂突然露出破綻！",
         note="1129.0s 定格拆解（擊殺訊息：金教練找到 Faker）"),
    raw(1131.6, 1138.0, "Faker 笑認頭頂油漆掉了",
        [(1131.6, 1133.4, "（Faker）啊…我頭上的油漆"), (1133.4, 1135.3, "（Faker）突然掉了…"),
         (1135.3, 1136.6, "（Faker）原本完全看不出來的"), (1136.6, 1138.0, "（Faker）搞砸了…")]),
    clip(AN + "an04_conclusion_vote.mp4", 10.5, "熊博士觀點：金教練綜藝第一、Faker 技術第一！留言投票，點旁邊看下一支，訂閱熊博士！",
         sfx="whoosh", note="兩階段總結＋投票", bgm="upbeat/Carefree", chapter="總結投票：誰才是 T1 繪畫教室偽裝冠軍？"),
    {"url": "assets/outro/bear_outro_16x9.mp4", "start": 0.0, "end": 8.0, "transition": "cut", "mute": False, "volume": 0.6,
     "bgm": "none", "credit": "", "note": "固定 8 秒熊熊片尾", "source_text": "片尾自帶音效"},
]

# 比例（4b：T1 動態畫面＝原聲段＋靜音 B-roll；定格另計）
cat = {"t1_raw": 0.0, "t1_muted": 0.0, "freeze": 0.0, "anim": 0.0, "cards": 0.0, "outro": 0.0}
for s in segments:
    d = float(s.get("seconds") or (s["end"] - s["start"]))
    u = str(s.get("url", ""))
    k = ("cards" if "image" in s else "freeze" if "v5_freeze" in u else "anim" if "v5_anim" in u
         else "outro" if "bear_outro" in u else "t1_muted" if s.get("mute") else "t1_raw")
    cat[k] += d
total = sum(cat.values())
t1 = cat["t1_raw"] + cat["t1_muted"]
print(f"\nV5 plan 合計 {total:.2f}s，{len(segments)} 段；T1 動態 {t1:.2f}s＝{t1 / total * 100:.1f}%"
      f"（定格 {cat['freeze']:.1f}s、動畫 {cat['anim']:.1f}s、卡 {cat['cards']:.1f}s、片尾 {cat['outro']:.1f}s）", flush=True)

DESC = (
    "T1 官方 2026 年 12 月 6 日實況《페이커의 그림 교실》（Faker 的繪畫教室）熊博士拆解排行版！\n\n"
    "Zeus、Oner、Faker、Keria、教練 Roach，加上老朋友 Peanut 與 Untara 一起玩塗色躲貓貓《Meccha Chameleon》！"
    "本片依「偽裝難度 × 隊友反應」精選 5 大名場面，加上「3 秒找人挑戰」紅框放大、兩段熊博士觀點圖解，以及精選韓文原聲：\n"
    "・第 5 名 糖果屋：當鬼的 Untara 姿勢被虧＆賽後自白\n"
    "・第 4 名 農場：乳牛立牌貼臉也難找；Oner 靠心理戰撐到最後一人，剩約 7 秒才被找到\n"
    "・第 3 名 廚房：Keria 破千分、Oner 天花板窗簾、Faker 暗架生牛肉\n"
    "・第 2 名 玩具屋：金教練藍白機器人笑翻全隊，Untara 從第 4 名追到第 1\n"
    "・第 1 名 居酒屋壓軸：連隊友都說絕對找不到的偽裝，結局如何？\n\n"
    "延伸看：同系列短片精華（金教練藍白機器人／Faker 神級偽裝／Keria 破千分）\n"
    "訂閱熊博士，每週持續更新 T1／LCK 電競拆解與實況精華！"
)

plan = [{
    "aspect": "16:9", "max_seconds": 600, "style": "gaming", "mode": "narrated", "look": "classic",
    "layout": "zoom", "zoom": 1.0, "voice": VOICE, "rate": RATE, "orig_volume": 1.0,
    "bgm": "upbeat/Carefree", "bgm_volume": 0.45, "auto_sfx": False, "loudness": -14, "loudnorm": "linear",
    "progress_bar": False, "sub_font": "wenkai", "sub_size": 66, "sub_margin": 222, "title_seconds": 2.6, "title_y": 0.24,
    "id": "youtube:idea5zqo020@924.2", "url": SRC_REL, "source_url": URL, "credit": CREDIT,
    "title": "Faker的繪畫教室|T1躲貓貓偽裝笑瘋",
    "yt_title": "你能 3 秒找到 Faker 嗎？熊博士拆解 T1 繪畫教室 5 大神級偽裝排行，連隊友都說絕對找不到！",
    "description": DESC,
    "hashtags": ["T1", "Faker", "Oner", "Keria", "Zeus", "Roach", "Peanut", "Untara", "LCK", "英雄聯盟", "MecchaChameleon", "T1實況"],
    "emphasis": ["生牛肉", "1,000 分", "心理戰", "騙人的吧", "偷看實況", "佩服", "當過兵", "熊博士", "金教練", "掉了", "兩千七百一十一分", "最後一人"],
    "design": (f"v5（Claude Code 依 fix_chameleon_long_v5.md 10 條）：T1 動態畫面 {t1:.1f}s／{total:.1f}s＝{t1 / total * 100:.1f}%；"
               "農場改回同一局（Oner 撐到最後一人、剩約 7 秒被找到）；5 題找人倒數跟旁白 TTS 同步、揭曉在念完「一」之後；"
               "an03 只放原片 995s／1011s 排行；字幕依 T1 燒錄字幕逐句重對、鏡頭外不標選手名。"),
    "facts": [{
        "id": "F1", "level": "official",
        "text": ("T1 官方 YouTube 2026-12-06《페이커의 그림 교실》（idea5zqo020）。農場同一局：890s 剩 3 人（탐색 시간 108）、"
                 "912.6s 擊殺訊息「피넛이 김감독을 찾았다」、913s 剩 1 人、922.0s 탐색 시간 7、922.8s「피넛이 준이을 찾았다」、923.3s 승자 헌터。"
                 "玩具屋排行：995.5s faker 2,319／준이 2,155／Keria 1,933／티모 1,846／김감독 287；1011.3s 티모 2,711／faker 2,606／준이 2,375。"
                 "居酒屋 1129s 擊殺訊息「김감독이 faker을 찾았다」。距離計分規則為從對話推得。"),
        "url": URL,
    }],
    "segments": segments,
}]
if want("plan"):
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE V5 PLAN ->", PLAN, flush=True)
