"""Build 2026-12-09 Short #2 (kr02: Oner x Peyz soloQ enemy team) vertical 1080x1920 clips & cover source.

v2（2026-12-08 Claude Code 修片，依 docs/reviews/2026-12-09_kr02.md M1–M9）：
  - 聲音一律取自 YHHzLYWUFTA_full_audio.m4a 的原片秒數（影像與聲音同一個原片秒數，0 偏移）。
  - 所有切點都用 30fps 逐格確認鏡頭邊界，切點離換鏡頭至少 1 格（見下方每段註解）。
  - 新規 1：大臉只在「那個人自己開口」時出現；鏡頭外的人說話時只放遊戲畫面（不放任何臉框）。
  - 浮水印（領導者 12-08 定案）：全臉段裁切一律從 x=40 開始，左上 T1 STREAM HIGHLIGHTS（原片 x 75–390, y 80–185）完整留在畫面內，臉變小也沒關係。
    遊戲段裁切 (0,0,1220,880) 同樣保留左上浮水印；上下分割段上方是整張 16:9（左上、右上浮水印都在）。
  - 原片燒錄字幕不霧化（ㅋㅋㅋ 保持原樣）。全臉段與遊戲段裁到 y=880，是版面裁切（避免兩層字幕），不是遮字。
  - M7：遊戲段下半部加「局部放大」框（740x560，與上下分割段的下框同一位置與樣式），放大來源 x+620 ≤ 1220，不拍到 PEYZ 視訊框。
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(r"D:\Projects\lol-shorts-agent")
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG

RAW = ROOT / "data" / "work" / "2026-12-09_editor" / "raw"
AUD = RAW / "YHHzLYWUFTA_full_audio.m4a"
OUT = ROOT / "data" / "work" / "2026-12-09_editor" / "kr02_clips"
CARD = ROOT / "data" / "cards" / "2026-12-09_kr-lol"
OUT.mkdir(parents=True, exist_ok=True)
CARD.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
TOP_Y = 170
# Middle subtitle band: plan sub_margin=838 → 字幕底在 y=1082
BOT_Y = 1090
BOT_W, BOT_H = 740, 560  # 1090..1650
FACE_BOTTOM = 1000       # 全臉段畫面底邊（字幕在 1010–1082，不壓臉）

# Raw section base timestamps（raw 檔的 0 秒＝原片這個秒數；已用換鏡頭邊界核對 s2pre 與 s2 一致）
BASES = {
    "kr02_s1": 95.0,
    "kr02_s2pre": 385.0,
    "kr02_s2": 388.0,
    "kr02_s3": 422.0,
    "kr02_s4": 490.0,
}

# Verified 1920x1080 coordinates
GAME_TOP = (0, 0, 1920, 1080)         # Full 16:9 → 1080x608，左上 T1 STREAM HIGHLIGHTS 與右上 T1 標都保留
ONER_CAM = (0, 760, 412, 320)         # Bottom-left ONER cam with ONER nameplate
ONER_CAM_BLUE = (0, 670, 520, 410)    # 100s zoomed blue-buff shot has taller ONER cam
PEYZ_CAM = (1230, 760, 412, 320)      # Bottom-right PEYZ cam with PEYZ nameplate
GAME_CROP = (0, 0, 1220, 880)         # M7：保留左上浮水印＋Oner 圓形頭像與綠字（y≈745–860），裁掉 Peyz 白字（y≥905）與 PEYZ 框（x≥1230）
ZW, ZH = 620, 470                     # M7 局部放大來源框（12-08 晚起不用）
MINIMAP = (1652, 806, 268, 274)       # 右下小地圖（Peyz 視角畫面）


def run(fc: str, src: Path, loc_t0: float, orig_t0: float, dur: float, out: Path):
    subprocess.run([
        FFMPEG, "-y", "-v", "error",
        "-ss", f"{loc_t0:.3f}", "-t", f"{dur:.3f}", "-i", str(src),
        "-ss", f"{orig_t0:.3f}", "-t", f"{dur:.3f}", "-i", str(AUD),
        "-filter_complex", fc, "-map", "[v]", "-map", "1:a:0", "-shortest",
        "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(out),
    ], check=True)


def build_stack(src_name: str, orig_t0: float, orig_t1: float, top_box: tuple, bot_box: tuple, out_name: str,
                bot_w: int = BOT_W, bot_h: int = BOT_H):
    """Upper full gameplay (1080x608 at y=210..818 preserving both T1 watermarks) + middle subtitle gap + lower speaker facecam."""
    src = RAW / f"{src_name}.mp4"
    dur = orig_t1 - orig_t0
    gx, gy, gw, gh = top_box
    bx, by, bw, bh = bot_box
    top_h = int(round(W * gh / gw / 2)) * 2
    top_y = max(TOP_Y, 210)
    bx_pos = (W - bot_w) // 2
    fc = (
        f"[0:v]fps=30,split=3[bg0][top0][bot0];"
        f"[bg0]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"boxblur=28:3,eq=brightness=-0.24[bg];"
        f"[top0]crop={gw}:{gh}:{gx}:{gy},scale={W}:{top_h}:flags=lanczos,"
        f"eq=brightness=0.02:contrast=1.05,unsharp=5:5:0.4[top];"
        f"[bot0]crop={bw}:{bh}:{bx}:{by},scale={bot_w}:{bot_h}:force_original_aspect_ratio=increase,crop={bot_w}:{bot_h},"
        f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.5[bot];"
        f"[bg][top]overlay=0:{top_y}[t1];"
        f"[t1]drawbox=x={bx_pos - 6}:y={BOT_Y - 6}:w={bot_w + 12}:h={bot_h + 12}:color=black@0.60:t=fill[t2];"
        f"[t2][bot]overlay={bx_pos}:{BOT_Y},format=yuv420p[v]"
    )
    run(fc, src, orig_t0 - BASES[src_name], orig_t0, dur, OUT / f"{out_name}.mp4")
    print(f"BUILT STACK {out_name}: {dur:.2f}s (orig {orig_t0:.2f}-{orig_t1:.2f})")


def build_game_only(src_name: str, orig_t0: float, orig_t1: float, zoom_xy: tuple, out_name: str):
    """12-08 晚使用者回饋：「17–38 秒畫面沒有完全顯示，反而聚焦 Peyz」→ 改成上方「完整 16:9 遊戲畫面」（與上下分割段同位置），
    下方框改放大「小地圖」（看得出 Oner 不在團戰現場），不再裁切、不再放大克黎思妲。zoom_xy 參數保留但不使用。
    不放大任何人臉（鏡頭外 Oner 說話時不放 PEYZ 大臉，新規 1）；左上、右上浮水印都在。"""
    src = RAW / f"{src_name}.mp4"
    dur = orig_t1 - orig_t0
    gx, gy, gw, gh = GAME_TOP
    mx, my, mw, mh = MINIMAP
    top_h = int(round(W * gh / gw / 2)) * 2
    top_y = max(TOP_Y, 210)
    bx_pos = (W - BOT_W) // 2
    fc = (
        f"[0:v]fps=30,split=3[bg0][fg0][z0];"
        f"[bg0]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"boxblur=30:4,eq=brightness=-0.26[bg];"
        f"[fg0]crop={gw}:{gh}:{gx}:{gy},scale={W}:{top_h}:flags=lanczos,"
        f"eq=brightness=0.02:contrast=1.05,unsharp=5:5:0.4[fg];"
        f"[z0]crop={mw}:{mh}:{mx}:{my},scale={BOT_W}:{BOT_H}:force_original_aspect_ratio=increase:flags=lanczos,crop={BOT_W}:{BOT_H},"
        f"eq=brightness=0.04:contrast=1.08,unsharp=5:5:0.6[z];"
        f"[bg][fg]overlay=0:{top_y}[t1];"
        f"[t1]drawbox=x={bx_pos - 6}:y={BOT_Y - 6}:w={BOT_W + 12}:h={BOT_H + 12}:color=black@0.60:t=fill[t2];"
        f"[t2][z]overlay={bx_pos}:{BOT_Y},format=yuv420p[v]"
    )
    run(fc, src, orig_t0 - BASES[src_name], orig_t0, dur, OUT / f"{out_name}.mp4")
    print(f"BUILT GAME  {out_name}: {dur:.2f}s (orig {orig_t0:.2f}-{orig_t1:.2f}, full frame + minimap)")


def build_fullscreen_face(src_name: str, orig_t0: float, orig_t1: float, cx: int, out_name: str, xmax: int = 1620):
    """全臉段（浮水印版）：裁切固定從 x=40 開始（左上 T1 STREAM HIGHLIGHTS 完整入鏡），寬度讓臉落在約 57% 處，
    xmax＝右側遊戲數據欄的左緣（不裁進去）；高度裁到 y=880（原片燒錄字幕在 y≥905，避免兩層字幕）。畫面底邊在 y=1000。"""
    src = RAW / f"{src_name}.mp4"
    dur = orig_t1 - orig_t0
    x0, ch = 40, 880
    cw = int(min((cx - x0) / 0.57, xmax - x0))
    cw -= cw % 2
    fg_h = int(round(W * ch / cw / 2)) * 2
    fg_y = FACE_BOTTOM - fg_h
    fc = (
        f"[0:v]fps=30,split=2[bg0][fg0];"
        f"[bg0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"boxblur=28:3,eq=brightness=-0.24[bg];"
        f"[fg0]crop={cw}:{ch}:{x0}:0,scale={W}:{fg_h}:flags=lanczos,"
        f"eq=brightness=0.03:contrast=1.05,unsharp=5:5:0.4[fg];"
        f"[bg][fg]overlay=0:{fg_y},format=yuv420p[v]"
    )
    run(fc, src, orig_t0 - BASES[src_name], orig_t0, dur, OUT / f"{out_name}.mp4")
    print(f"BUILT FACE  {out_name}: {dur:.2f}s (orig {orig_t0:.2f}-{orig_t1:.2f}, crop x {x0}-{x0 + cw}, fg {W}x{fg_h}@y{fg_y})")


ONLY = set(sys.argv[1:])


def want(name: str) -> bool:
    return not ONLY or name in ONLY


# 1. Hook (orig 392.0-395.4): 上方河道小規模交戰＋下方 ONER 框（靜音，蓋開頭旁白）
if want("k2_01_hook"):
    build_stack("kr02_s2", 392.0, 395.4, GAME_TOP, ONER_CAM, "k2_01_hook")

# 2. Oner 全臉「내가 어디 있을 것 같아?」 Oner 臉 96.14–97.64（30fps 逐格），取 96.18–97.63
if want("k2_02_where"):
    build_fullscreen_face("kr02_s1", 96.18, 97.63, 940, "k2_02_where")

# 3. Peyz 全臉「롱소드 사고 이제 블루 치고 있겠지」 Peyz 臉 97.67–99.53，取 97.68–99.52
if want("k2_03_blue"):
    build_fullscreen_face("kr02_s1", 97.68, 99.52, 980, "k2_03_blue", xmax=1700)

# 4a. Oner 視角打藍霸符＋ONER 框笑「아 어떻게 알았냐 진짜ㅋㅋㅋ」 遊戲畫面 99.56–101.37，取 99.58–101.35
if want("k2_04a_busted"):
    build_stack("kr02_s1", 99.58, 101.35, GAME_TOP, ONER_CAM_BLUE, "k2_04a_busted")

# 4b. Oner 全臉「근데 그런 뻔한 동선을 내가 썼을까?」 Oner 臉 101.40–103.47，取 101.42–103.45
if want("k2_04b_path"):
    build_fullscreen_face("kr02_s1", 101.42, 103.45, 940, "k2_04b_path")

# 5a.（M1-B 新增）Peyz 全臉「왜 이렇게 느리냐 근데?」 Peyz 臉 387.46–388.85，取 387.50–388.83
if want("k2_05a_slow"):
    build_fullscreen_face("kr02_s2pre", 387.50, 388.83, 740, "k2_05a_slow")

# 5b. Oner 全臉「너네 빠르면 안 되지」 Oner 臉 388.87–390.58，取 388.90–390.57（M1：不再含 Peyz 的 0.4 秒）
if want("k2_05b_fast"):
    build_fullscreen_face("kr02_s2", 388.90, 390.57, 900, "k2_05b_fast", xmax=1640)

# 5c. Oner 視角遊戲＋ONER 框「괜찮아 너?」（原片字幕 390.9 出現），遊戲畫面 390.60 起，取 390.63–391.80
if want("k2_05c_uok"):
    build_stack("kr02_s2", 390.63, 391.80, GAME_TOP, ONER_CAM, "k2_05c_uok")

# 6. Oner 視角＋ONER 框「넌 괜찮네」（原片字幕 401.8–403.0），403.0 換成 Peyz 視角，取 401.45–402.97（M6）
if want("k2_06_uok"):
    build_stack("kr02_s2", 401.45, 402.97, GAME_TOP, ONER_CAM, "k2_06_uok")

# 7a. Peyz 視角，鏡頭外 Oner「괜찮아?」（綠字 408.3 出現；聲音 408.4–408.8）→ 只放遊戲（新規 1）
if want("k2_07a_oner_off"):
    build_game_only("kr02_s2", 408.0, 409.2, (590, 70), "k2_07a_oner_off")

# 7b. Peyz「아 하지 마」（白字 409.3–410.5；聲音 409.3–410.1）→ 上遊戲＋下 PEYZ 框
if want("k2_07b_peyz_stop"):
    build_stack("kr02_s2", 409.2, 410.45, GAME_TOP, PEYZ_CAM, "k2_07b_peyz_stop")

# 7c. 鏡頭外 Oner「진짜 너네 괜찮아?」（綠字 410.6–411.3；聲音 410.55–411.25）→ 只放遊戲
if want("k2_07c_oner_off2"):
    build_game_only("kr02_s2", 410.45, 411.45, (590, 70), "k2_07c_oner_off2")

# 8. 回城心理戰（Peyz 視角 423.33 起；M6 取 423.37–429.30）：放大克黎思妲回城的位置
if want("k2_08_recall"):
    build_game_only("kr02_s3", 423.37, 429.30, (590, 110), "k2_08_recall")

# 9a. 「아직도 그렇게 생각해?」（434.8–437.0）「야 근데 나 진짜 없는데 괜찮나?」（437.2–438.9）
#     起點 434.75：避開上一句「진짜로?」綠字殘影
if want("k2_09a_still"):
    build_game_only("kr02_s3", 434.75, 441.60, (590, 60), "k2_09a_still")

# 9b. Peyz「괜찮은 거 같은데?」（442.2–443.0）→ Oner「아 사고 났다 이거」（444.2–445.2）「나 없는데」（445.4–446.0，聲音到 445.9）
#     M2：終點 446.10（445.95–446.15 是句尾靜音），放大團戰中心
if want("k2_09b_uhoh"):
    build_game_only("kr02_s3", 441.60, 446.10, (590, 300), "k2_09b_uhoh")

# 10. Oner 視角被終結後大笑（어! 491.1–492.5／진짜로? 492.6–494.4／와하하ㅋㅋㅋ 잠깐만 494.6–496.2）
if want("k2_10_laugh"):
    build_stack("kr02_s4", 490.8, 496.2, GAME_TOP, ONER_CAM, "k2_10_laugh")

# 11a. Oner 全臉側臉笑「괜찮아?」 Oner 臉 508.45–509.43，取 508.48–509.42
if want("k2_11a_uok_end"):
    build_fullscreen_face("kr02_s4", 508.48, 509.42, 740, "k2_11a_uok_end")

# 11b. Peyz 全臉「케일 세다」 Peyz 臉 509.44–510.28，取 509.47–510.26
if want("k2_11b_kayle"):
    build_fullscreen_face("kr02_s4", 509.47, 510.26, 680, "k2_11b_kayle")

# 11c. Oner 視角計分板 34 比 14 → 攻主堡（主堡剩一小格血，沒有爆炸畫面）→ 回自家基地 → Oner 摀臉（513.0）；513.4 切到 Discord 之前收
if want("k2_11c_nexus"):
    build_stack("kr02_s4", 510.32, 513.30, GAME_TOP, ONER_CAM, "k2_11c_nexus")

print("DONE kr02 clips")
