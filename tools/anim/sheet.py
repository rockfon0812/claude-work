"""角色設定表：所有姿勢與表情一張圖（assets/bear/character_sheet.png）。"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from common import ROOT
from . import bear as B
from .gfx import paste, rounded_rect, text_sprite, vgradient

OUT = ROOT / "assets" / "bear" / "character_sheet.png"

POSE_NAMES = {"rest": "待機 rest", "point": "教鞭指示 point", "explain": "攤手解說 explain",
              "think": "思考 think", "wave": "揮手 wave"}
EYE_NAMES = {"open": "睜眼 open", "half": "半閉 half", "closed": "閉眼 closed"}
MOUTH_NAMES = {"closed": "閉嘴 closed", "small": "小開 small", "wide": "大開 wide"}
BROW_NAMES = {"neutral": "平常 neutral", "raised": "挑眉 raised", "serious": "嚴肅 serious"}


def make_sheet(out: Path = OUT, force: bool = False) -> Path:
    sp = B.build_sprites(force=force)
    rig = B.BearRig(sp)
    W, H = 3000, 1900
    img = vgradient((W, H), (250, 244, 232), (236, 226, 208)).convert("RGBA")
    d = ImageDraw.Draw(img)
    paste(img, text_sprite("熊博士 Dr. Bear｜角色設定表", 76, (60, 40, 24)), 70, 40)
    paste(img, text_sprite("金棕絨毛・淺色口鼻・圓耳・黑豆眼・紅領結（取自原型絨毛熊的紅緞帶）・金框圓眼鏡・深藍學院外套・教鞭",
                           32, (110, 84, 60), bold=False), 74, 140)
    # 上排：五個姿勢
    h = 860
    for i in range(len(B.POSES)):
        paste(img, rounded_rect((580, 1000), 36, (255, 252, 246), (222, 206, 182), 3), 40 + i * 590, 210)
    x = 40
    for p in B.POSES:
        im = rig.compose(h, p, 0, "open", "closed", "raised" if p in ("wave", "explain") else
                         ("serious" if p == "think" else "neutral"), tilt=5 if p == "think" else 0)
        paste(img, im, x + 290 - im.width / 2 + (-70 if p == "point" else -30 if p in ("explain", "wave") else 0), 255)
        t = text_sprite(POSE_NAMES[p], 38, (80, 52, 30))
        paste(img, t, x + 290 - t.width / 2, 1150)
        x += 590
    # 下排：表情（頭部特寫）
    hh = 1100
    y0 = 1250
    groups = [("眼睛（眨眼用）", [("eyes", k, EYE_NAMES[k]) for k in B.EYES]),
              ("嘴型（對嘴用）", [("mouth", k, MOUTH_NAMES[k]) for k in B.MOUTHS]),
              ("眉毛（情緒）", [("brows", k, BROW_NAMES[k]) for k in B.BROWS])]
    x = 40
    for title, items in groups:
        t = text_sprite(title, 40, (60, 40, 24))
        paste(img, t, x + 10, y0)
        for i, (kind, k, name) in enumerate(items):
            args = {"eyes": "open", "mouth": "closed", "brows": "neutral"}
            args[kind] = k
            head = rig.head(hh, args["eyes"], args["mouth"], args["brows"], 0, False)
            card = rounded_rect((300, 330), 28, (255, 252, 246), (222, 206, 182), 3)
            cx = x + i * 312
            paste(img, card, cx, y0 + 70)
            # 只看臉部：裁掉耳朵上緣，縮到卡片大小
            crop = head.crop((int(head.width * 0.06), int(head.height * 0.02), int(head.width * 0.94),
                              int(head.height * 0.98)))
            s = min(270 / crop.width, 250 / crop.height)
            crop = crop.resize((int(crop.width * s), int(crop.height * s)), Image.LANCZOS)
            paste(img, crop, cx + 150 - crop.width / 2, y0 + 82)
            t = text_sprite(name, 28, (80, 52, 30))
            paste(img, t, cx + 150 - t.width / 2, y0 + 330 + 70 - 50)
        x += 3 * 312 + 40
    # 色票
    sw = [("毛色", B.FUR), ("口鼻", B.MUZZLE), ("領結", B.BOW), ("外套", B.JACKET), ("鏡框", B.GOLD),
          ("描邊", B.OUTLINE)]
    x = 70
    for name, c in sw:
        d.rounded_rectangle((x, 1790, x + 60, 1850), 12, fill=c, outline=(80, 60, 40), width=2)
        paste(img, text_sprite(f"{name} #{c[0]:02X}{c[1]:02X}{c[2]:02X}", 28, (80, 52, 30), bold=False), x + 72, 1800)
        x += 330
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return out


if __name__ == "__main__":
    print(make_sheet(force=True))


# ---------------------------------------------------------------- 真實絨毛熊


PLUSH_OUT = ROOT / "assets" / "bear" / "plush_sheet.png"


def make_plush_sheet(out: Path = PLUSH_OUT, force: bool = False) -> Path:
    """真實絨毛熊（照片人偶）設定表：5 個姿勢 × 有無眼鏡 × 亮／暗背景。"""
    from . import plush as PL
    rig = PL.PlushRig(PL.build(force=force))
    perf = PL.PlushPerformance({}, 10, None, 30)
    tw, th = 420, 470
    cols = len(PL.POSES)
    rows = [("亮背景・無眼鏡", (240, 234, 222), False), ("亮背景・戴眼鏡", (240, 234, 222), True),
            ("暗背景・無眼鏡", (28, 32, 44), False), ("暗背景・戴眼鏡", (28, 32, 44), True)]
    W, H = 60 + cols * (tw + 14), 190 + len(rows) * (th + 60)
    img = vgradient((W, H), (250, 244, 232), (236, 226, 208)).convert("RGBA")
    paste(img, text_sprite("熊博士｜真實絨毛熊人偶 設定表", 64, (60, 40, 24)), 40, 30)
    paste(img, text_sprite("照片去背＋分件（頭、身體、左右手）；說話時依旁白音量點頭／歪頭；眼鏡可開關；坐在書桌後",
                           28, (110, 84, 60), bold=False), 44, 116)
    y = 180
    for label, bg, gl in rows:
        paste(img, text_sprite(label, 30, (80, 52, 30)), 44, y)
        y += 46
        for i, pose in enumerate(PL.POSES):
            st = perf.state(0)
            st.update({"arm_r": PL.POSE_ARM[pose] + (8 if pose == "wave" else 0), "tilt": PL.POSE_TILT[pose],
                       "pointer": pose == "point", "sway": 0, "arm_l": 0, "head_dy": 0, "body_dy": 0})
            bear, ax, ay = rig.compose(560, st, gl)
            bb = bear.getbbox()
            bear = bear.crop(bb)
            s = min((tw - 20) / bear.width, (th - 70) / bear.height)
            bear = bear.resize((int(bear.width * s), int(bear.height * s)), Image.LANCZOS)
            tile = rounded_rect((tw, th), 24, bg + (255,))
            paste(tile, bear, (tw - bear.width) / 2, th - 56 - bear.height)
            t = text_sprite(POSE_NAMES[pose], 28, (230, 230, 230) if sum(bg) < 300 else (80, 52, 30))
            paste(tile, t, (tw - t.width) / 2, th - 46)
            paste(img, tile, 40 + i * (tw + 14), y)
        y += th + 14
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return out


PLUSH2_OUT = ROOT / "assets" / "bear" / "plush_v2_sheet.png"


def make_plush2_sheet(out: Path = PLUSH2_OUT, force: bool = False) -> Path:
    """v2 真實絨毛熊（條紋 T 恤）設定表：每個照片姿勢 × 有無眼鏡 × 亮／暗背景。"""
    from . import plush2 as P2
    rig = P2.Plush2Rig(P2.build(force=force))
    poses = [("rest", "正面 rest／explain／think"), ("wave", "揮手 wave（合成手掌）"),
             ("point", "轉向黑板 point"), ("look", "側身看黑板 look")]
    tw, th = 520, 600
    rows = [("亮背景・無眼鏡", (240, 234, 222), False), ("亮背景・戴眼鏡", (240, 234, 222), True),
            ("暗背景・無眼鏡", (28, 32, 44), False), ("暗背景・戴眼鏡", (28, 32, 44), True)]
    W, H = 60 + len(poses) * (tw + 14), 190 + len(rows) * (th + 60)
    img = vgradient((W, H), (250, 244, 232), (236, 226, 208)).convert("RGBA")
    paste(img, text_sprite("熊博士 v2｜真實絨毛熊（條紋 T 恤）設定表", 60, (60, 40, 24)), 40, 30)
    paste(img, text_sprite("6 張實拍照片去背；人手已移除；頭可點頭歪頭；姿勢之間交叉溶接；眼鏡可開關（桌面線以下由書桌擋住）",
                           26, (110, 84, 60), bold=False), 44, 112)
    perf = P2.Plush2Performance({}, 10, None, 30)
    y = 180
    for label, bg, gl in rows:
        paste(img, text_sprite(label, 30, (80, 52, 30)), 44, y)
        y += 46
        for i, (pose, name) in enumerate(poses):
            perf.cues = [{"t": 0, "pose": pose}]
            st = perf.state(3.0)
            st.update({"tilt": 0, "sway": 0, "head_dy": 0, "body_dy": 0, "paw": 0})
            bear, ax, ay = rig.compose(480, st, gl)
            bear = bear.crop(bear.getbbox())
            s = min((tw - 30) / bear.width, (th - 70) / bear.height)
            bear = bear.resize((int(bear.width * s), int(bear.height * s)), Image.LANCZOS)
            tile = rounded_rect((tw, th), 24, bg + (255,))
            paste(tile, bear, (tw - bear.width) / 2, th - 58 - bear.height)
            t = text_sprite(name, 26, (230, 230, 230) if sum(bg) < 300 else (80, 52, 30))
            paste(tile, t, (tw - t.width) / 2, th - 46)
            paste(img, tile, 40 + i * (tw + 14), y)
        y += th + 14
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)
    return out
