"""建立《Faker 的繪畫教室》額外 2 支不同場次 9:16 Shorts（100% 原聲、不剪零碎、繁中翻譯）：
- Short #2（meme + rounded，46.15s，2 大段）：居酒屋 Faker「肉」牌貓咪掉漆破功 ＋ 廚房 Faker 生牛肉神隱
- Short #3（news + wenkai，46.16s，1 整段不斷切）：廚房 Keria 狂刷破千分 ＋ Oner 變身天花板窗簾＆Zeus
並追加為 data/plans/2026-12-06_t1-chameleon-short.json 的第 2、3 項（保留第 1 項不動）。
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
SRC = ROOT / "data" / "work" / "idea5zqo020.mp4"
WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
STACK_DIR = WORK / "short_stack"
STACK_DIR.mkdir(parents=True, exist_ok=True)
URL = "https://www.youtube.com/watch?v=idea5zqo020"
CREDIT = "T1 官方 YouTube（2026-12-06）"

W, H = 1080, 1920
GAME_Y = 245
GAME_H = 720
CAM_W = 660
CAM_H = 400
CAM_Y = GAME_Y + GAME_H + 20  # 985..1385


def render_subshot(t0: float, t1: float, mode: str, game, cam, out_mp4: Path):
    dur = t1 - t0
    frames = max(1, round(dur * 30))
    if mode == "stack":
        gx, gy, gw, gh = game
        cx, cy, cw, ch = cam
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.20[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:flags=lanczos,eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.6:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
    elif mode == "wide":
        # Wide centerpiece (e.g. Oner + Keria side-by-side laughing or Scoreboard close-up)
        px, py, pw, ph = game
        target_h = 840
        py_top = 360
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.22[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{target_h}:force_original_aspect_ratio=increase,crop={W}:{target_h},"
            f"eq=brightness=0.03:contrast=1.06,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{py_top},format=yuv420p[v]"
        )
    else:  # portrait close-up
        px, py, pw, ph = game
        target_h = 980
        py_top = 310
        fc = (
            f"[0:v]fps=30,split=2[a][b];"
            f"[a]crop={pw}:{ph}:{px}:{py},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.20[bg];"
            f"[b]crop={pw}:{ph}:{px}:{py},scale={W}:{target_h}:force_original_aspect_ratio=increase,crop={W}:{target_h},"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[fg];"
            f"[bg][fg]overlay=0:{py_top},format=yuv420p[v]"
        )
    cmd = [
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur + 0.15:.3f}", "-i", str(SRC),
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-frames:v", str(frames), "-r", "30",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def build_block(name: str, t_start: float, t_end: float, shots: list, out_mp4: Path):
    tmp_dir = STACK_DIR / f"_tmp_{name}"
    shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    part_files = []
    for idx, (a, b, mode, game, cam) in enumerate(shots):
        p = tmp_dir / f"s{idx:02d}.mp4"
        render_subshot(a, b, mode, game, cam, p)
        part_files.append(p)
    lst = tmp_dir / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in part_files), encoding="utf-8")
    v_concat = tmp_dir / "v.mp4"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(v_concat)], check=True)
    dur = t_end - t_start
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-i", str(v_concat),
        "-ss", f"{t_start:.3f}", "-t", f"{dur:.3f}", "-i", str(SRC),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", str(out_mp4),
    ], check=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    print(f"BUILT BLOCK {name}: {out_mp4} ({dur:.2f}s)")


def grab_frame(t: float) -> Image.Image:
    tmp = STACK_DIR / f"_cov_{int(t * 10)}.png"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB")
    tmp.unlink(missing_ok=True)
    return im


def make_split_cover(left_im: Image.Image, right_im: Image.Image, bg_im: Image.Image, out_path: Path):
    canvas = Image.new("RGB", (W, H), (14, 22, 34))
    bg = bg_im.resize((W, H), Image.Resampling.LANCZOS)
    bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(24))).enhance(0.42)
    canvas.paste(bg, (0, 0))

    def fit_box(im: Image.Image, tw: int, th: int) -> Image.Image:
        sw, sh = im.size
        s = max(tw / sw, th / sh)
        nw, nh = int(round(sw * s)), int(round(sh * s))
        im2 = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0, y0 = (nw - tw) // 2, (nh - th) // 2
        return im2.crop((x0, y0, x0 + tw, y0 + th))

    canvas.paste(fit_box(left_im, 540, 740), (0, 200))
    canvas.paste(fit_box(right_im, 540, 740), (540, 200))
    d = ImageDraw.Draw(canvas)
    d.rectangle([536, 200, 544, 940], fill=(255, 255, 255))
    d.rectangle([0, 196, W, 202], fill=(255, 255, 255))
    d.rectangle([0, 938, W, 944], fill=(255, 255, 255))
    canvas.save(out_path)
    print("BUILT COVER:", out_path)


# ========== SHORT #2: Faker Cat Signboard (Izakaya) + Faker Raw Steak (Kitchen) ==========
s2_b1_shots = [
    (1109.80, 1111.60, "stack", (450, 0, 1020, 880), (1480, 720, 440, 360)),   # Untara POV + BR
    (1111.60, 1113.85, "stack", (500, 0, 920, 860), (1180, 620, 440, 360)),    # Zoomed Cat + Untara mid-R
    (1113.85, 1117.48, "stack", (420, 0, 960, 880), (1220, 680, 440, 360)),    # Faker POV + Faker mid-R
    (1117.48, 1121.05, "stack", (430, 0, 1000, 880), (1460, 690, 460, 390)),   # Keria POV + Keria BR
    (1121.05, 1123.37, "stack", (450, 0, 1020, 880), (0, 700, 460, 380)),      # Oner POV + Oner BL
    (1123.37, 1125.05, "stack", (430, 0, 1000, 880), (1460, 690, 460, 390)),   # Keria POV + Keria BR
    (1125.05, 1127.22, "stack", (260, 20, 1260, 840), (1220, 680, 440, 360)),  # Aerial Faker POV + Faker
    (1127.22, 1131.73, "stack", (420, 0, 960, 880), (1220, 680, 440, 360)),    # Busted! + Faker
    (1131.73, 1137.90, "portrait", (420, 0, 1080, 880), None),                 # Full-screen Faker laughing!
]
s2_b1_path = STACK_DIR / "s2_b1_izakaya_28s.mp4"
build_block("s2_b1", 1109.80, 1137.90, s2_b1_shots, s2_b1_path)

s2_b2_shots = [
    (612.50, 616.25, "stack", (260, 20, 1260, 840), (0, 700, 460, 380)),       # Oner POV chandelier + Oner BL
    (616.25, 623.83, "stack", (180, 20, 1290, 860), (1180, 700, 440, 380)),    # Untara POV lost + Untara mid-R
    (623.83, 625.27, "stack", (320, 120, 1260, 840), (0, 700, 460, 380)),      # Oner POV shelf steak + Oner BL
    (625.27, 627.43, "stack", (420, 100, 1260, 840), (0, 650, 490, 430)),      # Zoomed steak + Oner BL
    (627.43, 628.93, "portrait", (420, 0, 1080, 880), None),                   # Full-screen Oner shock!
    (628.93, 630.55, "portrait", (420, 0, 1080, 880), None),                   # Full-screen Faker grinning!
]
s2_b2_path = STACK_DIR / "s2_b2_steak_18s.mp4"
build_block("s2_b2", 612.50, 630.55, s2_b2_shots, s2_b2_path)

# Short #2 Cover
cov_dir = ROOT / "data" / "cards" / "2026-12-06_chameleon_short"
cov_dir.mkdir(parents=True, exist_ok=True)
f1114 = grab_frame(1114.5)
f1133 = grab_frame(1133.2)
make_split_cover(
    f1114.crop((470, 55, 1340, 900)),
    f1133.crop((460, 30, 1440, 860)),
    f1114.crop((300, 0, 1600, 900)),
    cov_dir / "s2_cover_src.png",
)

# ========== SHORT #3: Kitchen Keria 1,000 pts + Oner Ceiling Curtain & Zeus ==========
s3_b1_shots = [
    (565.17, 570.25, "stack", (140, 20, 1290, 860), (1460, 690, 460, 390)),    # Keria tabletop farming pts + Keria BR
    (570.25, 573.88, "wide", (120, 0, 1680, 1020), None),                      # Oner + Keria laughing side-by-side!
    (573.88, 577.02, "wide", (0, 80, 1280, 820), None),                        # Scoreboard #1 Keria 910->934!
    (577.02, 579.77, "stack", (200, 20, 1260, 840), (1180, 700, 440, 380)),    # Peanut shocked + Peanut mid-R
    (579.77, 583.68, "stack", (260, 20, 1260, 840), (1220, 690, 440, 380)),    # Faker POV table + Faker mid-R
    (583.68, 597.18, "stack", (180, 20, 1290, 860), (1460, 690, 460, 390)),    # Keria busted + Peanut hiding + Keria BR
    (597.18, 603.60, "stack", (260, 20, 1260, 840), (0, 700, 460, 380)),       # Oner ceiling curtain reveal + Oner BL
    (603.60, 605.45, "stack", (260, 20, 1260, 840), (1460, 690, 460, 390)),    # Keria looking up + Keria BR
    (605.45, 611.33, "stack", (260, 20, 1260, 840), (0, 700, 460, 380)),       # Oner holding head + Zeus hiding + Oner BL
]
s3_b1_path = STACK_DIR / "s3_b1_kitchen1k_46s.mp4"
build_block("s3_b1", 565.17, 611.33, s3_b1_shots, s3_b1_path)

# Short #3 Cover: #1 Keria 934 Scoreboard (left) + Oner & Keria laughing hysterically (right)
f576 = grab_frame(576.0)
f570 = grab_frame(570.5)
make_split_cover(
    f576.crop((0, 110, 820, 780)),
    f570.crop((240, 0, 1660, 1020)),
    f570.crop((200, 0, 1700, 1000)),
    cov_dir / "s3_cover_src.png",
)

# ========== Append Short #2 and Short #3 to existing plan (preserving #1!) ==========
plan_path = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-short.json"
plans = json.loads(plan_path.read_text(encoding="utf-8"))
item1 = plans[0]

item2 = {
    "id": "youtube:idea5zqo020@1109.8",
    "series": "t1_live",
    "length_class": "B",
    "ab": {"E1": "A", "E2": "B", "E3": "A"},
    "style": "gaming",
    "mode": "highlight",
    "look": "meme",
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
    "title": "Faker神級偽裝|肉牌貓咪與生牛肉",
    "url": "data/work/2026-12-06_chameleon/short_stack/s2_b1_izakaya_28s.mp4",
    "source_url": URL,
    "credit": CREDIT,
    "yt_title": "這根本玩成精！Faker 變身居酒屋「肉」牌貓咪，結果頭頂掉漆破功；下一秒變「生牛肉」就在腳邊！ #Shorts",
    "description": "T1 官方 2026 年 12 月 6 日實況精華《페이커의 그림 교실》（Faker 的繪畫教室）原聲繁中翻譯第 2 彈！\n\n這支收錄 Faker 兩場最離譜的神級偽裝：\n・居酒屋地圖：Faker 完美融入「肉 居酒屋」貓咪招牌，全員看傻喊「李相赫太扯了吧！根本玩成精了」，結果竟因為頭頂油漆突然掉漆破功，只能笑著認栽「原本完美無缺的說」！\n・廚房大廳：Untara 找人找到崩潰喊沒頭緒，隊友直接指著他腳前暗架上的「生牛肉」——竟然就是 Faker 本人！\n\n※ 全程 100% 保留 T1 官方韓文原聲，補上繁體中文翻譯。\n\n延伸看：完整 7 分鐘原聲翻譯長片（含金教練藍白機器人＆農場乳牛！點左下角相關影片）\n訂閱熊博士，每天 1 分鐘追 T1／LCK 爆笑實況！",
    "hashtags": ["Shorts", "T1", "Faker", "Oner", "Keria", "Untara", "LCK", "英雄聯盟", "T1實況"],
    "emphasis": ["李相赫", "玩成精", "超神", "油漆", "完美無缺", "生牛肉", "怎麼找得到"],
    "cover": {
        "image": "data/cards/2026-12-06_chameleon_short/s2_cover_src.png",
        "text": "Faker變肉招牌|掉漆當場破功",
        "tag": "T1實況",
        "tag_color": "22C55E",
    },
    "design": "Short #2（與 #1 不同場次、零重疊）：look meme（白條黑字）＋rounded 60px 白字黑框無黑底字幕；100% 原聲零旁白零多餘配樂；僅 2 個完整不斷裂大段（28.1s 居酒屋貓咪招牌掉漆 → 18.05s 廚房生牛肉揭曉，總長 46.15s）。",
    "facts": [
        {
            "id": "F1",
            "level": "official",
            "text": "T1 官方 YouTube 2026-12-06《페이커의 그림 교실》(idea5zqo020)：1109.8–1137.9s 居酒屋地圖 Faker 偽裝肉字貓咪招牌後因頭頂掉漆被發現；612.5–630.55s 廚房大廳 Faker 偽裝生牛肉藏在暗架上。",
            "url": URL,
        }
    ],
    "segments": [
        {
            "url": "data/work/2026-12-06_chameleon/short_stack/s2_b1_izakaya_28s.mp4",
            "start": 0.0,
            "end": 28.10,
            "transition": "cut",
            "note": "原片 1109.80–1137.90s 完整不斷裂：Faker 變身居酒屋肉牌貓咪壁畫→全隊驚呼→頭頂掉漆被抓自嘲",
            "source_text": "見 subs",
            "subs": [
                [1.7, 4.8, "（眾人）喂！李相赫那什麼鬼啦哈哈！"],
                [4.8, 7.6, "喂李相赫太扯了吧！根本玩成精了！"],
                [7.7, 11.4, "（Keria）哇這什麼啦？相赫哥超神耶！"],
                [11.5, 13.5, "（Oner）這把真的畫超好"],
                [13.5, 15.8, "（Keria）這怎麼找？我絕對找不到"],
                [16.0, 18.0, "（被發現了！）啊全被抓包了！"],
                [19.8, 21.8, "喔抓到了？什麼情況？"],
                [21.8, 25.4, "（Faker）啊我頭上油漆突然掉了啦…"],
                [25.4, 28.0, "（Faker）原本完美無缺的說，完蛋了"],
            ],
        },
        {
            "url": "data/work/2026-12-06_chameleon/short_stack/s2_b2_steak_18s.mp4",
            "start": 0.0,
            "end": 18.05,
            "transition": "cut",
            "note": "原片 612.50–630.55s 完整不斷裂：Untara 找無人崩潰→腳前揭曉 Faker 生牛肉→Oner 傻眼 Faker 燦笑",
            "source_text": "見 subs",
            "subs": [
                [0.8, 3.8, "（Oner）義真哥多待一下，讓我逆轉！"],
                [3.9, 6.5, "（Untara）我真的完全沒頭緒耶"],
                [6.5, 9.2, "（Untara）讓我看看藏哪，得抓點感覺"],
                [9.2, 11.2, "（Untara）到底在哪裡？"],
                [11.4, 14.0, "就在你腳前面！正前面那個！"],
                [14.0, 15.2, "（Faker 偽裝）生牛肉！"],
                [15.2, 18.0, "（Oner）喂，那塊生牛肉怎麼找得到啦！"],
            ],
            "callout": {
                "text": "完整7分鐘點左下角",
                "at": 5.5,
                "dur": 3.5,
                "color": "22C55E",
                "y": 0.815,
            },
        },
    ],
}

item3 = {
    "id": "youtube:idea5zqo020@565.2",
    "series": "t1_live",
    "length_class": "B",
    "ab": {"E1": "A", "E2": "B", "E3": "A"},
    "style": "gaming",
    "mode": "highlight",
    "look": "news",
    "layout": "fill",
    "zoom": 1.0,
    "orig_volume": 1.0,
    "bgm": "none",
    "auto_sfx": False,
    "loop": True,
    "progress_bar": False,
    "loudness": -14,
    "loudnorm": "linear",
    "sub_font": "wenkai",
    "sub_size": 60,
    "sub_margin": 390,
    "title_anim": False,
    "title_y": 0.030,
    "credit_y": 0.870,
    "title": "Keria狂刷破千分|Oner變身窗簾",
    "url": "data/work/2026-12-06_chameleon/short_stack/s3_b1_kitchen1k_46s.mp4",
    "source_url": URL,
    "credit": CREDIT,
    "yt_title": "把鬼當肥羊刷破 1,000 分！Keria 才剛得意就被抓，抬頭驚見 Oner 變身天花板窗簾！ #Shorts",
    "description": "T1 官方 2026 年 12 月 6 日實況精華《페이커의 그림 교실》（Faker 的繪畫教室）原聲繁中翻譯第 3 彈！\n\n廚房大廳整段一刀不剪：Keria 偽裝餐桌水果貼臉狂刷分數衝破 1,000 分，全隊傻眼「完全把鬼當肥羊刷」，結果 Keria 剛開口講解「通常都會看桌子底下吧」下一秒當場被抓！轉頭切視角才發現 Oner 竟然變身黃藍窗簾高掛天花板，旁邊還藏著 Zeus，鬼直接從正下方走過去完全沒看到！\n\n※ 全程 100% 保留 T1 官方韓文原聲，補上繁體中文翻譯。\n\n延伸看：完整 7 分鐘原聲翻譯長片（含金教練藍白機器人＆Faker 貓咪招牌！點左下角相關影片）\n訂閱熊博士，每天 1 分鐘追 T1／LCK 爆笑實況！",
    "hashtags": ["Shorts", "T1", "Keria", "Oner", "Zeus", "Faker", "Peanut", "LCK", "英雄聯盟", "T1實況"],
    "emphasis": ["1,000 分", "肥羊", "嚇死我", "Oner 超強", "Zeus"],
    "cover": {
        "image": "data/cards/2026-12-06_chameleon_short/s3_cover_src.png",
        "text": "Keria狂刷破千分|Oner笑到抱頭",
        "tag": "T1實況",
        "tag_color": "22C55E",
    },
    "design": "Short #3（與 #1/#2 零重疊）：look news（紅條白字）＋wenkai 60px 白字黑框無黑底字幕；100% 原聲零旁白零多餘配樂；全片僅 1 個完全不斷裂的 46.16 秒連續長鏡頭（廚房大廳 Keria 刷破千分→立旗被抓→Oner 變窗簾與 Zeus）。",
    "facts": [
        {
            "id": "F1",
            "level": "official",
            "text": "T1 官方 YouTube 2026-12-06《페이커의 그림 교실》(idea5zqo020)：565.17–611.33s 廚房大廳 Keria 分數逼近破千、剛說通常看桌下即被抓，Oner 偽裝黃藍窗簾高掛牆上、Zeus 躲在旁未被發現。",
            "url": URL,
        }
    ],
    "segments": [
        {
            "url": "data/work/2026-12-06_chameleon/short_stack/s3_b1_kitchen1k_46s.mp4",
            "start": 0.0,
            "end": 46.16,
            "transition": "cut",
            "note": "原片 565.17–611.33s 單一完整不斷裂鏡頭：Keria 刷破千分＋Oner/Keria 狂笑＋Keria 立旗被抓＋Oner 變天花板窗簾",
            "source_text": "見 subs",
            "subs": [
                [0.2, 4.8, "（Keria 躲餐桌貼臉狂刷分數…）"],
                [5.1, 8.6, "（Oner＆Keria 笑瘋）看這裡這裡！"],
                [8.7, 12.0, "（Oner）你看 Keria 分數，快破千了！"],
                [12.0, 13.8, "（Peanut）喂，1,000 分？！"],
                [13.8, 16.6, "怎麼可能拿到 1,000 分啦哈哈"],
                [16.8, 19.0, "完全把鬼當肥羊在刷耶"],
                [19.0, 21.4, "（Keria）通常會先看桌子底下吧"],
                [21.5, 23.2, "喔喔嚇死我！（當場被抓）"],
                [23.2, 25.1, "抓到了！抓到一個了！"],
                [25.2, 28.8, "超好笑，旺乎哥這個絕對找不到"],
                [28.8, 30.3, "啊全找到了嗎？"],
                [30.3, 32.0, "我先幫大家把這局拿下來"],
                [32.1, 34.0, "（Keria）Oner 在哪裡啊？"],
                [34.0, 36.2, "（Oner）我就在你們附近啊"],
                [36.3, 39.2, "（Keria）啊這裡是什麼？Oner 超強！"],
                [39.4, 42.2, "這要怎麼抓啦？"],
                [42.4, 45.8, "（Oner 抱頭狂笑）旁邊還有 Zeus 喔！"],
            ],
            "callout": {
                "text": "完整7分鐘點左下角",
                "at": 30.0,
                "dur": 3.5,
                "color": "22C55E",
                "y": 0.815,
            },
        }
    ],
}

plan_path.write_text(json.dumps([item1, item2, item3], ensure_ascii=False, indent=2), encoding="utf-8")
print("UPDATED PLAN WITH 3 SHORTS:", plan_path)
