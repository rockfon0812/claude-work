"""Muse Shorts（2026-12-10）自製卡片：AI 氛圍圖當底（模糊壓暗）＋大字。
安全區：y 0.15–0.70H（下方留給逐詞字幕 0.75H 與 Shorts 介面），x 0.06–0.85W（右側 15% 是按鈕）。
用法： .venv\\Scripts\\python.exe data\\work\\2026-12-10_muse\\build.py
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "data" / "cards" / "2026-12-10_muse"
IMG = HERE / "img"
FONT = Path("C:/Windows/Fonts/NotoSansTC-VF.ttf")
W, H = 1080, 1920
# 卡片會推近 1.10 倍：內容框 0.08–0.80W，推到最大仍在 0.83W 內（右側 15% 是按鈕）
X0, X1 = int(W * 0.08), int(W * 0.80)
CX = (X0 + X1) // 2
WHITE, YEL, CYAN, PINK, RED = (255, 255, 255), (255, 214, 0), (64, 200, 255), (255, 45, 117), (255, 77, 77)


def font(size: int, weight: str = "Black") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def base(bg: str | None, dim: float = 0.45, blur: float = 6) -> Image.Image:
    if bg:
        im = Image.open(IMG / bg).convert("RGB").resize((W, H), Image.LANCZOS)
        im = im.filter(ImageFilter.GaussianBlur(blur))
        im = ImageEnhance.Brightness(im).enhance(1 - dim)
    else:
        im = Image.new("RGB", (W, H), (11, 16, 32))
    return im


def text(d: ImageDraw.ImageDraw, s: str, y: int, size: int, color=WHITE, weight="Black", stroke=8, cx=CX, maxw=None):
    f = font(size, weight)
    maxw = maxw or (X1 - X0)
    while d.textlength(s, font=f) > maxw and size > 30:
        size -= 4
        f = font(size, weight)
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return y + int(size * 1.25)


def panel(im: Image.Image, y0: int, y1: int, alpha: int = 150, x0=X0 - 20, x1=X1 + 20):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((x0, y0, x1, y1), 36, fill=(8, 12, 28, alpha))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")


def badge(d, s: str, y: int, color=PINK, size=58):
    f = font(size)
    w = d.textlength(s, font=f)
    pad = 26
    d.rounded_rectangle((CX - w / 2 - pad, y, CX + w / 2 + pad, y + size * 1.45), 22, fill=color)
    d.text((CX - w / 2, y + size * 0.12), s, font=f, fill=WHITE)
    return y + int(size * 1.45) + 30


def save(im: Image.Image, name: str):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    im.save(p)
    print("[完成]", p)


def action(name: str, bg: str, num: str, word: str, color):
    im = panel(base(bg, 0.35, 4), int(H * 0.36), int(H * 0.60), 165)
    d = ImageDraw.Draw(im)
    y = badge(d, num, int(H * 0.38), color, 60)
    text(d, word, y + 10, 190, WHITE, stroke=10)
    save(im, name)


def main():
    global X0, X1, CX
    # 鉤子第一格：發光手機（不模糊）＋大字
    im = base("phone.png", 0.15, 0)
    im = panel(im, int(H * 0.25), int(H * 0.575), 120)
    d = ImageDraw.Draw(im)
    y = badge(d, "會幫你做事的 AI", int(H * 0.27), CYAN, 56)
    y = text(d, "Muse", y, 230, WHITE, stroke=12)
    text(d, "台灣能用了！", y, 150, YEL, stroke=11)
    save(im, "c00_hook.png")
    # 鉤子第二格：不用 VPN
    im = panel(base("phone.png", 0.5, 8), int(H * 0.30), int(H * 0.66), 150)
    d = ImageDraw.Draw(im)
    y = badge(d, "台灣 12 月起", int(H * 0.32), CYAN, 54)
    y = text(d, "不用 VPN", y + 10, 200, YEL, stroke=10)
    y = text(d, "直接下載", y, 170, WHITE, stroke=10)
    text(d, "App Store 台灣區已上架", y + 20, 64, WHITE, weight="Bold", stroke=6)
    save(im, "c01_novpn.png")
    # 三個例子＋訂機票（快切）
    action("c02_browser.png", "laptop.png", "例 1", "開瀏覽器", CYAN)
    action("c03_form.png", "mail.png", "例 2", "填表單", CYAN)
    action("c04_mail.png", "mail.png", "例 3", "寄信", CYAN)
    action("c05_plane.png", "plane.png", "例 4", "訂機票", PINK)
    # 轉折：會不會亂刷卡
    im = base(None)
    d = ImageDraw.Draw(im)
    d.rectangle((0, int(H * 0.30), W, int(H * 0.62)), fill=(40, 8, 20))
    y = text(d, "等等！", int(H * 0.33), 110, RED, stroke=8)
    y = text(d, "它會不會", y + 10, 180, WHITE, stroke=10)
    text(d, "亂刷卡？", y, 180, YEL, stroke=10)
    save(im, "c06_question.png")
    # 安心點 1：先問你
    im = panel(base("mail.png", 0.55, 10), int(H * 0.30), int(H * 0.64), 170)
    d = ImageDraw.Draw(im)
    y = badge(d, "安心點 1", int(H * 0.32), (0, 170, 90), 56)
    y = text(d, "寄信、購買前", y + 10, 130, WHITE, stroke=9)
    text(d, "先問你", y + 10, 210, YEL, stroke=11)
    save(im, "c07_ask.png")
    # 免費
    im = panel(base("laptop.png", 0.5, 10), int(H * 0.32), int(H * 0.68), 165)
    d = ImageDraw.Draw(im)
    y = text(d, "大部分功能", int(H * 0.35), 120, WHITE, stroke=9)
    y = text(d, "免費", y, 260, YEL, stroke=12)
    text(d, "另有付費訂閱", y + 10, 90, WHITE, weight="Bold", stroke=7)
    save(im, "c08_free.png")
    # 三步驟
    im = panel(base("phone.png", 0.55, 12), int(H * 0.22), int(H * 0.68), 175)
    d = ImageDraw.Draw(im)
    y = badge(d, "STEP 1", int(H * 0.24), PINK, 60)
    y = text(d, "下載 App", y + 5, 170, WHITE, stroke=10)
    y = text(d, "iOS 搜「Muse from Meta」", y + 25, 64, YEL, weight="Bold", stroke=6)
    y = text(d, "Android：Google Play", y + 10, 64, WHITE, weight="Bold", stroke=6)
    text(d, "網頁：muse.ai/join", y + 10, 64, CYAN, weight="Bold", stroke=6)
    save(im, "c09_step1.png")
    im = panel(base("laptop.png", 0.55, 12), int(H * 0.28), int(H * 0.62), 175)
    d = ImageDraw.Draw(im)
    y = badge(d, "STEP 2", int(H * 0.30), PINK, 60)
    y = text(d, "註冊帳號", y + 5, 180, WHITE, stroke=10)
    text(d, "限 18 歲以上", y + 25, 96, YEL, stroke=8)
    save(im, "c10_step2.png")
    im = panel(base("server.png", 0.55, 12), int(H * 0.25), int(H * 0.66), 175)
    d = ImageDraw.Draw(im)
    y = badge(d, "STEP 3", int(H * 0.27), PINK, 60)
    y = text(d, "48 小時內", y + 5, 150, YEL, stroke=10)
    y = text(d, "兌換邀請碼", y, 150, WHITE, stroke=10)
    text(d, "設定 → 一般 → 兌換邀請代碼", y + 25, 60, WHITE, weight="Bold", stroke=6)
    save(im, "c11_step3.png")
    # 獎勵
    im = panel(base("server.png", 0.5, 10), int(H * 0.30), int(H * 0.64), 165)
    d = ImageDraw.Draw(im)
    y = text(d, "雙方各得", int(H * 0.32), 110, WHITE, stroke=8)
    y = text(d, "10 億 Token", y, 170, YEL, stroke=11)
    text(d, "≈ Power 方案兩週用量", y + 20, 72, CYAN, weight="Bold", stroke=7)
    save(im, "c12_token.png")
    # 邀請碼大字卡（不推近；字母一格一格，避開底部 20%、右側 15%）
    X0, X1 = int(W * 0.06), int(W * 0.84)
    CX = (X0 + X1) // 2
    im = panel(base("phone.png", 0.6, 14), int(H * 0.17), int(H * 0.70), 190)
    d = ImageDraw.Draw(im)
    y = badge(d, "我的邀請碼", int(H * 0.19), PINK, 64)
    code = "XDXGCE"
    gap, bw = 14, (X1 - X0 - 5 * 14) // 6
    bh = int(bw * 1.35)
    fcode = font(int(bw * 0.95))
    for k, ch in enumerate(code):
        x = X0 + k * (bw + gap)
        d.rounded_rectangle((x, y + 10, x + bw, y + 10 + bh), 18, fill=(255, 255, 255), outline=YEL, width=6)
        cw = d.textlength(ch, font=fcode)
        bb = d.textbbox((0, 0), ch, font=fcode)
        d.text((x + (bw - cw) / 2, y + 10 + (bh - (bb[3] - bb[1])) / 2 - bb[1]), ch, font=fcode, fill=(10, 10, 20))
    y = y + 10 + bh + 50
    y = text(d, "設定 → 一般 → 兌換邀請代碼", y, 62, WHITE, weight="Bold", stroke=6)
    y = text(d, "雙方各拿 10 億 Token", y + 15, 92, YEL, stroke=8)
    y = text(d, "新帳號 48 小時內・每帳號限兌一次", y + 15, 46, WHITE, weight="Bold", stroke=5)
    text(d, "活動規則以 App 內顯示為準", y + 5, 40, (190, 196, 210), weight="Bold", stroke=4)
    save(im, "c13_code.png")


if __name__ == "__main__":
    sys.exit(main())
