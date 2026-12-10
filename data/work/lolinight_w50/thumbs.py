"""W50 長片縮圖 V1／V2／V3（1280x720）。用法：python thumbs.py <輸出資料夾>
每張：原片格（親眼挑過、不閉眼）→ 裁切 → 銳化／對比 → 暗角＋文字區漸層 → 大字（≤4 字）＋小標。大字一律放在沒有臉的區域。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FR = HERE / "frames"
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
W, H = 1280, 720


def font(size):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name("Black")
    except Exception:
        pass
    return f


def prep(img):
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(1.15)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))


def crop(name, box):
    """box＝(x0, y0, x1) 以原圖像素；高度依 16:9 自動算。"""
    im = Image.open(FR / name).convert("RGB")
    x0, y0, x1 = box
    h = int((x1 - x0) * 9 / 16)
    return prep(im.crop((x0, y0, x1, y0 + h)).resize((W, H), Image.LANCZOS))


def shade(img, region):
    """在文字區（bottom／top／left）加漸層暗底，讓大字壓得住。"""
    ov = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ov)
    for i in range(H):
        if region == "bottom":
            a = max(0, int(230 * (i - H * 0.52) / (H * 0.48)))
        elif region == "top":
            a = max(0, int(230 * (H * 0.42 - i) / (H * 0.42)))
        else:
            a = 0
        d.line([(0, i), (W, i)], fill=min(a, 230))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(black, img, ov)


def big(img, text, xy, size, fill, stroke_fill, stroke=14, anchor="la"):
    d = ImageDraw.Draw(img)
    f = font(size)
    x, y = xy
    d.text((x + 8, y + 10), text, font=f, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x, y), text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)


def tag(img, text, xy, bg, fg=(255, 255, 255), size=44):
    d = ImageDraw.Draw(img)
    f = font(size)
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f)
    d.rounded_rectangle((l - 18, t - 12, r + 18, b + 12), radius=12, fill=bg)
    d.text((x, y), text, font=f, fill=fg)


def v1(out):   # 像聽證會：Ep.59 Oner 大笑＋Faker 轉頭看他
    img = crop(V1_FRAME, V1_BOX)
    img = shade(img, "bottom")
    big(img, "像聽證會", (60, H - 60), 190, (255, 224, 0), (0, 0, 0), anchor="ls")
    tag(img, "T1 爆笑", (44, 36), (214, 31, 105))
    img.save(out / "thumbnail_V1.png")


def v2(out):   # 只愛漢江：左 Oner、右 Peyz（兩人都選漢江）；臉放上方 3/4，大字放下方色帶（保證不壓臉）
    img = Image.new("RGB", (W, H), (150, 20, 30))
    band = 190
    for name, box, x in ((V2_LEFT, V2_LBOX, 0), (V2_RIGHT, V2_RBOX, W // 2)):
        im = Image.open(FR / name).convert("RGB").crop(box).resize((W // 2, H - band), Image.LANCZOS)
        img.paste(prep(im), (x, 0))
    ImageDraw.Draw(img).rectangle((W // 2 - 4, 0, W // 2 + 4, H - band), fill=(255, 255, 255))
    big(img, "只愛漢江", (W // 2, H - 28), 165, (255, 255, 255), (0, 0, 0), stroke=12, anchor="ms")
    tag(img, "Oner", (40, 36), (20, 20, 20))
    tag(img, "Peyz", (W // 2 + 40, 36), (20, 20, 20))
    img.save(out / "thumbnail_V2.png")


def v3(out):   # 當場叛變：Ep.71 Doran 舉麥、女主持笑趴
    img = crop(V3_FRAME, V3_BOX)
    img = shade(img, "bottom")
    big(img, "當場叛變", (W // 2, H - 40), 170, (190, 255, 60), (0, 0, 0), anchor="ms")
    tag(img, "Doran", (60, 36), (20, 20, 20))
    img.save(out / "thumbnail_V3.png")


# 挑格與裁切（看過 frames/ 後填）
V1_FRAME, V1_BOX = "59_3067.0.png", (420, 60, 1780)
V2_LEFT, V2_LBOX = "71_2930.0.png", (705, 0, 1416, 600)
V2_RIGHT, V2_RBOX = "71_3005.0.png", (432, 0, 1392, 795)
V3_FRAME, V3_BOX = "71_3028.5.png", (100, 120, 1860)

if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    v1(out)
    v2(out)
    v3(out)
    print("ok", out)
