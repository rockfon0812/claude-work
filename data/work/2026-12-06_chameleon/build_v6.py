"""《Faker 的繪畫教室》16:9 長片 v6（data/pipeline_kr/2026-12-08/fix_chameleon_long_v6.md；使用者 12-09 親自看片回饋）。

v5.1 → v6：
1. 出題畫面一律用原片完整 16:9、正常大小（不放大、不裁切），而且改挑「正常距離」的那一格（不用 T1 推近的特寫）。
   揭曉前把會洩漏答案的遊戲名牌（👍／🔍＋玩家名）和下方觀戰欄的名字霧化；T1 浮水印、角標、燒錄字幕一律不動。
2. 每一題的框都依 1080p 原格人眼重新定位（座標見 TARGETS，探勘圖在 v6_probe/）：
   - 第 1 題 金教練：乳牛立牌「旁邊那一小塊黑色突起」（不是立牌本身）。原片 900.0s。
   - Keria（定格拆解）：餐桌盤子上「那一坨咖啡色」。原片 580.5s（v5 框到的綠色人其實是鬼 Zeus）。
   - 第 2 題 Oner：布幔下方「和棕色木牆混在一起」的張手人形。原片 604.0s（v5 框成天花板窗簾，錯）。
   - 第 3 題 Faker：上層架子右端的生牛肉。原片 624.02s；第二步換成 624.15s 原片「答案確認」變紅的那一格。
   - 第 4 題 金教練：沙發右邊盤腿的「機器人」。原片 934.0s（v5 用 T1 推近特寫 958.5s）。
   - 第 5 題 Faker：貓臉＋「肉」字一整條（頭畫成上方海報的貓臉、身體畫成肉字；v6.1 依複審改）。原片 1123.0s。
   - 破綻定格：1129.0s 頭頂掉漆的位置（v5 框到招牌右邊的空牆，錯）。
3. 旁白、字幕、an02、an04、說明欄跟著改；揭曉仍在旁白念完「一」之後（重跑 TTS 量逐詞時間）。
4. v5.1 已完成的部分（「暗架」→「架上」、說明欄問句）保留。

用法： python data/work/2026-12-06_chameleon/build_v6.py [fz] [anim] [plan]
"""
import json
import runpy
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter
import numpy as np

ROOT = Path(r"d:\Projects\lol-shorts-agent")
WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
V51_PLAN_BACKUP = WORK / "plan_long_v51_backup.json"
PLAN = ROOT / "data" / "plans" / "2026-12-06_t1-chameleon-long.json"
if not V51_PLAN_BACKUP.exists():
    raise SystemExit("先備份 v5.1 plan 到 plan_long_v51_backup.json")

_argv = sys.argv
sys.argv = [str(WORK / "build_v5.py"), "none"]
_ns = runpy.run_path(str(WORK / "build_v5.py"))
sys.argv = _argv
G = _ns["build_challenge"].__globals__
W, H, FPS = G["W"], G["H"], G["FPS"]
f_pill, f_count, f_sub, f_tag, f_h1, f_h2, f_body, f_small = (
    G[k] for k in ("f_pill", "f_count", "f_sub", "f_tag", "f_h1", "f_h2", "f_body", "f_small"))
draw_centered_pill, draw_badge, writer, close, blurred_bg, fade, rel = (
    G[k] for k in ("draw_centered_pill", "draw_badge", "writer", "close", "blurred_bg", "fade", "rel"))
tts = G["tts"]
VOICE, RATE, SAY_AT = G["VOICE"], G["RATE"], G["SAY_AT"]

FZ = WORK / "v6_freeze"
AN = WORK / "v6_anim"
TT = WORK / "v6_tts"
VER = WORK / "v6_verify"
for d in (FZ, AN, TT, VER):
    d.mkdir(parents=True, exist_ok=True)

ONLY = set(sys.argv[1:])


def want(k):
    return not ONLY or k in ONLY


# ------------------------------------------------------------------------------
# 目標座標（1080p 原尺寸、人眼逐格確認；探勘圖 v6_probe/*.jpg）
# ------------------------------------------------------------------------------
BAR = (860, 1034, 1060, 1079)          # 下方觀戰欄的玩家名字（藍條正中央）
# pip＝揭曉第一步的特寫範圍（4:3、以目標為中心）；pip2＝第二步更近的特寫
TARGETS = {
    "fz03": dict(src=900.0, raw="fz03_farm_cow_raw.png", box=(535, 630, 618, 768),
                 pip=(450, 604, 703, 794), fog=[(482, 420, 604, 488), BAR]),           # 乳牛立牌旁的黑色突起
    "fz02": dict(src=604.0, raw="fz02_oner_wall_raw.png", box=(944, 396, 1022, 460),
                 pip=(883, 353, 1083, 503), fog=[(922, 332, 1048, 399), BAR]),         # 棕牆上的張手人形
    "fz01": dict(src=624.02, raw="fz01_beef_raw.png", box=(1095, 595, 1205, 690), pip=(1040, 560, 1260, 725), gain=1.9,  # v6.1 收緊（複審建議）
                 src2=624.15, raw2="fz01_beef_raw2.png", box2=(1010, 602, 1145, 700), pip2=(977, 576, 1177, 726),
                 fog=[(1070, 366, 1190, 434), BAR]),                                    # 上層架子右端的生牛肉
    "fz04": dict(src=934.0, raw="fz04_robot_raw.png", box=(875, 440, 1020, 710),
                 pip=(747, 425, 1147, 725), pip2=(857, 436, 1037, 571),
                 fog=[(898, 168, 1022, 234), BAR]),                                     # 沙發右邊盤腿的「機器人」
    "fz05": dict(src=1123.0, raw="fz05_meat_sign_raw.png", box=(852, 218, 1080, 678),   # v6.1：貓臉（頭）＋「肉」字（身體）一整條
                 pip=(838, 205, 1094, 695), pip2=(850, 212, 1080, 517), pip_max=(480, 590),
                 fog=[(902, 304, 1022, 372), BAR]),                                     # 名牌 faker 在貓下巴
    "fz00": dict(src=580.5, raw="fz00_keria_table_raw.png", box=(888, 482, 1024, 606),
                 pip=(841, 458, 1071, 630)),                                            # 盤子上那坨咖啡色
    "fz06": dict(src=1129.0, raw="fz06_paint_peel_raw.png", box=(845, 280, 1055, 405),
                 pip=(810, 237, 1090, 447)),                                            # 頭頂掉漆
}


def load(name):
    return Image.open(FZ / name).convert("RGBA")


def fog(im, boxes, radius=5, grow=4):
    """把 boxes 內的遊戲名牌（白字、黑邊、黃色讚、紅色放大鏡）用周圍背景補掉，再輕微霧化補過的地方。
    v5.1 用整塊高斯模糊，會留下一團彩色霧（等於指著答案）；v6 只動字和圖示的像素，框外完全不動。"""
    import cv2
    import numpy as np
    out = np.array(im.convert("RGB"))
    for (x1, y1, x2, y2) in boxes:
        reg = out[y1:y2, x1:x2].astype(np.int16)
        r, g, b = reg[..., 0], reg[..., 1], reg[..., 2]
        mx, mn = reg.max(-1), reg.min(-1)
        white = (mn > 165) & (mx - mn < 70)
        yellow = (r > 180) & (g > 130) & (b < 100)
        red = (r > 140) & (g < 90) & (b < 100)
        m = ((white | yellow | red) * 255).astype(np.uint8)
        m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
        pad = 12
        X1, Y1, X2, Y2 = max(0, x1 - pad), max(0, y1 - pad), min(W, x2 + pad), min(H, y2 + pad)
        big = out[Y1:Y2, X1:X2].copy()
        bm = np.zeros(big.shape[:2], np.uint8)
        bm[y1 - Y1:y2 - Y1, x1 - X1:x2 - X1] = m
        fixed = cv2.inpaint(cv2.cvtColor(big, cv2.COLOR_RGB2BGR), bm, 7, cv2.INPAINT_TELEA)
        fixed = cv2.cvtColor(fixed, cv2.COLOR_BGR2RGB)
        soft = cv2.GaussianBlur(fixed, (0, 0), radius)
        a = cv2.GaussianBlur((bm > 0).astype(np.float32), (0, 0), 2)[..., None]
        big = (fixed * (1 - a) + soft * a).astype(np.uint8)
        out[Y1:Y2, X1:X2] = np.where((bm > 0)[..., None] | (a > 0.05), big, out[Y1:Y2, X1:X2])
    return Image.fromarray(out).convert("RGBA")


if ONLY == {"fogtest"}:      # 只輸出霧化前後對照（v6_probe/fog_*.png），不做其他事
    for k, T in TARGETS.items():
        if not T.get("fog"):
            continue
        im = load(T["raw"])
        fo = fog(im, T["fog"])
        x1, y1, x2, y2 = T["fog"][0]
        box = (max(0, x1 - 80), max(0, y1 - 60), min(W, x2 + 80), min(H, max(y2 + 60, T["box"][3] + 20)))
        a, b = im.crop(box), fo.crop(box)
        sheet = Image.new("RGB", (a.width * 2 + 10, a.height), (0, 0, 0))
        sheet.paste(a.convert("RGB"), (0, 0))
        sheet.paste(b.convert("RGB"), (a.width + 10, 0))
        sheet = sheet.resize((sheet.width * 2, sheet.height * 2))
        sheet.save(WORK / "v6_probe" / f"fog_{k}.png")
        bar = fo.crop((600, 1020, 1320, 1080)).convert("RGB")
        bar.save(WORK / "v6_probe" / f"fogbar_{k}.png")
    raise SystemExit("fogtest done")


def pip_for(box, min_w=230, k=2.4, aspect=4 / 3):
    """以目標為中心的 4:3 特寫範圍（寬＝目標的 k 倍，至少 min_w），超出畫面就平移回來。"""
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    w = max(min_w, (x2 - x1) * k, (y2 - y1) * k * aspect)
    h = w / aspect
    a, b = cx - w / 2, cy - h / 2
    a, b = min(max(0, a), W - w), min(max(0, b), H - h)
    return (int(a), int(b), int(a + w), int(b + h))


def make_pip(base_im, box, max_w=480, max_h=360):
    crop_im = base_im.crop(box)
    cw, ch = box[2] - box[0], box[3] - box[1]
    pw = max_w
    ph = int(round(pw * ch / cw))
    if ph > max_h:
        ph = max_h
        pw = int(round(ph * cw / ch))
    return crop_im.resize((pw, ph), Image.Resampling.LANCZOS), pw / cw


def shrink(box, k=0.16):
    w, h = box[2] - box[0], box[3] - box[1]
    return (int(box[0] + w * k), int(box[1] + h * k), int(box[2] - w * k), int(box[3] - h * k))


def countdown_timing(name, say):
    words = tts(say, TT / f"{name}.mp3", VOICE, RATE)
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
    t = {"t3": SAY_AT + w3[0], "t2": SAY_AT + w2[0], "t1": SAY_AT + w1[0], "one_end": one_end,
         "ans_start": ans_start, "say_end": SAY_AT + words[-1][1], "reveal": round(reveal, 3)}
    print(f"  {name}: 三 {t['t3']:.2f}｜二 {t['t2']:.2f}｜一 {t['t1']:.2f}–{t['one_end']:.2f}｜答案開口 {t['ans_start']:.2f}"
          f"｜揭曉 {t['reveal']:.2f}｜旁白結束 {t['say_end']:.2f}", flush=True)
    return t


def draw_reveal(cur, t0, boxes, pip_im, zoom, pip_pos, note, cap_color, line_color, insight, ins_alpha, title, e1):
    frame = cur.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rectangle([0, 0, W, H], fill=(0, 0, 0, int(82 * e1)))
    frame = Image.alpha_composite(frame, ov)
    for (bx1, by1, bx2, by2) in boxes:
        frame.paste(cur.crop((bx1, by1, bx2, by2)), (bx1, by1))
    ov2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr2 = ImageDraw.Draw(ov2)
    pulse = 6 + int(3 * abs(((t0 * 3.0) % 2.0) - 1.0))
    for (bx1, by1, bx2, by2) in boxes:
        dr2.rounded_rectangle([bx1 - 12, by1 - 12, bx2 + 12, by2 + 12], radius=14, outline=(255, 255, 255, int(225 * e1)), width=3)
        dr2.rounded_rectangle([bx1 - 8, by1 - 8, bx2 + 8, by2 + 8], radius=12, outline=(255, 36, 76, int(255 * e1)), width=pulse)
    pw, ph = pip_im.size
    cur_x = int(pip_pos[0] + (1.0 - e1) * (260 if pip_pos[0] > 960 else -260))
    cur_y = pip_pos[1]
    b = boxes[0]
    b_cx, b_cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    cb = dr2.textbbox((0, 0), note, font=f_sub)
    cap_w = cb[2] - cb[0]
    box_w = max(pw, cap_w + 36)
    # 連線：從目標框邊緣連到特寫框（不畫穿過目標）
    if cur_x > b_cx:
        sx, ex = b[2] + 12, cur_x - 10
    else:
        sx, ex = b[0] - 12, cur_x + box_w + 10
    dr2.line([(sx, b_cy), (ex, cur_y + ph // 2)], fill=(*line_color, int(245 * e1)), width=5)
    extra_h = 56 + (52 if insight else 0)
    dr2.rounded_rectangle([cur_x - 10, cur_y - 10, cur_x + box_w + 10, cur_y + ph + extra_h], radius=18,
                          fill=(15, 23, 42, int(242 * e1)), outline=(*line_color, int(255 * e1)), width=6)
    frame = Image.alpha_composite(frame, ov2)
    frame.paste(pip_im, (cur_x + (box_w - pw) // 2, cur_y))
    ov3 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr3 = ImageDraw.Draw(ov3)
    dr3.text((cur_x + (box_w - cap_w) // 2, cur_y + ph + 12), note, font=f_sub, fill=(*cap_color, int(255 * e1)))
    if insight:
        ib = dr3.textbbox((0, 0), insight, font=f_sub)
        iw = ib[2] - ib[0]
        dr3.rounded_rectangle([cur_x + 12, cur_y + ph + 54, cur_x + box_w - 12, cur_y + ph + 98], radius=10,
                              fill=(225, 29, 72, int(230 * ins_alpha)))
        dr3.text((cur_x + (box_w - iw) // 2, cur_y + ph + 60), insight, font=f_sub, fill=(255, 255, 255, int(255 * ins_alpha)))
    draw_centered_pill(dr3, 34, title, f_pill, (225, 29, 72, int(242 * e1)), (255, 255, 255))
    return Image.alpha_composite(frame, ov3)


def build_challenge(key, name, say, pip_pos, question, reveal_title, note_s1, note_s2, insight_s2,
                    s1_len=2.3, s2_len=2.5):
    T = TARGETS[key]
    tm = countdown_timing(name, say)
    reveal = tm["reveal"]
    step2_t = reveal + s1_len
    dur = round(max(step2_t + s2_len, tm["say_end"] + 0.75), 2)
    base = load(T["raw"])
    base2 = load(T["raw2"]) if T.get("raw2") else base
    box, box2 = T["box"], T.get("box2", T["box"])
    pre = fog(base, T.get("fog", []))
    pb1 = T.get("pip") or pip_for(box)
    pb2 = T.get("pip2") or shrink(pb1)
    pm = T.get("pip_max", (480, 360))
    pip1, z1 = make_pip(base, pb1, *pm)
    pip2, z2 = make_pip(base2, pb2, *pm)
    lab1 = "放大"
    if T.get("gain"):      # 目標在陰影裡：只把特寫框調亮（主畫面不動），字卡註明「調亮」
        # v6 修：線性 1.9x 仍太暗 → 改 gamma 0.5（暗部拉亮、亮部不爆），再 ×1.15
        a = np.asarray(pip1.convert("RGB")).astype(np.float32) / 255.0
        a = np.clip((a ** 0.5) * 255 * 1.15, 0, 255).astype(np.uint8)
        pip1 = Image.fromarray(a, "RGB").convert("RGBA")
        lab1 = "放大＋調亮"
    shots = {"question": tm["t3"] + 0.25, "reveal1": reveal + 1.2, "reveal2": step2_t + 1.2}
    out = FZ / f"{name}.mp4"
    proc = writer(out)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        if t < reveal:
            frame = pre.copy()
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(ov)
            draw_centered_pill(dr, 34, f"熊博士找人挑戰｜{question}", f_pill, (15, 23, 42, 232), (255, 224, 0))
            cx, cy, r = 1765, 290, 68
            if t < tm["t3"]:
                cd, frac = "?", (t * 1.6) % 1.0
            elif t < tm["t2"]:
                cd, frac = "3", (t - tm["t3"]) / (tm["t2"] - tm["t3"])
            elif t < tm["t1"]:
                cd, frac = "2", (t - tm["t2"]) / (tm["t1"] - tm["t2"])
            else:
                cd, frac = "1", min(1.0, (t - tm["t1"]) / max(reveal - tm["t1"], 0.01))
            pr = int(r + 16 * (1.0 - frac))
            dr.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=(255, 224, 0, int(190 * (1.0 - frac))), width=5)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(225, 29, 72, 238), outline=(255, 255, 255, 255), width=6)
            if cd != "?":
                dr.arc([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], start=-90,
                       end=-90 + int(360 * (1.0 - frac)), fill=(255, 224, 0, 255), width=7)
            bb = dr.textbbox((0, 0), cd, font=f_count)
            dr.text((cx - (bb[2] - bb[0]) // 2 - bb[0], cy - (bb[3] - bb[1]) // 2 - bb[1]), cd, font=f_count, fill=(255, 255, 255))
            frame = Image.alpha_composite(frame, ov)
        else:
            in_s2 = t >= step2_t
            e1 = 1.0 - (1.0 - min(1.0, (t - reveal) / 0.45)) ** 3
            e2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.45))) ** 3
            if in_s2:
                frame = draw_reveal(base2, t, [box2], pip2, z2, pip_pos, f"{z2:.1f}x 特寫｜{note_s2}", (125, 211, 252),
                                    (56, 189, 248), insight_s2, e2, reveal_title, 1.0)
            else:
                frame = draw_reveal(base, t, [box], pip1, z1, pip_pos, f"{z1:.1f}x {lab1}｜{note_s1}", (255, 224, 0),
                                    (255, 224, 0), None, 0.0, reveal_title, e1)
        for lab, st in shots.items():
            if abs(t - st) < 0.5 / FPS:
                frame.convert("RGB").save(VER / f"{key}_{lab}.png")
        proc.stdin.write(frame.convert("RGB").tobytes())
    close(proc, name)
    print(f"BUILT V6 {name}: {dur:.2f}s（揭曉 {reveal:.2f}s；放大 {z1:.1f}x／{z2:.1f}x；特寫範圍 {pb1}）", flush=True)
    return {"file": rel(out), "dur": dur, "timing": tm, "pip_box": pb1, "zoom": round(z1, 2)}


def build_quick_freeze(key, name, dur, pip_pos, title, note1, insight2):
    T = TARGETS[key]
    base = load(T["raw"])
    box = T["box"]
    pb1 = T.get("pip") or pip_for(box)
    pip1, z1 = make_pip(base, pb1)
    pip2, z2 = make_pip(base, T.get("pip2") or shrink(pb1))
    step2_t = dur * 0.50
    out = FZ / f"{name}.mp4"
    proc = writer(out)
    for fi in range(int(round(dur * FPS))):
        t = fi / FPS
        in_s2 = t >= step2_t
        e1 = 1.0 - (1.0 - min(1.0, t / 0.45)) ** 3
        e2 = 1.0 - (1.0 - min(1.0, max(0.0, (t - step2_t) / 0.40))) ** 3
        if in_s2:
            frame = draw_reveal(base, t, [box], pip2, z2, pip_pos, f"{z2:.1f}x 特寫｜{insight2}", (125, 211, 252),
                                (56, 189, 248), None, e2, title, 1.0)
        else:
            frame = draw_reveal(base, t, [box], pip1, z1, pip_pos, f"{z1:.1f}x 放大｜{note1}", (255, 224, 0),
                                (255, 224, 0), None, 0.0, title, e1)
        if abs(t - 1.5) < 0.5 / FPS:
            frame.convert("RGB").save(VER / f"{key}_reveal1.png")
        if abs(t - (step2_t + 1.2)) < 0.5 / FPS:
            frame.convert("RGB").save(VER / f"{key}_reveal2.png")
        proc.stdin.write(frame.convert("RGB").tobytes())
    close(proc, name)
    print(f"BUILT V6 QUICK {name}: {dur:.1f}s（放大 {z1:.1f}x／{z2:.1f}x；特寫範圍 {pb1}）", flush=True)
    return rel(out)


SAY = {
    "fz03": "三秒找出這裡藏了誰？三、二、一！金教練就是乳牛立牌旁邊那一小塊突起！",
    "fz02": "再來！三秒找得到 Oner 嗎？三、二、一！他混在棕色牆壁裡！",
    "fz01": "再一題！三秒找得到 Faker 嗎？三、二、一！他變成一塊生牛肉！",
    "fz04": "三秒看這角落，哪個是假的？三、二、一！右邊機器人是玩家！",
    "fz05": "壓軸三秒！Faker 藏在哪？三、二、一！就貼在肉字招牌上！",
}
SAY_KERIA = "放大看，Keria 偽裝成餐桌上一坨咖啡色，撐得住嗎？"
SAY_PEEL = "連隊友都說絕對找不到，但放大一看，頭頂突然露出破綻！"
SAY_AN02 = ("熊博士觀點推論：同一局有兩種躲法。金教練走融圖派，貼在乳牛立牌旁當突起；Oner 說自己在玩心理戰。"
            "結果 Oner 撐到全場只剩他一人，最後約七秒才被 Peanut 找到！")
SAY_AN04 = "熊博士觀點：金教練綜藝第一、Faker 技術第一！留言投票，點旁邊看下一支，訂閱熊博士！"

TIMING_JSON = FZ / "challenge_timing.json"
CH = {}
import os  # noqa: E402
ONLY_KEYS = set(filter(None, os.environ.get("V6_KEYS", "").split(",")))   # v6.1：只重做指定題（其他題沿用 challenge_timing.json）


def todo(k):
    return not ONLY_KEYS or k in ONLY_KEYS


if want("fz"):
    if ONLY_KEYS:
        CH = json.loads(TIMING_JSON.read_text(encoding="utf-8"))
    if todo("fz03"):
        CH["fz03"] = build_challenge(
        "fz03", "fz03_farm_cow", SAY["fz03"], pip_pos=(1150, 250),
        question="3 秒內找出：這裡藏了誰？", reveal_title="真相揭曉：金教練就是立牌旁的小突起！",
        note_s1="乳牛立牌旁的黑色突起", note_s2="黑白配色貼著立牌邊緣", insight_s2="擊殺訊息：Peanut 找到金教練")
    if todo("fz02"):
        CH["fz02"] = build_challenge(
        "fz02", "fz02_oner_wall", SAY["fz02"], pip_pos=(1250, 250),
        question="3 秒內找得到 Oner 藏在哪嗎？", reveal_title="真相揭曉：Oner 混在棕色牆壁裡！",
        note_s1="布幔下方的棕色人形", note_s2="張開雙手貼牆，和木板同色", insight_s2="Keria：這要怎麼抓啦？")
    if todo("fz01"):
        CH["fz01"] = build_challenge(
        "fz01", "fz01_beef", SAY["fz01"], pip_pos=(1300, 250),
        question="3 秒內找得到 Faker 藏在哪嗎？", reveal_title="真相揭曉：Faker 變成架上的生牛肉！",
        note_s1="上層架子右端那塊肉", note_s2="原片答案確認：變紅的就是他", insight_s2="一整架生牛肉，只有這塊是 Faker")
    if todo("fz04"):
        CH["fz04"] = build_challenge(
        "fz04", "fz04_robot", SAY["fz04"], pip_pos=(1300, 250),
        question="3 秒內找出哪個物體是假的？", reveal_title="真相揭曉：右邊盤腿機器人是金教練！",
        note_s1="右邊盤腿的「機器人」", note_s2="人形身體畫成機器人", insight_s2="隊友口中的金教練神偽裝")
    if todo("fz05"):
        CH["fz05"] = build_challenge(
        "fz05", "fz05_meat_sign", SAY["fz05"], pip_pos=(1300, 190),
        question="3 秒內找出 Faker 藏在哪？", reveal_title="Faker 把自己畫成貓臉＋『肉』字招牌！",
        note_s1="貓臉＋『肉』字，一整條都是他", note_s2="頭畫成貓臉，身體畫成『肉』字", insight_s2="連隊友都說：絕對找不到")
    TIMING_JSON.write_text(json.dumps(CH, ensure_ascii=False, indent=2), encoding="utf-8")
    if todo("fz00"):
        build_quick_freeze("fz00", "fz00_keria_table", 6.5, pip_pos=(1300, 250),
                       title="熊博士拆解｜Keria 怎麼刷破千分？", note1="餐桌盤子上那坨咖啡色", insight2="Keria 縮成一坨放在盤子上")
    if todo("fz06"):
        build_quick_freeze("fz06", "fz06_paint_peel", 6.6, pip_pos=(1300, 250),
                       title="熊博士拆解｜神偽裝破功的關鍵瞬間！", note1="頭頂油漆突然脫落露餡", insight2="擊殺訊息：金教練找到 Faker")
else:
    CH = json.loads(TIMING_JSON.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------
# 動畫：an02（流派 A 文字）、an04（選項 C）
# ------------------------------------------------------------------------------
def build_an02(dur):
    bg = blurred_bg(883.0, dim=0.74)
    proc = writer(AN / "an02_viewpoint1_farm.mp4")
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
        dr.text((135, 280), "• 代表：金教練（乳牛立牌旁的小突起）", font=f_body, fill=(241, 245, 249, int(255 * a)))
        dr.text((135, 335), "• 做法：黑白配色貼著立牌，鬼貼臉也要多看兩眼", font=f_body, fill=(241, 245, 249, int(255 * a)))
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
        img = Image.alpha_composite(frame, ov).convert("RGB")
        if fi == int(dur * 0.30 * FPS):
            img.save(VER / "an02_text.png")
        proc.stdin.write(img.tobytes())
    close(proc, "an02 v6")
    print(f"BUILT V6 an02 {dur}s", flush=True)


def build_an04(dur=10.5):
    bg = blurred_bg(937.0, dim=0.72)
    proc = writer(AN / "an04_conclusion_vote.mp4")
    opts = [
        ("選項 A", "金教練 Roach｜藍白機器人並排坐沙發", (22, 163, 74), (100, 380)),
        ("選項 B", "Faker｜「肉」字招牌＆架上生牛肉", (225, 29, 72), (985, 380)),
        ("選項 C", "金教練乳牛旁突起＆Oner 融入棕色牆", (234, 179, 8), (100, 560)),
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
        img = Image.alpha_composite(frame, ov).convert("RGB")
        if fi == int(7.0 * FPS):
            img.save(VER / "an04_vote.png")
        proc.stdin.write(img.tobytes())
    close(proc, "an04 v6")
    print(f"BUILT V6 an04 {dur}s", flush=True)


AN02_DUR = 17.5
if want("anim"):
    build_an02(AN02_DUR)
    build_an04(10.5)

# ------------------------------------------------------------------------------
# plan（以 v5.1 為底，只換找人題／定格／an02／an04 與對應文字）
# ------------------------------------------------------------------------------
DESC = (
    "T1 官方 2026 年 12 月 6 日實況《페이커의 그림 교실》（Faker 的繪畫教室）熊博士拆解排行版！\n\n"
    "Zeus、Oner、Faker、Keria、教練 Roach，加上老朋友 Peanut 與 Untara 一起玩塗色躲貓貓《Meccha Chameleon》！"
    "本片依「偽裝難度 × 隊友反應」精選 5 大名場面，加上「3 秒找人挑戰」（原片正常大小，揭曉才放大）、兩段熊博士觀點圖解，以及精選韓文原聲：\n"
    "・第 5 名 糖果屋：當鬼的 Untara 擺出標準姿勢，為什麼被全場吐槽？\n"
    "・第 4 名 農場：鬼貼臉都抓不到人？說自己在玩心理戰的選手，撐得到最後嗎？\n"
    "・第 3 名 廚房：有人開局就破千分，之後 Oner 和 Faker 又藏在哪？\n"
    "・第 2 名 玩具屋：誰的偽裝笑翻全隊？排行又是誰後來居上？\n"
    "・第 1 名 居酒屋壓軸：連隊友都說絕對找不到的偽裝，撐得住嗎？\n\n"
    "延伸看：同系列短片精華（金教練藍白機器人／Faker 神級偽裝／Keria 破千分）\n"
    "訂閱熊博士，每週持續更新 T1／LCK 電競拆解與實況精華！"
)

if want("plan"):
    plan = json.loads(V51_PLAN_BACKUP.read_text(encoding="utf-8"))
    p0 = plan[0]
    segs = p0["segments"]

    def find(sub):
        hits = [i for i, s in enumerate(segs) if sub in str(s.get("url", ""))]
        assert len(hits) == 1, (sub, hits)
        return hits[0]

    def set_clip(i, path, dur, say, note, sfx=None):
        s = segs[i]
        s["url"], s["start"], s["end"] = path, 0.0, round(dur, 2)
        s["say"], s["note"], s["source_text"] = say, note, note
        if sfx:
            s["sfx"] = sfx

    order = [("fz03_farm_cow", "fz03", 1, 900.0), ("fz02_curtain", "fz02", 2, 604.0), ("fz01_steak", "fz01", 3, 624.02),
             ("fz04_robot", "fz04", 4, 934.0), ("fz05_cat", "fz05", 5, 1123.0)]
    for old, key, n, src in order:
        c = CH[key]
        tm = c["timing"]
        set_clip(find(old), c["file"], c["dur"], SAY[key],
                 f"互動找人挑戰 #{n}：原片 {src}s 完整 16:9 正常大小出題（名牌霧化），揭曉 {tm['reveal']:.2f}s"
                 f"（念完「一」{tm['one_end']:.2f}s）")
    set_clip(find("fz00_keria_table"), rel(FZ / "fz00_keria_table.mp4"), 6.5, SAY_KERIA,
             "580.5s 定格拆解 Keria 藏點（餐桌盤子上那坨咖啡色）")
    set_clip(find("fz06_paint_peel"), rel(FZ / "fz06_paint_peel.mp4"), 6.6, SAY_PEEL,
             "1129.0s 定格拆解（頭頂掉漆；擊殺訊息：金教練找到 Faker）")
    set_clip(find("an02_viewpoint1_farm"), rel(AN / "an02_viewpoint1_farm.mp4"), AN02_DUR, SAY_AN02,
             "熊博士觀點 #1：同一局兩種躲法＋原片時間軸")
    set_clip(find("an04_conclusion_vote"), rel(AN / "an04_conclusion_vote.mp4"), 10.5, SAY_AN04, "兩階段總結＋投票")
    for s in segs:
        if s.get("url") == "data/work/idea5zqo020.mp4":
            if s["start"] == 905.4:
                s["note"] = s["source_text"] = "905.4-913.6s 鏡頭外的找人者發現乳牛立牌旁的金教練"
            if s["start"] == 601.5:
                s["note"] = s["source_text"] = "601.5-605.4s Keria 稱讚混在棕牆裡的 Oner（砍掉 605.4 後的 T1 緊張橋段）"
    p0["description"] = DESC
    p0["design"] = ("v6（使用者 12-09 看片回饋，fix_chameleon_long_v6.md）：5 題出題改用原片完整 16:9 正常大小的那一格（不用 T1 推近特寫），"
                    "揭曉前霧化遊戲名牌與觀戰欄名字；每題框依 1080p 原格人眼重新定位（金教練＝乳牛立牌旁的小突起、"
                    "Keria＝餐桌上那坨咖啡色、Oner＝混在棕色牆壁、Faker＝生牛肉／貓臉＋「肉」字一整條〔v6.1 依複審改框〕）；揭曉仍在念完「一」之後。"
                    "｜" + p0.get("design", ""))
    # 比例（原片動態畫面＝T1 原片段；定格／動畫／卡片／片尾另計）
    cat = {"t1": 0.0, "freeze": 0.0, "anim": 0.0, "cards": 0.0, "outro": 0.0}
    for s in segs:
        d = float(s.get("seconds") or (s["end"] - s["start"]))
        u = str(s.get("url", ""))
        k = ("cards" if "image" in s else "freeze" if "_freeze" in u else "anim" if "_anim" in u
             else "outro" if "bear_outro" in u else "t1")
        cat[k] += d
    total = sum(cat.values())
    print(f"V6 plan 合計 {total:.2f}s，{len(segs)} 段；T1 動態 {cat['t1']:.2f}s＝{cat['t1'] / total * 100:.1f}%"
          f"（定格 {cat['freeze']:.1f}s、動畫 {cat['anim']:.1f}s、卡 {cat['cards']:.1f}s、片尾 {cat['outro']:.1f}s）", flush=True)
    PLAN.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print("WROTE V6 PLAN ->", PLAN, flush=True)
