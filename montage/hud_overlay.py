"""Minimalist, high-impact Esports HUD overlay generator (9:16 transparent PNGs, zero emoji boxes, zero glow_pop/rgb_split)."""
from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        [r"C:\Windows\Fonts\msjhbd.ttc", r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\msyhbd.ttc"]
        if bold
        else [r"C:\Windows\Fonts\msjh.ttc", r"C:\Windows\Fonts\arial.ttf"]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _centered(draw: ImageDraw.ImageDraw, y: int, text: str, fnt, fill, stroke_fill=(0, 0, 0, 235), stroke_w: int = 8):
    bbox = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, y), text, font=fnt, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def build_clip_hud_png(
    out_png: Path,
    *,
    top_tag: str = "",
    headline: str = "",
    subline: str = "",
    callout: str = "",
    series_badge: str = "",
    mid_sub_cta: str = "",
    accent_rgb: tuple[int, int, int] = (228, 30, 50),
) -> Path:
    """Render a crisp 1080x1920 transparent RGBA HUD overlay for a montage segment."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Subtle top & bottom cinema edge vignette bars for readability without hiding gameplay
    for y in range(0, 250):
        a = int(170 * (1.0 - y / 250.0))
        draw.line([(0, y), (W, y)], fill=(6, 8, 14, a))
    for y in range(H - 260, H):
        a = int(185 * ((y - (H - 260)) / 260.0))
        draw.line([(0, y), (W, y)], fill=(6, 8, 14, a))

    # Minimalist top esports pill (e.g. "T1 ZEUS  |  AATROX")
    if top_tag:
        f_tag = _font(40, bold=True)
        bbox = draw.textbbox((0, 0), top_tag, font=f_tag)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        px, py = 36, 16
        x0 = (W - (tw + px * 2)) // 2
        y0 = 115
        draw.rounded_rectangle(
            [x0, y0, x0 + tw + px * 2, y0 + th + py * 2 + 6],
            radius=28,
            fill=(12, 14, 22, 205),
            outline=(*accent_rgb, 245),
            width=4,
        )
        draw.text((x0 + px, y0 + py - 2), top_tag, font=f_tag, fill=(255, 255, 255, 255))

    # Episodic Series Badge (top-right, e.g. "EP01") to drive profile binge-watching & sub conversion
    if series_badge:
        f_ep = _font(32, bold=True)
        bb = draw.textbbox((0, 0), series_badge, font=f_ep)
        ew, eh = bb[2] - bb[0], bb[3] - bb[1]
        ex0 = W - ew - 84
        ey0 = 122
        draw.rounded_rectangle(
            [ex0, ey0, ex0 + ew + 40, ey0 + eh + 24],
            radius=18,
            fill=(*accent_rgb, 230),
        )
        draw.text((ex0 + 20, ey0 + 9), series_badge, font=f_ep, fill=(255, 255, 255, 255))

    # Big kinetic title (used on Hook / Outro)
    if headline:
        _centered(draw, 1320, headline, _font(90, bold=True), (255, 255, 255, 255), stroke_w=10)
    if subline:
        _centered(draw, 1445, subline, _font(54, bold=True), (*accent_rgb, 255), stroke_w=7)

    # Lower-third punchy callout during gameplay drop (e.g. "1V4 UNKILLABLE" / "WORLDS FMVP")
    if callout:
        _centered(draw, 1525, callout, _font(64, bold=True), (255, 225, 95, 255), stroke_w=8)

    # Non-intrusive Mid-Video Subscribe Micro-CTA pill (placed below callout at peak dopamine moment)
    if mid_sub_cta:
        f_cta = _font(34, bold=True)
        cb = draw.textbbox((0, 0), mid_sub_cta, font=f_cta)
        cw, ch = cb[2] - cb[0], cb[3] - cb[1]
        cx0 = (W - (cw + 56)) // 2
        cy0 = 1635
        draw.rounded_rectangle(
            [cx0, cy0, cx0 + cw + 56, cy0 + ch + 26],
            radius=22,
            fill=(16, 18, 28, 220),
            outline=(255, 215, 80, 235),
            width=3,
        )
        draw.text((cx0 + 28, cy0 + 10), mid_sub_cta, font=f_cta, fill=(255, 240, 175, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png
