"""建立 W49 紅牛盃笑點長片 4 段視覺加工素材（1920x1080 原音無損保留，不遮浮水印、不規避 Content ID）。
1. c1_5_oner_zoom.mp4：右後方 Oner 畫亮黃框＋右上角 2.4x 放大特寫子畫面（3.8–12.0s，避開右上出處條）
2. c3_3b_bans_t1w.mp4：左下 G2 5 個 Ban 位畫紅框＋上方標出亮黃字母 T O N E W（0.4–7.6s）
3. c3_4_kill_banner.mp4：擊殺橫幅 G2 Caps has slain G2 Hans Sama 畫紅框強調（5.0–9.2s）
4. c5_3_selfie_box.mp4：Jojopyun×Faker 比讚自拍貼文畫紅框強調（8.4–11.2s）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG, ffmpeg  # noqa: E402

CACHE = ROOT / "data" / "cache" / "redbull_1206"
OUT = ROOT / "data" / "work" / "redbull_funny_long"
VER = OUT / "verify"
FONT = (ROOT / "assets" / "fonts" / "GenSenRounded2TW-H.otf").as_posix().replace(":", "\\:")


def run(args: list[str], label: str) -> None:
    r = ffmpeg(args)
    if r.returncode != 0:
        raise RuntimeError(f"{label} 失敗:\n{r.stderr.decode('utf-8', 'replace')[-1000:]}")
    print(f"[OK] {label}")


def build_c1_5() -> None:
    """Kqh_jk9lK4U 158.0–171.5s：3.8–12.0s 標出角落 Oner＋右上 2.4x 放大框。"""
    src = str(CACHE / "Kqh_jk9lK4U.mp4")
    dst = str(OUT / "c1_5_oner_zoom.mp4")
    en = "between(t,3.8,12.2)"
    # Oner 在背景約 x=1225..1385, y=410..605（160x195）；放大到 360x438 貼右上 (1490, 96)
    fc = (
        f"[0:v]split=2[base][zsrc];"
        f"[zsrc]crop=170:205:1220:405,scale=360:434:flags=lanczos,"
        f"pad=374:448:7:7:color=0xFF2E4D,"
        f"drawbox=x=0:y=0:w=374:h=46:color=0xE11D48@0.92:t=fill,"
        f"drawtext=fontfile='{FONT}':text='放大看：角落的 Oner':fontsize=26:fontcolor=white:x=(w-text_w)/2:y=10[inset];"
        f"[base]drawbox=x=1220:y=405:w=170:h=205:color=0xFFE033@0.95:t=5:enable='{en}'[b1];"
        f"[b1][inset]overlay=1500:92:enable='{en}'[v]"
    )
    run([
        "-ss", "158.0", "-t", "13.5", "-i", src,
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "c1_5_oner_zoom")
    run(["-ss", "6.5", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_c1_5.jpg")], "verify c1_5")


def build_c3_3b() -> None:
    """MxtI-0Q18zw 189.5–197.5s：左下 G2 Ban 欄紅框＋T O N E W 黃字標示。"""
    src = str(CACHE / "MxtI-0Q18zw.mp4")
    dst = str(OUT / "c3_3b_bans_t1w.mp4")
    en = "between(t,0.3,7.6)"
    # G2 5 個 Ban 圖示在 x=0..362, y=700..780（每格寬約 72px，中心約 36, 108, 180, 252, 324）
    letters = [("T", 22), ("O", 92), ("N", 164), ("E", 238), ("W", 304)]
    dt = ",".join(
        f"drawtext=fontfile='{FONT}':text='{ch}':fontsize=44:fontcolor=0xFFE033:"
        f"borderw=5:bordercolor=black:box=1:boxcolor=0xE11D48@0.92:boxborderw=8:x={x}:y=646:enable='{en}'"
        for ch, x in letters
    )
    vf = f"drawbox=x=2:y=702:w=362:h=82:color=0xFF2E4D@0.95:t=6:enable='{en}',{dt}"
    run([
        "-ss", "189.5", "-t", "8.0", "-i", src,
        "-vf", vf, "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "c3_3b_bans_t1w")
    run(["-ss", "2.0", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_c3_3b.jpg")], "verify c3_3b")


def build_c3_4() -> None:
    """MxtI-0Q18zw 544.5–564.0s：5.0–9.2s 紅框圈選擊殺橫幅（G2 Caps has slain G2 Hans Sama）。"""
    src = str(CACHE / "MxtI-0Q18zw.mp4")
    dst = str(OUT / "c3_4_kill_banner.mp4")
    en = "between(t,5.0,9.5)"
    vf = f"drawbox=x=660:y=176:w=600:h=82:color=0xFF2E4D@0.95:t=7:enable='{en}'"
    run([
        "-ss", "544.5", "-t", "19.5", "-i", src,
        "-vf", vf, "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "c3_4_kill_banner")
    run(["-ss", "6.0", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_c3_4.jpg")], "verify c3_4")


def build_c5_3() -> None:
    """cPy4Am-I8Zg 36.5–60.6s：8.4–11.2s 紅框圈選 Jojopyun×Faker 自拍貼文。"""
    src = str(CACHE / "cPy4Am-I8Zg.mp4")
    dst = str(OUT / "c5_3_selfie_box.mp4")
    en = "between(t,8.4,11.2)"
    vf = f"drawbox=x=926:y=8:w=882:h=1064:color=0xFF2E4D@0.95:t=9:enable='{en}'"
    run([
        "-ss", "36.5", "-t", "24.1", "-i", src,
        "-vf", vf, "-map", "0:v:0", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "c5_3_selfie_box")
    run(["-ss", "9.0", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_c5_3.jpg")], "verify c5_3")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    VER.mkdir(parents=True, exist_ok=True)
    build_c1_5()
    build_c3_3b()
    build_c3_4()
    build_c5_3()
    print("ALL 4 FX CLIPS READY")
