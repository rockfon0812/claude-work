"""W49 紅牛盃笑點長片三版縮圖 V1 / V2 / V3（1280x720，大字嚴格 ≤4 中文字、不壓臉）。
用法：.venv\\Scripts\\python.exe data\\work\\redbull_funny_long\\make_thumbs.py <輸出資料夾>
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
VER = ROOT / "data" / "work" / "redbull_funny_long" / "verify"
W, H = 1280, 720

# 優先用 NotoSansTC-VF (Black)，若無則用專案內 GenSenRounded2TW-H
FONT_CANDS = [
    Path("C:/Windows/Fonts/NotoSansTC-VF.ttf"),
    ROOT / "assets" / "fonts" / "GenSenRounded2TW-H.otf",
]


def get_font(size: int) -> ImageFont.FreeTypeFont:
    for p in FONT_CANDS:
        if p.exists():
            f = ImageFont.truetype(str(p), size)
            try:
                f.set_variation_by_name("Black")
            except Exception:
                pass
            return f
    raise RuntimeError("找不到中文字體")


def prep(img: Image.Image, contrast: float = 1.14, color: float = 1.18) -> Image.Image:
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=85, threshold=2))


def cover_crop(im: Image.Image, box: tuple[int, int, int, int], tw: int, th: int) -> Image.Image:
    """裁切指定框後等比填滿 tw x th（不變形）。"""
    sub = im.crop(box)
    sw, sh = sub.size
    scale = max(tw / sw, th / sh)
    nw, nh = int(round(sw * scale)), int(round(sh * scale))
    sub = sub.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - tw) // 2
    y0 = (nh - th) // 2
    return sub.crop((x0, y0, x0 + tw, y0 + th))


def shade_bottom(img: Image.Image, start_ratio: float = 0.56, max_alpha: int = 235) -> Image.Image:
    ov = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ov)
    for y in range(H):
        if y >= H * start_ratio:
            a = int(max_alpha * (y - H * start_ratio) / (H * (1.0 - start_ratio)))
            d.line([(0, y), (W, y)], fill=min(max(a, 0), max_alpha))
    black = Image.new("RGB", (W, H), (8, 8, 12))
    return Image.composite(black, img, ov)


def draw_big_text(img: Image.Image, text: str, xy: tuple[int, int], size: int,
                  fill: tuple[int, int, int], stroke_fill: tuple[int, int, int],
                  stroke: int = 16, anchor: str = "ms") -> None:
    d = ImageDraw.Draw(img)
    f = get_font(size)
    x, y = xy
    # 外陰影
    d.text((x + 8, y + 10), text, font=f, fill=(0, 0, 0), anchor=anchor,
           stroke_width=stroke + 4, stroke_fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=fill, anchor=anchor,
           stroke_width=stroke, stroke_fill=stroke_fill)


def draw_tag(img: Image.Image, text: str, xy: tuple[int, int], bg: tuple[int, int, int],
             fg: tuple[int, int, int] = (255, 255, 255), size: int = 42) -> None:
    d = ImageDraw.Draw(img)
    f = get_font(size)
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f)
    d.rounded_rectangle((l - 18, t - 10, r + 18, b + 12), radius=12, fill=bg)
    d.text((x, y), text, font=f, fill=fg)


def build_v1(out: Path) -> None:
    """V1 備選：借將贏球（Caps 穿紅 G2 衣特寫 vs Rekkles 穿黑 T1 衣微笑特寫；文字移至下方暗帶不壓 Caps 下巴）。"""
    im_caps = Image.open(VER / "mxt_191s.jpg").convert("RGB")
    im_rek = Image.open(VER / "mxt_166s.jpg").convert("RGB")
    band = 182
    canvas = Image.new("RGB", (W, H), (12, 12, 18))
    # 左半：穿紅 G2 隊服坐 T1 席的 Caps 清晰近景（置於上方 0..H-band，下巴完全留白在暗帶上方）
    left = prep(cover_crop(im_caps, (560, 155, 1340, 775), W // 2, H - band), 1.14, 1.20)
    # 右半：穿黑 T1 隊服坐 G2 席的 Rekkles 睜眼微笑近景（置於上方 0..H-band）
    right = prep(cover_crop(im_rek, (620, 148, 1340, 760), W // 2, H - band), 1.14, 1.18)
    canvas.paste(left, (0, 0))
    canvas.paste(right, (W // 2, 0))
    d = ImageDraw.Draw(canvas)
    # 中間亮白分界線
    d.rectangle((W // 2 - 4, 0, W // 2 + 4, H - band), fill=(255, 255, 255))
    # 下方純暗帶＋亮黃頂線，大字完全不壓 Caps 與 Rekkles 下巴
    d.rectangle((0, H - band, W, H), fill=(12, 14, 20))
    d.rectangle((0, H - band, W, H - band + 6), fill=(255, 224, 0))
    draw_tag(canvas, "T1 席：Caps", (36, 28), (225, 29, 72), size=42)
    draw_tag(canvas, "G2 席：Rekkles", (W // 2 + 36, 28), (24, 28, 38), fg=(255, 224, 0), size=42)
    draw_big_text(canvas, "借將贏球", (W // 2, H - 18), 168, (255, 226, 20), (0, 0, 0), stroke=14)
    canvas.save(out / "thumbnail_V1.png")


def build_v2(out: Path) -> None:
    """V2 主推：場中自拍（左 Faker+Jojopyun 比讚自拍，右 Caedrel 張嘴震驚）。"""
    im_selfie = Image.open(VER / "cpy_45.5s.jpg").convert("RGB")
    im_shock = Image.open(VER / "cpy_58.0s.jpg").convert("RGB")
    band = 188
    canvas = Image.new("RGB", (W, H), (165, 18, 36))
    # 左半：完整 Faker + Jojopyun 自拍頭臉與比讚（放上方 0..H-band）
    left = prep(cover_crop(im_selfie, (1010, 210, 1790, 1020), W // 2, H - band), 1.12, 1.15)
    # 右半：Caedrel 張大嘴目瞪口呆特寫
    right = prep(cover_crop(im_shock, (110, 440, 680, 980), W // 2, H - band), 1.16, 1.15)
    canvas.paste(left, (0, 0))
    canvas.paste(right, (W // 2, 0))
    d = ImageDraw.Draw(canvas)
    d.rectangle((W // 2 - 4, 0, W // 2 + 4, H - band), fill=(255, 255, 255))
    # 下方警戒暗紅漸層條
    d.rectangle((0, H - band, W, H), fill=(18, 12, 16))
    d.rectangle((0, H - band, W, H - band + 6), fill=(255, 48, 72))
    draw_tag(canvas, "比賽中", (36, 28), (225, 29, 72), size=42)
    draw_tag(canvas, "Caedrel 嚇傻", (W // 2 + 36, 28), (20, 20, 26), fg=(255, 224, 0), size=40)
    draw_big_text(canvas, "場中自拍", (W // 2, H - 22), 174, (255, 255, 255), (215, 20, 48), stroke=14)
    canvas.save(out / "thumbnail_V2.png")
    shutil.copyfile(out / "thumbnail_V2.png", out / "thumbnail.png")


def build_v3(out: Path) -> None:
    """V3 壓軸整活：全場整活（左 Untara 超大提摩帽，右 Faker 偷笑＋翻譯笑開花）。"""
    im_teemo = Image.open(VER / "glj_5s.jpg").convert("RGB")
    im_faker = Image.open(VER / "glj_306s.jpg").convert("RGB")
    canvas = Image.new("RGB", (W, H), (12, 14, 18))
    left = prep(cover_crop(im_teemo, (470, 140, 1200, 740), W // 2, H), 1.15, 1.22)
    right = prep(cover_crop(im_faker, (560, 80, 1260, 720), W // 2, H), 1.15, 1.18)
    canvas.paste(left, (0, 0))
    canvas.paste(right, (W // 2, 0))
    ImageDraw.Draw(canvas).rectangle((W // 2 - 4, 0, W // 2 + 4, H), fill=(255, 255, 255))
    canvas = shade_bottom(canvas, start_ratio=0.58, max_alpha=240)
    draw_tag(canvas, "提摩帽", (36, 32), (34, 197, 94), fg=(0, 0, 0), size=42)
    draw_tag(canvas, "雷葛爾 12 殺", (W // 2 + 36, 32), (225, 29, 72), size=42)
    draw_big_text(canvas, "全場整活", (W // 2, H - 30), 192, (190, 255, 55), (0, 0, 0), stroke=16)
    canvas.save(out / "thumbnail_V3.png")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    build_v1(out)
    build_v2(out)
    build_v3(out)
    print("THUMBS OK:", out)
