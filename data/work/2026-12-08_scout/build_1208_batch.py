# 注意（2026-12-08 小修後）：不要整支重跑本檔，末段會用舊內容覆寫 data/plans/2026-12-08_kr-lol.json；kr02 小修以 plan JSON 為準。
"""2026-12-08 每日兩支 Shorts 完整素材建構＋Plan 生成器：
嚴格比照 15/16 PASS 標準直式版面（gartic_v2 幾何：頂部單行大標 title_y=0.02 止於 y=164、主畫面佔滿 y=170..1668、底部出處 credit_y=0.875、底部空區嚴格僅 13%！）：
- Short #1（kr01，t1_live，E1=A／E2=A ~34s／E3=B）：Zeus 總部安頓記（NsNrkN_SqMY）
  - 單機位寬幅人物框填滿 y=170..1668（1080x1498，依前鏡/側鏡實測 Zeus 中心 x 精準置中不裁肩，零底部大片空白！）
  - 單行大標 `Zeus爆Peyz首播彩蛋`（classic＋huninn 62px 白字黑框無黑底，sub_margin=430 落於胸口與餐桌之間不壓臉）
  - 開頭 2.6s 台灣女聲鉤子＋3 段原聲高潮＋中段精簡串場＋E1=A 導流長片跳字
- Short #2（kr02，esports_lore，E1=B／E3=B ~52s）：T1scord 2026 世界賽 vs 台灣 CFO（2Y7n348Lbdg）
  - 嚴格 gartic_v2 上下分割（上＝遊戲區 y=170..896 高 726、中＝字幕帶 y=896..1106 sub_margin=830、下＝大視訊框 720x562 y=1106..1668）
  - 語音紅框段（147s、258s）採「上＝對應賽場實景＋下＝高畫質 T1SCORD 紅框選手特寫」，雙重資訊零浪費！
  - 穿插 1 張原創直式 inline 數據卡（c01_cfo_comeback.png，bg_frame 取 236.0s SHUT DOWN 畫面）
  - 單行大標 `T1語音對決台灣CFO`（news 紅條止於 y=164 不蓋畫面＋rounded 62px 白字黑框無黑底）
  - 明確標註「2026 世界賽」；英雄名全面使用台灣官方中文（銳空、凱莎、中婭沙漏）
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

ROOT = Path(r"d:\Projects\lol-shorts-agent")
SCOUT = ROOT / "data" / "work" / "2026-12-08_scout"
STACK = SCOUT / "stack_1208"
CARD_DIR = ROOT / "data" / "cards" / "2026-12-08_kr-lol"
STACK.mkdir(parents=True, exist_ok=True)
CARD_DIR.mkdir(parents=True, exist_ok=True)

ZEUS_SRC = SCOUT / "zeus_hq.mp4"
CFO_SRC = SCOUT / "t1_cfo.mp4"

W, H = 1080, 1920
GAME_Y = 170
GAME_H = 726      # 170..896
GAP = 210         # 896..1106
CAM_Y = GAME_Y + GAME_H + GAP  # 1106
CAM_W = 720
CAM_H = 562       # 1106..1668 (bottom void 252px = 13.1%!)
FULL_H = 1498     # 170..1668


def build_portrait_full(src: Path, t0: float, t1: float, cx: int, out_mp4: Path, blur_bottom_y: int | None = None):
    """Single-camera portrait filling y=170..1668 (1080x1498): crops 780x1080 centered around cx -> 1080x1496."""
    dur = t1 - t0
    cw, ch = 780, 1080
    x0 = max(0, min(1920 - cw, cx - cw // 2))
    blur_sub = ""
    if blur_bottom_y is not None:
        by = int(round(blur_bottom_y * FULL_H / 1080))
        bh = FULL_H - by
        if bh > 10:
            blur_sub = f",split=2[f1][f2];[f2]crop={W}:{bh}:0:{by},boxblur=24:3[f3];[f1][f3]overlay=0:{by}"
    fc = (
        f"[0:v]fps=30,split=2[a][b];"
        f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:3,eq=brightness=-0.18[bg];"
        f"[b]crop={cw}:{ch}:{x0}:0,scale={W}:{FULL_H}:flags=lanczos,"
        f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4{blur_sub}[fg];"
        f"[bg][fg]overlay=0:{GAME_Y},format=yuv420p[v]"
    )
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ], check=True)
    print(f"BUILT PORTRAIT: {out_mp4.name} ({dur:.2f}s)")


def build_cfo_stack(src: Path, t0: float, t1: float, game_box: tuple, cam_box: tuple, out_mp4: Path,
                    game_t0: float | None = None):
    """Exact gartic_v2 stack for T1scord vs CFO:
    If game_t0 is set, takes top game footage from game_t0 while keeping audio + crisp bottom red-box player cam from t0!
    """
    dur = t1 - t0
    gx, gy, gw, gh = game_box
    cx, cy, cw, ch = cam_box
    if game_t0 is None:
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.22[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:force_original_aspect_ratio=increase,crop={W}:{GAME_H},"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.60:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
        cmd = [
            FFMPEG, "-y", "-v", "error",
            "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
            "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        ]
    else:
        fc = (
            f"[1:v]fps=30,split=2[a][b];"
            f"[0:v]fps=30,crop={cw}:{ch}:{cx}:{cy},scale={CAM_W}:{CAM_H}:force_original_aspect_ratio=increase,crop={CAM_W}:{CAM_H},"
            f"unsharp=5:5:0.5[cam];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.22[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{GAME_H}:force_original_aspect_ratio=increase,crop={W}:{GAME_H},"
            f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[game];"
            f"[bg][game]overlay=0:{GAME_Y}[t];"
            f"[t]drawbox=x={(W - CAM_W) // 2 - 6}:y={CAM_Y - 6}:w={CAM_W + 12}:h={CAM_H + 12}:color=black@0.60:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{CAM_Y},format=yuv420p[v]"
        )
        cmd = [
            FFMPEG, "-y", "-v", "error",
            "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
            "-ss", f"{game_t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
            "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0", "-shortest",
        ]
    cmd += [
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)
    print(f"BUILT CFO STACK: {out_mp4.name} ({dur:.2f}s)")


# ---------- 1. Build Short #1 (Zeus HQ) Portrait Clips ----------
# All centered on Zeus's verified face x (front-cam x=1000, side-cam x=910)!
build_portrait_full(ZEUS_SRC, 636.0, 640.0, 910, STACK / "z01_hook.mp4")                  # 4.0s intro hook (muted + narration)
build_portrait_full(ZEUS_SRC, 670.1, 680.5, 1000, STACK / "z02_20min.mp4")                # 10.4s 20 mins before stream dropped formalities
build_portrait_full(ZEUS_SRC, 687.9, 699.5, 910, STACK / "z03_chair_peyz.mp4")            # 11.6s sitting in chair was Peyz's idea!
build_portrait_full(ZEUS_SRC, 712.0, 722.3, 910, STACK / "z04_glasses.mp4", blur_bottom_y=920)  # 10.3s glasses prank rejected (blurs bottom KR text!)

# Also extract crisp cover source for Short #1 (Zeus smiling front-cam 703.2s)
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "703.2", "-i", str(ZEUS_SRC),
                "-frames:v", "1", str(CARD_DIR / "kr01_cover_src.png")], check=True)

# ---------- 2. Build Short #2 (T1scord vs CFO) Card + Stacked Clips ----------
# Custom gartic_v2-aligned esports_lore card:
#   - Top pane (y=170..896): dark-blurred 236.0s SHUT DOWN bg + 3 crisp bold inline rows (ZERO subtitle overlap!)
#   - Middle band (y=896..1106): clean dark blur reserved 100% for subtitle (sub_margin=830)
#   - Bottom pane (y=1106..1668): sharp 720x562 T1 KERIA red-box portrait from 148.5s
from PIL import Image, ImageDraw, ImageFilter, ImageFont
raw_bg = CARD_DIR / "_tmp_cfo_bg.png"
raw_cam = CARD_DIR / "_tmp_keria_cam.png"
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "236.0", "-i", str(CFO_SRC), "-frames:v", "1", str(raw_bg)], check=True)
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "148.5", "-i", str(CFO_SRC), "-frames:v", "1", str(raw_cam)], check=True)

bg_full = Image.open(raw_bg).convert("RGB")
# Full canvas blurred background
scale_bg = max(W / bg_full.width, H / bg_full.height)
bg_resized = bg_full.resize((int(bg_full.width * scale_bg), int(bg_full.height * scale_bg)), Image.Resampling.LANCZOS)
bx = (bg_resized.width - W) // 2
by = (bg_resized.height - H) // 2
card_im = bg_resized.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(radius=22))
# Darken canvas
dark = Image.new("RGBA", (W, H), (10, 14, 22, 165))
card_rgba = Image.alpha_composite(card_im.convert("RGBA"), dark)

# Top info panel box (y=195..875)
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(ov)
dr.rounded_rectangle([42, 195, W - 42, 875], radius=24, fill=(14, 19, 30, 225), outline=(59, 130, 246, 220), width=4)

f_tag = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 48)
f_txt = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 52)
f_hdr = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 56)

hdr_s = "2026 世界賽｜T1 vs 台灣 CFO"
hbb = dr.textbbox((0, 0), hdr_s, font=f_hdr)
dr.text(((W - (hbb[2] - hbb[0])) // 2, 238), hdr_s, font=f_hdr, fill=(255, 224, 0, 255))

rows_data = [
    ("危機", "CFO 凱莎超肥 T1 喊要小心", (239, 68, 68)),  # 12-08 重審：拿掉「逼出警報」誇大
    ("轉折", "24分 Faker 中婭＋銳空開團", (250, 204, 21)),
    ("翻盤", "27分鐘逆轉晉級 2勝1敗組", (34, 197, 94)),
]
for idx_r, (tag, body, col) in enumerate(rows_data):
    ry = 365 + idx_r * 165
    dr.rounded_rectangle([84, ry, 254, ry + 86], radius=14, fill=(*col, 255))
    tbb = dr.textbbox((0, 0), tag, font=f_tag)
    dr.text((84 + (170 - (tbb[2] - tbb[0])) // 2 - tbb[0], ry + (86 - (tbb[3] - tbb[1])) // 2 - tbb[1]),
            tag, font=f_tag, fill=(10, 14, 20, 255))
    dr.text((284, ry + 14), body, font=f_txt, fill=(255, 255, 255, 255))

# Bottom 720x562 T1 KERIA cam frame at y=1106..1668
cam_src = Image.open(raw_cam).convert("RGB").crop((580, 150, 1340, 765)).resize((CAM_W, CAM_H), Image.Resampling.LANCZOS)
cam_x = (W - CAM_W) // 2
dr.rectangle([cam_x - 6, CAM_Y - 6, cam_x + CAM_W + 6, CAM_Y + CAM_H + 6], fill=(0, 0, 0, 160))
card_rgba = Image.alpha_composite(card_rgba, ov)
card_rgba.paste(cam_src, (cam_x, CAM_Y))
card_rgba.convert("RGB").save(CARD_DIR / "c01_cfo_comeback.png")
raw_bg.unlink(missing_ok=True)
raw_cam.unlink(missing_ok=True)
print("BUILT CUSTOM GARTIC_V2 ALIGNED CARD: c01_cfo_comeback.png")

# Verified pixel coords from cfo_peek.jpg:
#   Game center + top T1 vs CFO scoreboard: (360, 0, 1200, 810) -> aspect 1.481 matches 1080/726=1.488!
#   Red-box T1SCORD portrait cam (147s, 220s, 258s, 265s): (580, 150, 760, 615) -> aspect 1.236 matches 720/562=1.281!
#   HUD bottom-left player cam (225-237s Keria / 277-289s Doran/Keria): (138, 825, 226, 250)
#   5-man celebration strip (294-300s): (560, 830, 800, 250) -> wait, Faker+Peyz+Keria right-center (960, 830, 640, 250) or Keria (1540, 830, 340, 250)!
GAME_MID = (360, 0, 1200, 810)
CAM_RED  = (580, 150, 760, 615)
CAM_HUD_L = (138, 825, 226, 250)

# c1: Hook + Keria/Faker warning CFO Kai'Sa is super fed (147.4-154.8s, red-box Keria cam + live Rift 183s backdrop!)
build_cfo_stack(CFO_SRC, 147.4, 154.8, GAME_MID, CAM_RED, STACK / "c02_kaisa_fed.mp4", game_t0=138.5)  # 12-08 重審小修：183.0 是戰爭迷霧黑畫面；實際重建用同資料夾 fix_kr02.py（138.5 起、145.45 後凍結補滿 7.4s）
# c2: Intro hook B-roll (231.0-237.2s SHUT DOWN fight, silent for Bear Doctor opening hook!)
build_cfo_stack(CFO_SRC, 231.0, 237.2, GAME_MID, CAM_HUD_L, STACK / "c01_hook_fight.mp4")
# c3: Heatmap #1 (0.58) 24-min Baron/Mid setup -> Keria Golden Rakan catches Kai'Sa! (224.3-237.2s)
build_cfo_stack(CFO_SRC, 224.3, 237.2, GAME_MID, CAM_HUD_L, STACK / "c03_peak_engage.mp4")
# c4: Heatmap #2 (0.48) Peyz + Keria ice-cold macro call (258.3-267.6s, red-box Peyz->Keria cam + live Rift 268s backdrop!)
build_cfo_stack(CFO_SRC, 258.3, 267.6, GAME_MID, CAM_RED, STACK / "c04_macro_calm.mp4", game_t0=268.0)
# c5: Final teamfight + 27-min comeback (277.4-289.2s)
build_cfo_stack(CFO_SRC, 277.4, 289.2, GAME_MID, CAM_HUD_L, STACK / "c05_final_fight.mp4")
# c6: Closing victory celebration (294.0-299.5s, nexus fall + Keria/Faker/Peyz bottom cam!)
build_cfo_stack(CFO_SRC, 294.0, 299.5, GAME_MID, (1530, 830, 350, 250), STACK / "c06_victory.mp4")

# Crisp cover source for Short #2: 236.0s SHUT DOWN + Golden Rakan teamfight
subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", "236.0", "-i", str(CFO_SRC),
                "-frames:v", "1", str(CARD_DIR / "kr02_cover_src.png")], check=True)

# ---------- 3. Write 2026-12-08_kr-lol.json Plan ----------
plans = [
    {
        "id": "youtube:NsNrkN_SqMY@670.1",
        "series": "t1_live",
        "length_class": "A",
        "ab": {"E1": "A", "E2": "A", "E3": "B"},
        "style": "gaming",
        "mode": "narrated",
        "look": "classic",
        "layout": "fill",
        "zoom": 1.0,
        "voice": "zh-TW-HsiaoChenNeural",
        "rate": "+10%",
        "orig_volume": 1.0,
        "bgm": "upbeat/Life of Riley",
        "bgm_volume": 0.42,
        "auto_sfx": False,
        "loop": True,
        "progress_bar": False,
        "loudness": -14,
        "loudnorm": "linear",
        "sub_font": "huninn",
        "sub_size": 62,
        "sub_margin": 420,
        "title_anim": False,
        "title_y": 0.02,
        "credit_y": 0.875,
        "title": "Zeus爆Peyz首播彩蛋",
        "url": "data/work/2026-12-08_scout/stack_1208/z01_hook.mp4",
        "source_url": "https://www.youtube.com/watch?v=NsNrkN_SqMY",
        "credit": "T1 官方 YouTube（2026-12-04）",
        "yt_title": "見面 20 分鐘就講平語！Zeus 爆回歸首播「坐椅子」全是 Peyz 主意，原本還要戴我眼鏡冒充我？ #Shorts",
        "description": "T1 官方 2026 年 12 月 4 日〈제우스의 T1 사옥 정착기〉（172 萬觀看）爆笑幕後！\n\n回歸 T1 總部的 Zeus 親口曝光與新隊友 Peyz 的初見面秘辛：入團儀式剛結束、開播前 20 分鐘兩人就講好說平語，原本怕生的 Zeus 反而被超主動的 Peyz 嚇到——連首播時 Peyz 坐在自己椅子上給粉絲的驚喜，都是 Peyz 主動提議的！Zeus 更自爆原本想把自己的眼鏡戴在 Peyz 臉上假裝是自己，最後直接被駁回哈哈！\n\n延伸看：完整長片《T1 Zeus回家了，明年誓言為LCK討回顏面!》（點左下角相關影片）\n訂閱熊博士，每天 1 分鐘追 T1 新五人實況笑點與 2027 LCK 動態！",
        "hashtags": ["Shorts", "T1", "Zeus", "Peyz", "LCK", "英雄聯盟", "T1實況", "T1回歸"],
        "emphasis": ["20 分鐘", "平語", "Peyz", "椅子", "眼鏡", "冒充", "駁回"],
        "cover": {
            "image": "data/cards/2026-12-08_kr-lol/kr01_cover_src.png",
            "text": "首播坐椅子|竟是Peyz主意",
            "tag": "T1實況",
            "tag_color": "22C55E",
            "focus": 0.52,
            "lift": 0.06,
        },
        "design": "2026-12-08 Short #1（t1_live，E1=A／E2=A 34s／E3=B）：classic 單行頂標＋huninn 62px 白字黑框無黑底；全程滿高人像框 y=170..1668（底部空區嚴格 13%），開頭 3.4s 台灣女聲鉤子＋3 段原聲緊湊剪接＋72% 處 E1=A 導流長片跳字＋CC BY 配樂 sidechain 自動讓位。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "T1 官方 YouTube 2026-12-04〈제우스의 T1 사옥 정착기〉（NsNrkN_SqMY，1,716,189 觀看）：Zeus 親述開播前 20 分鐘與 Peyz 見面即約定講平語，首播 Peyz 坐他椅子是 Peyz 提議，Zeus 原本提議讓 Peyz 戴自己眼鏡冒充自己但遭駁回。",
                "url": "https://www.youtube.com/watch?v=NsNrkN_SqMY",
            }
        ],
        "segments": [
            {
                "url": "data/work/2026-12-08_scout/stack_1208/z01_hook.mp4",
                "start": 0.0, "end": 3.8, "transition": "cut",
                "mute": True, "sfx": "whoosh",
                "say": "回T1才見面20分鐘，Zeus竟想讓Peyz戴他眼鏡冒充自己？",
                "note": "3.8s 台灣女聲鉤子（開頭即動作＋聲音，零靜態卡）",
                "source_text": "熊博士開場鉤子",
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/z02_20min.mp4",
                "start": 0.0, "end": 8.4, "transition": "flash",
                "mute": False, "volume": 1.2,
                "note": "8.4s 原聲：入團儀式後開播前 20 分鐘就講好說平語",
                "source_text": "670.1-678.5s Zeus 講與 Peyz 初見面",
                "subs": [
                    [0.0, 3.6, "（Zeus）入團儀式結束、開播前 20 分鐘我才到"],
                    [3.6, 5.5, "（Zeus）跟大家打完招呼後"],
                    [5.5, 8.3, "（Zeus）就跟 Peyz 說好直接講平語了"],
                ],
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/z03_chair_peyz.mp4",
                "start": 0.0, "end": 11.4, "transition": "cut",
                "mute": False, "volume": 1.2,
                "note": "11.4s 原聲：首播坐椅子驚喜竟是 Peyz 主意",
                "source_text": "687.9-699.3s 坐椅子是 Peyz 提議",
                "subs": [
                    [0.0, 5.2, "（Zeus）首播那時候，Peyz 不是坐在我椅子上嗎？"],
                    [5.2, 8.4, "（Zeus）其實也是他自己提的"],
                    [8.4, 11.3, "（Zeus）他說那樣感覺會很好玩！"],
                ],
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/z04_glasses.mp4",
                "start": 0.0, "end": 10.3, "transition": "flash",
                "mute": False, "volume": 1.2, "sfx": "pop",
                "callout": {"text": "完整Zeus故事點左下角", "at": 1.0, "dur": 2.8, "color": "22C55E", "y": 0.19},
                "note": "10.3s 原聲收尾＋E1=A 導流跳字：原本想讓 Peyz 戴眼鏡冒充自己結果被駁回",
                "source_text": "712.0-722.3s 眼鏡互換計畫遭駁回",
                "subs": [
                    [0.0, 2.9, "（Zeus）原本我是想把我的眼鏡戴在他臉上"],
                    [2.9, 5.3, "（Zeus）讓他假裝是我來開播的"],
                    [5.3, 7.0, "（Zeus）這個才是我的點子"],
                    [7.0, 10.2, "（Zeus）結果大家覺得太扯直接駁回了哈哈"],
                ],
            },
        ],
    },
    {
        "id": "youtube:2Y7n348Lbdg@224.3",
        "series": "esports_lore",
        "length_class": "std",
        "ab": {"E1": "B", "E2": None, "E3": "B"},
        "style": "gaming",
        "mode": "narrated",
        "look": "news",
        "layout": "fill",
        "zoom": 1.0,
        "voice": "zh-TW-HsiaoChenNeural",
        "rate": "+10%",
        "orig_volume": 1.0,
        "bgm": "epic/Heroic Age",
        "bgm_volume": 0.40,
        "auto_sfx": False,
        "loop": True,
        "progress_bar": False,
        "loudness": -14,
        "loudnorm": "linear",
        "sub_font": "rounded",
        "sub_size": 62,
        "sub_margin": 830,
        "title_anim": False,
        "title_y": 0.02,
        "credit_y": 0.875,
        "title": "T1語音對決台灣CFO",
        "url": "data/work/2026-12-08_scout/stack_1208/c01_hook_fight.mp4",
        "source_url": "https://www.youtube.com/watch?v=2Y7n348Lbdg",
        "credit": "T1 官方 YouTube（2026 世界賽）",
        "yt_title": "台灣 CFO 凱莎肥到讓 T1 全員警戒！聽 2026 世界賽隊內語音：Keria 金色銳空如何 27 分鐘極限翻盤？ #Shorts",
        "description": "T1 官方《T1scord 2026 世界賽 vs 台灣 CFO》（65 萬觀看）隊內語音精選拆解！\n\n2026 世界賽瑞士輪關鍵戰，台灣戰隊 CFO 把凱莎養得極肥，連 Keria 與 Faker 都在語音裡直呼「凱莎太肥了一定要尊重、得斷他發育」！但 24 分鐘 Faker 喊出「我有中婭沙漏」、Keria 操刀金色銳空果斷開進凱莎拿下關鍵終結，接著 Peyz 裝備追上、Keria 冷靜喊出「急的是他們，打營運就好」，僅花 27 分鐘就逆轉晉級 2 勝 1 敗組！\n\n※ 註：畫面為 2026 世界賽期間（當時上路為 Doran）。\n\n延伸看：完整長片《為什麼 Keria 被公認是史上最強怪物輔助？》（點左下角相關影片）\n訂閱熊博士，每週持續拆解 T1／LCK 隊內語音與深度電競故事！",
        "hashtags": ["Shorts", "T1", "CFO", "Keria", "Faker", "Peyz", "Oner", "LCK", "英雄聯盟", "世界賽"],
        "emphasis": ["CFO", "凱莎", "中婭沙漏", "銳空", "急的是他們", "27 分鐘", "翻盤"],
        "cover": {
            "image": "data/cards/2026-12-08_kr-lol/kr02_cover_src.png",
            "text": "CFO凱莎超肥！|Keria銳空翻盤",
            "tag": "電競科普",
            "tag_color": "3B82F6",
            "focus": 0.45,
            "fit": False,
        },
        "design": "2026-12-08 Short #2（esports_lore，E1=B 無片內訂閱 CTA／E3=B）：news 單行紅條止於 y=164＋rounded 62px 白字黑框無黑底；嚴格沿用 gartic_v2 標準上下分割（上遊戲 y=170..896、中字幕 896..1106、下大視訊框 720x562 y=1106..1668、底區 13%）；穿插 1 張直式 inline 數據卡＋4 段台灣女聲拆解＋3 段 T1scord 隊內原聲；明確標註 2026 世界賽與台灣官方英雄譯名。",
        "facts": [
            {
                "id": "F1",
                "level": "official",
                "text": "T1 官方 YouTube 2026-10-27〈금빛 라칸 [T1scord 2026 vs CFO]〉（2Y7n348Lbdg，649,864 觀看）：2026 世界賽 T1 對陣台灣 CFO，中期 Keria 與 Faker 警示凱莎過肥，24 分鐘靠 Faker 中婭沙漏與 Keria 銳空抓死凱莎，27 分鐘逆轉進入 2 勝 1 敗組。",
                "url": "https://www.youtube.com/watch?v=2Y7n348Lbdg",
            }
        ],
        "segments": [
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c01_hook_fight.mp4",
                "start": 0.0, "end": 4.2, "transition": "cut",
                "mute": True, "sfx": "boom",
                "callout": {"text": "2026 世界賽 T1 vs CFO", "at": 0.2, "dur": 3.5, "color": "3B82F6", "y": 0.486},
                "say": "2026世界賽，台灣CFO凱莎超肥，逼到T1全員拉響警報！",
                "note": "4.2s 動態會戰首格＋台灣女聲懸念鉤子（明標 2026 世界賽）",
                "source_text": "熊博士開場鉤子",
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c02_kaisa_fed.mp4",
                "start": 0.0, "end": 7.4, "transition": "cut",
                "mute": False, "volume": 1.2,
                "note": "7.4s 隊內原聲：Keria 與 Faker 直言凱莎超肥得斷一次發育",
                "source_text": "147.4-154.8s Keria/Faker/Oner 語音",
                "subs": [
                    [0.0, 2.2, "（Keria）凱莎太肥了，得小心看他"],
                    [2.2, 3.3, "（Faker）對，凱莎真的很肥"],
                    [3.3, 5.1, "（Keria）一定要斷一次他發育"],
                    [5.1, 7.3, "（Oner）凱莎這波沒閃沒大絕"],
                ],
            },
            {
                "image": "data/cards/2026-12-08_kr-lol/c01_cfo_comeback.png",
                "seconds": 4.2, "transition": "flash",
                "mute": True, "sfx": "whoosh", "credit": "",
                "say": "轉折出在24分鐘，Faker喊出中婭沙漏，Keria銳空直接開團！",
                "note": "4.2s 直式 inline 數據卡（無頂部 credit 疊字）",
                "source_text": "熊博士轉折解說",
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c03_peak_engage.mp4",
                "start": 0.0, "end": 12.9, "transition": "cut",
                "mute": False, "volume": 1.2,
                "note": "12.9s 熱度最高點（0.58）原聲：Faker 中婭沙漏＋Keria 銳空抓死凱莎",
                "source_text": "224.3-237.2s 中河團戰擊殺凱莎",
                "subs": [
                    [0.0, 2.2, "（Faker）這波打 5 打 5 嗎？我有中婭沙漏"],
                    [4.2, 7.2, "（Faker）找開團機會，看凱莎！"],
                    [7.4, 9.6, "（Keria）凱莎！凱莎！"],
                    [10.5, 12.8, "（Faker）凱莎抓得到了，收掉！"],
                ],
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c04_macro_calm.mp4",
                "start": 0.0, "end": 9.3, "transition": "flash",
                "mute": False, "volume": 1.2, "sfx": "pop",
                "note": "9.3s 熱度次高點（0.48）原聲：Peyz 裝備追上、Keria 喊急的是他們",
                "source_text": "258.3-267.6s Peyz＆Keria 冷靜營運語音",
                "subs": [
                    [0.0, 2.8, "（Peyz）我裝備追上了，不用硬抓凱莎"],
                    [3.0, 5.8, "（Faker）安比薩很強，讓他頂前排就行"],
                    [6.0, 9.2, "（Keria）急的是他們，我們打營運就好！"],
                ],
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c05_final_fight.mp4",
                "start": 0.0, "end": 10.6, "transition": "cut",
                "mute": False, "volume": 1.2,
                "note": "10.6s 終極團戰原聲：Faker 中婭＋傳送進場收掉凱莎喊結束",
                "source_text": "277.4-288.0s 終極團戰收掉凱莎",
                "subs": [
                    [0.0, 2.2, "（Keria）這波能開！（Faker）中婭沙漏！"],
                    [2.8, 6.0, "（Faker）我傳送下來了，看這波！"],
                    [6.8, 8.8, "（Keria）凱莎凱莎！（Faker）收掉了！"],
                    [8.8, 10.5, "（Faker）很好很好，結束了結束了！"],
                ],
            },
            {
                "url": "data/work/2026-12-08_scout/stack_1208/c06_victory.mp4",
                "start": 0.0, "end": 4.4, "transition": "flash",
                "mute": True, "sfx": "ding",
                "say": "僅花27分鐘完成逆轉，這就是T1世界賽的執行力！",
                "note": "4.4s 拆主堡＋選手歡呼收尾（有聲收尾無縫循環回開頭）",
                "source_text": "熊博士收尾點題",
            },
        ],
    },
]

plan_path = ROOT / "data" / "plans" / "2026-12-08_kr-lol.json"
plan_path.write_text(json.dumps(plans, ensure_ascii=False, indent=2), encoding="utf-8")
for idx, it in enumerate(plans, 1):
    tot = sum(float(s.get("seconds") or (s["end"] - s["start"])) for s in it["segments"])
    print(f"PLAN #{idx} ({it['series']}): {it['title']} -> {tot:.1f}s ({len(it['segments'])} segs)")
print("WROTE:", plan_path)
