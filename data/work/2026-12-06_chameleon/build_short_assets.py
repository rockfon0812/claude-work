"""為《Faker 的繪畫教室》9:16 Shorts 建立兩段完整連續的直式上下分割素材（原聲 100% 不斷裂）
並產出 data/plans/2026-12-06_t1-chameleon-short.json 與 Shorts 封面底圖 cover_src.png。
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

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
CAM_Y = GAME_Y + GAME_H + 20  # 985..1385, subtitles sit cleanly at y=1415..1540 (sub_margin=385)


def render_subshot(t0: float, t1: float, mode: str, game, cam, out_mp4: Path):
    """只做畫面 1080x1920 30fps（不含聲音，聲音最後由整段原片一次無縫貼上，確保零接點斷音）。"""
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
    else:  # portrait close-up (full-screen Oner face)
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
    """把各自然分鏡的 1080x1920 畫面串接，再直接貼上原片 [t_start, t_end] 完整未切斷的原聲！"""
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
    # 直接從原片 [t_start, t_end] 一次切出完整不斷裂的音軌合進去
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


# Block 1: 934.00 - 966.50s (32.50s) — Roach Blue Robot + Faker laughing + Oner Blue Dice
block1_shots = [
    (934.00, 940.90, "stack", (130, 100, 1050, 700), (1210, 540, 710, 480)),  # Robot left + Big Faker right
    (940.90, 945.20, "stack", (320, 40, 1260, 840), (1450, 690, 470, 390)),   # Toy room dice + Faker BR
    (945.20, 954.13, "stack", (340, 30, 1260, 840), (0, 700, 470, 380)),      # Oner POV dice + Oner BL
    (954.13, 956.28, "stack", (320, 100, 1260, 840), (1450, 700, 470, 380)),  # Robot mid + Oner BR!
    (956.28, 966.50, "stack", (400, 80, 1260, 840), (0, 680, 490, 400)),      # Robot close-up + Oner BL laughing
]
b1_path = STACK_DIR / "b1_robot_32s.mp4"
build_block("b1", 934.00, 966.50, block1_shots, b1_path)

# Block 2: 903.50 - 928.55s (25.05s) — User's t=911s Farm Cow & Hay Gnome + Oner stream sniping!
block2_shots = [
    (903.50, 913.53, "stack", (120, 20, 1290, 860), (1470, 700, 450, 380)),   # Keria POV cow + hay gnome + Keria BR
    (913.53, 917.55, "stack", (320, 60, 1260, 840), (1490, 720, 430, 360)),   # Oner dirt mound + Peanut BR
    (917.55, 919.48, "stack", (280, 40, 1260, 840), (1240, 710, 440, 370)),   # Faker POV circus + Faker cam
    (919.48, 924.38, "stack", (280, 60, 1260, 840), (0, 720, 450, 360)),      # Oner dirt mound caught + Oner BL
    (924.38, 928.55, "portrait", (420, 0, 1080, 900), None),                  # Full-screen Oner face!
]
b2_path = STACK_DIR / "b2_farm_25s.mp4"
build_block("b2", 903.50, 928.55, block2_shots, b2_path)

# Build clean cover_src.png from 937.2s (Robot top + Faker huge smile bottom-ish, top half uncluttered so cover text sits cleanly at 0.50-0.76!)
cover_dir = ROOT / "data" / "cards" / "2026-12-06_chameleon_short"
cover_dir.mkdir(parents=True, exist_ok=True)
raw_cov = cover_dir / "raw_937.png"
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "937.2", "-i", str(SRC), "-frames:v", "1", str(raw_cov)], check=True)
im = Image.open(raw_cov).convert("RGB")
# Make a clean 1080x1920 cover base: top 0..980 = Robot armchair zoomed, bottom 980..1920 = Faker laughing big!
# Wait: cover.py puts big text at y=0.50..0.76 (960..1460), so put Robot at top (0..920) and Faker's smiling face at 1280..1920?
# Even better: top half 0..1000 = Robot + Faker side-by-side or Robot big at top (y=120..960), Faker big smiling at bottom?
# Check cover.py spec: "人物／主體放在上半到中段；大字放在 0.50–0.76 高度"
# So put Faker smiling HUGE in upper-right and Robot HUGE in upper-left (both in y=0..1120), blurred dark bottom for big text!
canvas = Image.new("RGB", (W, H), (14, 22, 34))
# Background blurred robot room
bg = im.crop((130, 80, 1180, 820)).resize((W, H), Image.Resampling.LANCZOS)
from PIL import ImageFilter, ImageEnhance
bg = ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(24))).enhance(0.45)
canvas.paste(bg, (0, 0))
# Top-left & Top-right clean split in upper half (y=190..1010, height 820)
robot_crop = im.crop((240, 140, 1040, 860)).resize((540, 740), Image.Resampling.LANCZOS)
faker_crop = im.crop((1280, 510, 1920, 1080)).resize((540, 740), Image.Resampling.LANCZOS)
canvas.paste(robot_crop, (0, 200))
canvas.paste(faker_crop, (540, 200))
# Subtle white divider line between the two
from PIL import ImageDraw
d = ImageDraw.Draw(canvas)
d.rectangle([536, 200, 544, 940], fill=(255, 255, 255))
d.rectangle([0, 196, W, 202], fill=(255, 255, 255))
d.rectangle([0, 938, W, 944], fill=(255, 255, 255))
cover_src = cover_dir / "cover_src.png"
canvas.save(cover_src)
raw_cov.unlink(missing_ok=True)
print("BUILT COVER SRC:", cover_src)

# Generate Shorts Plan JSON (2 unbroken blocks = 57.55s, 100% original audio!)
b1_subs = [
    [1.6, 5.8, "（Faker）金教練真的超好笑哈哈哈"],
    [6.5, 9.1, "哇分數 400！怎麼這麼高，不對吧？"],
    [9.1, 10.3, "喔耶 500 分！"],
    [10.3, 13.0, "（Faker）Oner 也藏得很不錯耶哈哈"],
    [13.4, 15.0, "（Untara）Oner 這把真的服了"],
    [15.0, 16.1, "（Oner）這把還不錯吧？"],
    [16.1, 17.6, "（Untara）這把真的給你第一名！"],
    [17.6, 19.6, "（Oner）我終於幹成一件大事了！"],
    [19.8, 22.2, "（Oner）但金教練真的有夠好笑"],
    [22.3, 26.5, "（Oner）這到底怎麼想出來的啦！"],
    [26.6, 29.2, "（Oner）哇這個人真的太扯了哈哈哈"],
    [29.8, 32.4, "（Oner）我真的超佩服這位哥！"],
]

b2_subs = [
    [0.1, 1.8, "（Keria）在哪裡在哪裡？"],
    [1.9, 4.3, "（Keria）該不會是你吧？"],
    [4.3, 6.5, "（Keria）超傻眼，我剛居然找不到？"],
    [6.5, 8.3, "（Keria）真的假的？這騙人的吧？"],
    [8.3, 10.3, "（Keria）哇這真的太誇張了！"],
    [10.3, 12.3, "（Peanut）Oner 這個更離譜！"],
    [12.3, 14.3, "（Peanut）金教練比較難找"],
    [14.3, 15.7, "（Zeus）這居然找不到喔？"],
    [15.7, 16.7, "（Oner）好，這把穩了…"],
    [16.7, 18.0, "（Peanut）啊就是這個這個這個！"],
    [18.0, 20.1, "（Peanut）喔抓到了抓到了！"],
    [20.7, 22.7, "（Oner）啊等一下，旺乎哥…"],
    [22.7, 25.0, "（Oner）你偷看實況（看台）啦！！"],
]

short_plan = [
    {
        "id": "youtube:idea5zqo020@934.0",
        "series": "t1_live",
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
        "sub_font": "huninn",
        "sub_size": 62,
        "sub_margin": 390,
        "title_anim": False,
        "title_y": 0.030,
        "credit_y": 0.870,
        "title": "T1躲貓貓笑瘋|Faker繪畫教室",
        "url": "data/work/2026-12-06_chameleon/short_stack/b1_robot_32s.mp4",
        "source_url": URL,
        "credit": CREDIT,
        "yt_title": "金教練變身藍白機器人笑瘋 Faker！Keria 貼臉找不到乳牛崩潰，Oner 怒喊：旺乎哥看台啦！ #Shorts",
        "description": "T1 官方 2026 年 12 月 6 日最新實況精華《페이커의 그림 교실》（Faker 的繪畫教室）原聲繁中翻譯精華！\n\n玩《Mecha Chameleon》塗色偽裝躲貓貓：金教練 Roach 完美化身藍白機器人並排坐沙發，笑瘋 Faker 與 Oner；農場地圖 Keria 貼臉找不到乳牛與小精靈崩潰喊「這騙人的吧？」，Oner 趴泥土堆被 Peanut 秒抓當場怒喊「旺乎哥偷看實況啦！」\n\n※ 全程 100% 保留 T1 官方韓文原聲，補上繁體中文翻譯。\n\n延伸看：完整 7 分鐘原聲翻譯長片（含 Faker 變身生牛肉＆「肉」牌貓咪！上架後點左下角相關影片）\n訂閱熊博士，每天 1 分鐘追 T1／LCK 爆笑實況與電競焦點！",
        "hashtags": [
            "Shorts",
            "T1",
            "Faker",
            "Oner",
            "Keria",
            "Zeus",
            "Roach",
            "Peanut",
            "Untara",
            "LCK",
            "英雄聯盟",
            "T1實況",
        ],
        "emphasis": [
            "金教練",
            "第一名",
            "佩服",
            "騙人的吧",
            "偷看實況",
            "看台",
            "Oner",
        ],
        "cover": {
            "image": "data/cards/2026-12-06_chameleon_short/cover_src.png",
            "text": "金教練變機器人|Faker當場笑瘋",
            "tag": "T1實況",
            "tag_color": "22C55E",
        },
        "design": "使用者 2026-12-06 插隊指定：100% 原聲（mode: highlight、bgm: none、auto_sfx: false）、不剪零碎（僅 2 個完整連續大段：32.5s 藍白機器人＋骰子＆25.05s 使用者指定 t=911s 農場乳牛與喊看台，總長 57.55s ≤58s），直式上下分割呈現大畫面偽裝＋大臉反應，粉圓體 70px 白字黑框無黑底繁中字幕放於下方安全帶（sub_margin=380）零疊字零壓臉；第 40 秒附 E1=A 導流長片跳字。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "T1 官方 YouTube 2026-12-06《페이커의 그림 교실》(idea5zqo020)：934–966.5s 金教練 Roach 偽裝藍白機器人並排坐沙發笑瘋 Faker 與 Oner、Oner 偽裝藍骰子；903.5–928.55s 農場地圖 Keria 找不到乳牛與小精靈喊「騙人的吧」、Oner 被 Peanut 秒抓喊「旺乎哥偷看實況啦」。",
                "url": URL,
            }
        ],
        "segments": [
            {
                "url": "data/work/2026-12-06_chameleon/short_stack/b1_robot_32s.mp4",
                "start": 0.0,
                "end": 32.50,
                "transition": "cut",
                "note": "原片 934.00–966.50s 完整不斷裂原聲＋自然分鏡直式上下分割：Roach 藍白機器人笑瘋 Faker → Oner 藍骰子 → Oner 狂讚佩服",
                "source_text": "見 subs（對齊官方燒錄韓英字幕與原音）",
                "subs": b1_subs,
            },
            {
                "url": "data/work/2026-12-06_chameleon/short_stack/b2_farm_25s.mp4",
                "start": 0.0,
                "end": 25.05,
                "transition": "cut",
                "note": "原片 903.50–928.55s（含 t=911s）完整不斷裂原聲＋直式上下分割：Keria 找不到乳牛崩潰 → Oner 泥土堆被 Peanut 秒抓怒喊看台",
                "source_text": "見 subs（對齊官方燒錄韓英字幕與原音）",
                "subs": b2_subs,
                "callout": {
                    "text": "完整7分鐘點左下角",
                    "at": 10.5,
                    "dur": 3.5,
                    "color": "22C55E",
                    "y": 0.815,
                },
            },
        ],
    }
]

out_plan = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-short.json"
out_plan.write_text(json.dumps(short_plan, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE SHORT PLAN:", out_plan)
