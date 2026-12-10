"""Build rb04 c4_rb04.mp4 with 2.2s wide panorama -> smooth >=2.1x zoom tracking Oner holding vlog camera + red circle.
No mirroring, no speed change (strict 1.0x, 30fps, original audio preserved).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, "tools")
from common import FFMPEG

SRC = Path("data/cache/redbull_1206/Kqh_jk9lK4U.mp4")
WORK = Path("data/work/2026-12-06_rb04")
WORK.mkdir(parents=True, exist_ok=True)
OUT = WORK / "c4_rb04.mp4"

W, H = 1080, 1920
TOP_W, TOP_H = 1080, 778
TOP_Y = 215
CAM_W, CAM_H = 450, 424
CAM_X, CAM_Y = (W - CAM_W) // 2, 1010
FPS = 30
DUR = 13.8
N_FRAMES = int(round(DUR * FPS))  # 414 frames

# Keyframes: (t, crop_cx, crop_cy, crop_w, oner_x, oner_y, rx_src, ry_src, show_circle)
# Source is 1920x1080. Old wide crop was cw=1250 (x=350..1600, y=80..980).
# cw=560 gives 1250/560 = 2.23x zoom (>=1.8x required).
KEYFRAMES = [
    (0.0,  975.0, 530.0, 1250.0, 1780.0, 585.0, 82.0, 112.0, 0.0),
    (2.1,  975.0, 530.0, 1250.0, 1780.0, 585.0, 82.0, 112.0, 0.0),
    (3.3, 1640.0, 585.0,  560.0, 1795.0, 585.0, 82.0, 112.0, 0.0),
    (3.5, 1640.0, 585.0,  560.0, 1795.0, 585.0, 82.0, 112.0, 1.0),
    (4.5, 1640.0, 585.0,  560.0, 1715.0, 585.0, 82.0, 112.0, 1.0),
    (5.5, 1380.0, 545.0,  560.0, 1390.0, 550.0, 82.0, 112.0, 1.0),
    (6.5, 1265.0, 530.0,  560.0, 1265.0, 535.0, 82.0, 112.0, 1.0),
    (7.5, 1320.0, 550.0,  560.0, 1320.0, 555.0, 82.0, 112.0, 1.0),
    (8.5, 1365.0, 565.0,  560.0, 1335.0, 565.0, 85.0, 115.0, 1.0),
    (9.5, 1520.0, 600.0,  560.0, 1510.0, 605.0, 90.0, 120.0, 1.0),
    (10.5, 1640.0, 625.0, 560.0, 1735.0, 635.0, 92.0, 125.0, 1.0),
    (11.5, 1595.0, 625.0, 560.0, 1595.0, 650.0, 95.0, 128.0, 1.0),
    (12.5, 1590.0, 635.0, 560.0, 1545.0, 660.0, 98.0, 132.0, 1.0),
    (13.5, 1595.0, 645.0, 580.0, 1620.0, 690.0, 98.0, 132.0, 1.0),
    (13.8, 1595.0, 645.0, 580.0, 1620.0, 690.0, 98.0, 132.0, 1.0),
]


def interp_kf(t: float):
    if t <= KEYFRAMES[0][0]:
        return KEYFRAMES[0][1:]
    if t >= KEYFRAMES[-1][0]:
        return KEYFRAMES[-1][1:]
    for i in range(len(KEYFRAMES) - 1):
        t0, *v0 = KEYFRAMES[i]
        t1, *v1 = KEYFRAMES[i + 1]
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            # Smoothstep ease during the initial push-in (2.1 -> 3.3s)
            if abs(t0 - 2.1) < 0.05:
                u = u * u * (3.0 - 2.0 * u)
            return tuple(a + (b - a) * u for a, b in zip(v0, v1))
    return KEYFRAMES[-1][1:]


def main():
    # Decode source frames at exact 30fps (158.0s .. 171.8s)
    dec_cmd = [
        str(FFMPEG), "-ss", "158.0", "-t", f"{DUR:.3f}", "-i", str(SRC),
        "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-v", "error", "pipe:1",
    ]
    dec = subprocess.Popen(dec_cmd, stdout=subprocess.PIPE)

    # Encode output with audio muxed directly from source
    enc_cmd = [
        str(FFMPEG), "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-ss", "158.0", "-t", f"{DUR:.3f}", "-i", str(SRC),
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-v", "error", str(OUT),
    ]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)

    frame_bytes = 1920 * 1080 * 3
    bg_cached = None

    for idx in range(N_FRAMES):
        raw = dec.stdout.read(frame_bytes)
        if len(raw) < frame_bytes:
            break
        t = idx / FPS
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((1080, 1920, 3))
        img = Image.fromarray(arr)

        # Refresh blurred background every 6 frames (smooth & fast)
        if idx % 6 == 0 or bg_cached is None:
            # Crop 1250x900 center and scale-fill to 1080x1920 with dark blur
            bg = img.crop((350, 80, 1600, 980)).resize((W, H), Image.Resampling.BILINEAR)
            bg = bg.filter(ImageFilter.GaussianBlur(radius=22))
            bg_arr = (np.asarray(bg, dtype=np.float32) * 0.58).astype(np.uint8)
            bg_cached = Image.fromarray(bg_arr)

        canvas = bg_cached.copy()

        # Interpolate Oner crop window
        cx, cy, cw, ox, oy, rx_s, ry_s, show_c = interp_kf(t)
        ch = cw * (TOP_H / TOP_W)
        x0 = max(0.0, min(1920.0 - cw, cx - cw / 2.0))
        y0 = max(0.0, min(1080.0 - ch, cy - ch / 2.0))
        x1 = x0 + cw
        y1 = y0 + ch

        top = img.crop((int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)))).resize(
            (TOP_W, TOP_H), Image.Resampling.BICUBIC
        )

        # Draw vivid anti-aliased red circle around Oner & handheld camera
        if show_c >= 0.5:
            scale_x = TOP_W / (x1 - x0)
            scale_y = TOP_H / (y1 - y0)
            px = (ox - x0) * scale_x
            py = (oy - y0) * scale_y
            rx = rx_s * scale_x
            ry = ry_s * scale_y
            # Supersampled 2x draw for crisp circle
            ov = Image.new("RGBA", (TOP_W, TOP_H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            # Outer black halo
            d.ellipse([px - rx - 3, py - ry - 3, px + rx + 3, py + ry + 3], outline=(0, 0, 0, 210), width=15)
            # Bright vivid red ring
            d.ellipse([px - rx, py - ry, px + rx, py + ry], outline=(255, 32, 32, 245), width=10)
            top = Image.alpha_composite(top.convert("RGBA"), ov).convert("RGB")

        canvas.paste(top, (0, TOP_Y))

        # Paste bottom Caedrel webcam
        cam = img.crop((0, 760, 340, 1080)).resize((CAM_W, CAM_H), Image.Resampling.BICUBIC)
        canvas.paste(cam, (CAM_X, CAM_Y))

        enc.stdin.write(canvas.tobytes())

    dec.stdout.close()
    enc.stdin.close()
    dec.wait()
    ret = enc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg encode failed: {ret}")
    print(f"BUILT zoomed Oner c4: {OUT} ({N_FRAMES} frames)")


if __name__ == "__main__":
    main()
