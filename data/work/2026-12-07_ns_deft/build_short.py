"""製作 NS RedForce Deft 退伍首播（hTlxO8fb_gU）9:16 原聲繁中短片：
- 100% 保留原聲（mode: highlight、bgm: none、auto_sfx: false、零 AI 旁白）
- 不剪零碎：僅 2 個完整不斷裂大段（33.58s 時光之杖＋三星股神明牌 → 23.30s Smeb 騙練聯盟戰棋休假，總長 56.88s ≤58s）
- 全片繁中台灣電競用語翻譯，並裁除原片底部燒錄韓文字幕避免雙層字幕
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SRC = ROOT / "data" / "work" / "hTlxO8fb_gU.mp4"
WORK = ROOT / "data" / "work" / "2026-12-07_ns_deft"
STACK_DIR = WORK / "stack"
STACK_DIR.mkdir(parents=True, exist_ok=True)
COV_DIR = ROOT / "data" / "cards" / "2026-12-07_ns_deft"
COV_DIR.mkdir(parents=True, exist_ok=True)
URL = "https://www.youtube.com/watch?v=hTlxO8fb_gU"
CREDIT = "NS RedForce 官方 YouTube（2026-12-03）"

W, H = 1080, 1920
GAME_Y, GAME_H = 245, 720
CAM_W, CAM_H = 620, 410
CAM_Y = GAME_Y + GAME_H + 18  # 983..1393


def render_subshot(t0: float, t1: float, mode: str, game, cam, out_mp4: Path):
    dur = t1 - t0
    frames = max(1, round(dur * 30))
    if mode == "stack":
        gx, gy, gw, gh = game
        cx, cy, cw, ch = cam
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.22[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:flags=lanczos,eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.6:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
    elif mode == "fit_wide":
        px, py, pw, ph = game
        target_h = int(round(W * ph / pw / 2)) * 2
        py_top = max(280, (1380 - target_h) // 2 + 120)
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.24[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{target_h}:flags=lanczos,"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{py_top},format=yuv420p[v]"
        )
    else:  # portrait close-up (Deft centered, cropped cleanly above bottom Korean subs!)
        px, py, pw, ph = game
        target_h = 980
        py_top = 300
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.22[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{target_h}:force_original_aspect_ratio=increase,crop={W}:{target_h},"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{py_top},format=yuv420p[v]"
        )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur + 0.15:.3f}", "-i", str(SRC),
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-frames:v", str(frames), "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ], check=True)


def build_block(name: str, t_start: float, t_end: float, shots: list, out_mp4: Path):
    tmp_dir = STACK_DIR / f"_tmp_{name}"
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, (a, b, m, g, c) in enumerate(shots):
        p = tmp_dir / f"s{i:02d}.mp4"
        render_subshot(a, b, m, g, c, p)
        parts.append(p)
    lst = tmp_dir / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    v_out = tmp_dir / "v.mp4"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(v_out)], check=True)
    dur = t_end - t_start
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(v_out),
        "-ss", f"{t_start:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ], check=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"BUILT BLOCK {name}: {out_mp4} ({dur:.2f}s)")


DEFT_CAM = (1515, 655, 405, 425)

# Block 1: 130.10 - 163.68s (33.58s) — Rod of Ages + Samsung Electronics stock meme!
b1_shots = [
    (130.10, 134.95, "stack", (160, 0, 1260, 820), DEFT_CAM),                  # Queue + Deft cam
    (134.95, 139.52, "portrait", (420, 0, 1080, 860), None),                   # Full-screen Deft (above KR subs)
    (139.52, 142.37, "stack", (160, 0, 1260, 820), DEFT_CAM),                  # Client + Deft cam
    (142.37, 145.13, "portrait", (420, 0, 1080, 860), None),                   # Full-screen Deft ("時光"的含義)
    (145.13, 147.08, "stack", (120, 0, 1260, 820), DEFT_CAM),                  # Champ select + green chat bubble
    (147.08, 149.03, "fit_wide", (120, 40, 1680, 820), None),                  # Samsung stock chart flashback
    (149.03, 151.63, "portrait", (420, 0, 1080, 880), None),                   # Flashback young Deft
    (151.63, 163.68, "portrait", (420, 0, 1080, 880), None),                   # Short-hair Deft laughing!
]
b1_path = STACK_DIR / "b1_roa_samsung_33s.mp4"
build_block("b1", 130.10, 163.68, b1_shots, b1_path)

# Block 2: 53.20 - 76.50s (23.30s) — Smeb tricked Deft into practicing TFT for military leave!
b2_shots = [
    (53.20, 56.97, "fit_wide", (0, 120, 1920, 840), None),                     # Fan donation question
    (56.97, 60.52, "portrait", (420, 0, 1080, 860), None),                     # Full-screen Deft ("我們…沒有")
    (60.52, 70.73, "stack", (180, 0, 1260, 820), DEFT_CAM),                    # ARAM gameplay + Deft cam
    (70.73, 76.50, "portrait", (420, 0, 1080, 860), None),                     # Full-screen Deft ("沒一句有用的")
]
b2_path = STACK_DIR / "b2_smeb_tft_23s.mp4"
build_block("b2", 53.20, 76.50, b2_shots, b2_path)

# Build Cover: Left = Flashback young long-hair Deft (150.5s), Right = Short-hair military-discharge Deft laughing (152.3s)
def grab(t: float) -> Image.Image:
    p = STACK_DIR / f"_cov_{int(t*10)}.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1", str(p)], check=True)
    im = Image.open(p).convert("RGB")
    p.unlink(missing_ok=True)
    return im

im_old = grab(150.5).crop((480, 0, 1440, 880))
im_new = grab(152.3).crop((460, 0, 1420, 860))

canvas = Image.new("RGB", (W, H), (14, 22, 34))
bg = ImageEnhance.Brightness(im_new.resize((W, H), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(24))).enhance(0.40)
canvas.paste(bg, (0, 0))

def fit_box(im: Image.Image, tw: int, th: int) -> Image.Image:
    sw, sh = im.size
    s = max(tw / sw, th / sh)
    nw, nh = int(round(sw * s)), int(round(sh * s))
    im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
    x0, y0 = (nw - tw) // 2, (nh - th) // 2
    return im2.crop((x0, y0, x0 + tw, y0 + th))

canvas.paste(fit_box(im_old, 540, 740), (0, 200))
canvas.paste(fit_box(im_new, 540, 740), (540, 200))
d = ImageDraw.Draw(canvas)
d.rectangle([536, 200, 544, 940], fill=(255, 255, 255))
d.rectangle([0, 196, W, 202], fill=(255, 255, 255))
d.rectangle([0, 938, W, 944], fill=(255, 255, 255))
cov_path = COV_DIR / "cover_src.png"
canvas.save(cov_path)
print("BUILT COVER:", cov_path)

# Subtitles (relative to each block's 0.0s, verified against official zh/en/ko subs!)
b1_subs = [
    [0.0, 2.2, "說真的，這個當兵…"],
    [2.2, 4.8, "去過的人，真的有資格炫耀！"],
    [4.9, 7.0, "當兵真的是人生成就"],
    [7.0, 9.4, "大家都要帶著自豪感生活"],
    [9.4, 12.2, "LOL 裡不是有件裝備叫「時光之杖」嗎？"],
    [12.2, 15.0, "我終於懂了「時光」的含義…"],
    [15.0, 16.9, "（粉絲問）買三星電子了嗎？"],
    [17.0, 19.0, "（回顧）別斗內了，每人買一股三星電子吧"],
    [19.0, 21.5, "這樣…總有一天會變有錢吧？"],
    [21.6, 22.9, "（網民：他真的叫我們買了😭）"],
    [22.9, 26.2, "所以我在部隊裡收到超多私訊"],
    [26.2, 29.8, "問「下一支股票買什麼？」叫我報明牌！"],
    [29.8, 31.2, "我怎麼會知道啦哈哈！"],
    [31.2, 33.5, "要是知道，我早就自己買了～"],
]

b2_subs = [
    [0.0, 3.8, "（粉絲斗內）好奇兩年了，真的有戰棋休假嗎？"],
    [3.8, 7.3, "有些部隊有聯盟戰棋休假，但我們…沒有"],
    [7.3, 11.1, "入伍前 Smeb 哥說，戰棋打得好會給休假"],
    [11.3, 13.8, "我還特別練了才進去！"],
    [15.2, 17.5, "（比賽中）啊這是什麼…"],
    [17.5, 19.3, "結果根本沒戰棋休假！"],
    [19.3, 23.2, "Smeb 哥說的話裡，沒有一句有用的！"],
]

plan = [
    {
        "id": "youtube:hTlxO8fb_gU@130.1",
        "series": "lck_news",
        "length_class": "B",
        "ab": {"E1": "A", "E2": "B", "E3": "A"},
        "style": "gaming",
        "mode": "highlight",
        "look": "classic",
        "layout": "fill",
        "zoom": 1.0,
        "orig_volume": 1.0,
        "bgm": "none",
        "auto_sfx": False,
        "loop": True,
        "progress_bar": False,
        "loudness": -14,
        "loudnorm": "linear",
        "sub_font": "rounded",
        "sub_size": 60,
        "sub_margin": 390,
        "title_anim": False,
        "title_y": 0.030,
        "credit_y": 0.870,
        "title": "Deft退伍首播|被當股神問明牌",
        "url": "data/work/2026-12-07_ns_deft/stack/b1_roa_samsung_33s.mp4",
        "source_url": URL,
        "credit": CREDIT,
        "yt_title": "退伍終於懂「時光之杖」！Deft 被當股神狂問下一支明牌，還吐槽被 Smeb 騙去練聯盟戰棋！ #Shorts",
        "description": "NS RedForce 官方 YouTube（2026-12-03）釋出 Deft 退伍回歸後首次開台精華《안녕하세요농심데프트임미다잘부탁드림미다》（已破 154 萬觀看）！\n\n頂著清爽退伍平頭的 Deft 首播金句連發：\n・先認真感嘆「去當過兵的人真的有資格炫耀！LOL 裡的『時光之杖』，我終於懂了『時光』的含義…」\n・因為入伍前曾開玩笑叫粉絲別斗內去買一股三星電子，結果當兵期間竟收到一堆私訊問他「下一支股票買什麼」，讓他笑回「我怎麼會知道啦，知道我早就自己買了！」\n・最後還哀怨自爆入伍前被 Smeb 哥騙說軍中有「聯盟戰棋（TFT）休假」，特別練了才進去，結果根本沒有，「Smeb 哥的話裡沒一句有用的！」\n\n※ 本片僅為選手實況趣聞翻譯，不構成任何投資建議；全程 100% 保留 NS RedForce 官方韓文原聲，補上繁體中文翻譯。\n\n延伸看：T1《Faker 的繪畫教室》7 分鐘完整原聲翻譯長片\n訂閱熊博士，每天 1 分鐘追 2027 LCK 選手實況與轉會焦點！",
        "hashtags": [
            "Shorts",
            "Deft",
            "NSRedForce",
            "農心",
            "LCK",
            "英雄聯盟",
            "LOL",
            "Smeb",
            "時光之杖",
            "電競",
        ],
        "emphasis": [
            "時光之杖",
            "三星電子",
            "報明牌",
            "自己買了",
            "聯盟戰棋",
            "Smeb",
            "沒一句有用的",
        ],
        "cover": {
            "image": "data/cards/2026-12-07_ns_deft/cover_src.png",
            "text": "Deft退伍首播|被當股神問明牌",
            "tag": "LCK快報",
            "tag_color": "E11D48",
        },
        "design": "NS RedForce Deft 退伍首播（154 萬觀看爆款）：100% 保留原聲（mode: highlight、bgm: none、auto_sfx: false）、不剪零碎（僅 2 個完整連續大段：33.58s 時光之杖＋三星股神明牌 → 23.30s Smeb 騙練戰棋休假，總長 56.88s ≤58s），直式特寫完整裁除原片底端韓字、遊戲段上下分割放大 Deft 視訊框；classic＋rounded 60px 白字黑框無黑底繁中字幕，第 43 秒附 E1=A 訂閱鉤子。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "NS RedForce 官方 YouTube 於 2026-12-03 上傳 Deft 首播精華《안녕하세요농심데프트임미다잘부탁드림미다》（hTlxO8fb_gU，2026-11-25 直播），內建官方韓／英／中／越字幕；130.1–163.68s 談當兵成就、時光之杖與三星電子明牌玩笑；53.2–76.5s 談入伍前聽 Smeb 說有戰棋休假而練習但部隊沒有。",
                "url": URL,
            }
        ],
        "segments": [
            {
                "url": "data/work/2026-12-07_ns_deft/stack/b1_roa_samsung_33s.mp4",
                "start": 0.0,
                "end": 33.58,
                "transition": "cut",
                "note": "原片 130.10–163.68s 完整不斷裂：當兵人生成就→懂了時光之杖→回顧叫粉絲買三星電子→部隊被狂問下一支股票明牌笑回知道早自己買了",
                "source_text": "見 subs（對齊官方中英韓三語字幕）",
                "subs": b1_subs,
            },
            {
                "url": "data/work/2026-12-07_ns_deft/stack/b2_smeb_tft_23s.mp4",
                "start": 0.0,
                "end": 23.30,
                "transition": "cut",
                "note": "原片 53.20–76.50s 完整不斷裂：粉絲問聯盟戰棋休假→Deft 吐槽入伍前聽 Smeb 哥的話練了才去結果根本沒有",
                "source_text": "見 subs（對齊官方中英韓三語字幕）",
                "subs": b2_subs,
                "callout": {
                    "text": "追2027 LCK訂閱熊博士",
                    "at": 11.0,
                    "dur": 3.5,
                    "color": "E11D48",
                    "y": 0.815,
                },
            },
        ],
    }
]

plan_path = ROOT / "data" / "plans" / "2026-12-07_ns-deft-short.json"
plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE PLAN:", plan_path)
