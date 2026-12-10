"""W49 長片 v2 修改單用：建立 5 段預合成加工片段（1920x1080 原速無鏡像，保留原浮水印）。
1. h1_selfie_first.mp4：H1 (cPy4Am-I8Zg 42.5–47.5s) 開頭 0–2.1s 先疊上 45.5s 自拍貼文，讓第 0 格就入鏡。
2. c4_3_cam_pip.mp4：C4-3 (eBbgrrEPkzY 338.5–366.0s) 全段左下雙人視訊框 2.4x 放大置中子母畫面。
3. c4_4_cam_pip.mp4：C4-4 (eBbgrrEPkzY 372.5–396.0s) 全段左下雙人視訊框 2.4x 放大置中子母畫面。
4. c5_5_cam_pip.mp4：C5-5 (Glj5DQ5jNOY 222.5–261.0s) 前 0–22.5s（222.5–245.0s Caps 自嘲段）左下雙人視訊框 2.4x 放大置中，22.5s 後還原主堡全畫面。
5. c6_2b_caedrel_pip.mp4：C6-2b (Glj5DQ5jNOY 304.6–312.5s) 0.2–7.9s（304.8–312.5s）左上 Caedrel 嚇傻視訊框 2.4x 放大置中子母畫面。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from common import ffmpeg  # noqa: E402

CACHE = ROOT / "data" / "cache" / "redbull_1206"
OUT = ROOT / "data" / "work" / "redbull_funny_long"
VER = OUT / "verify_v2"
FONT = (ROOT / "assets" / "fonts" / "GenSenRounded2TW-H.otf").as_posix().replace(":", "\\:")


def run(args: list[str], label: str) -> None:
    r = ffmpeg(args)
    if r.returncode != 0:
        raise RuntimeError(f"{label} 失敗:\n{r.stderr.decode('utf-8', 'replace')[-1200:]}")
    print(f"[OK] {label}")


def build_h1_selfie_first() -> None:
    src = str(CACHE / "cPy4Am-I8Zg.mp4")
    selfie_img = str(VER / "h1_selfie_crop.png")
    dst = str(OUT / "h1_selfie_first.mp4")
    # 1. 從 45.5s 擷取清晰自拍貼文（x=930..1806, y=10..1070 -> 876x1060），等比縮至 510x618 加 6px 紅框 -> 522x630
    run([
        "-ss", "45.5", "-i", src, "-frames:v", "1",
        "-vf", "crop=876:1060:930:10,scale=510:618:flags=lanczos,pad=522:630:6:6:color=0xFF2E4D",
        selfie_img,
    ], "extract h1 selfie card")
    # 2. 0.0–2.1s 疊在右側 (1355, 295)，完全避開上方大標黑底與下方字幕，2.1s 接原片滑入自拍
    fc = "[0:v][1:v]overlay=1355:295:enable='between(t,0,2.1)'[v]"
    run([
        "-ss", "42.5", "-t", "5.0", "-i", src,
        "-i", selfie_img,
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "h1_selfie_first")
    run(["-ss", "0.1", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_h1_0s.jpg")], "verify h1 0s")
    run(["-ss", "2.8", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_h1_2.8s.jpg")], "verify h1 2.8s")


def build_duo_cam_pip(src_name: str, start: float, dur: float, dst_name: str,
                      header: str, enable_expr: str | None, verify_ts: list[float]) -> None:
    src = str(CACHE / src_name)
    dst = str(OUT / dst_name)
    # 視訊框嚴格落於 x=0..424, y=565..821 (424x256)，2.31x 放大 -> 980x592
    # 加 6px 邊框與 42px 標題條 -> 992x646，置中於 (464, 258)，與上方雙行跳字 (y=0.13) 及下方字幕皆留白無重疊
    ov_opts = f"464:258:enable='{enable_expr}'" if enable_expr else "464:258"
    fc = (
        f"[0:v]split=2[base][cam];"
        f"[cam]crop=424:256:0:565,scale=980:592:flags=lanczos,unsharp=3:3:0.35,"
        f"pad=992:646:6:48:color=0xFF2E4D,"
        f"drawbox=x=6:y=6:w=980:h=42:color=0x11141E@0.94:t=fill,"
        f"drawtext=fontfile='{FONT}':text='{header}':fontsize=26:fontcolor=white:x=(w-text_w)/2:y=14[pip];"
        f"[base][pip]overlay={ov_opts}[v]"
    )
    run([
        "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", src,
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], dst_name)
    stem = Path(dst_name).stem
    for vt in verify_ts:
        run(["-ss", f"{vt:.2f}", "-i", dst, "-frames:v", "1", "-q:v", "2",
             str(VER / f"fx_{stem}_{vt:.0f}s.jpg")], f"verify {stem} @{vt}s")


def build_c6_2b_caedrel_pip() -> None:
    src = str(CACHE / "Glj5DQ5jNOY.mp4")
    dst = str(OUT / "c6_2b_caedrel_pip.mp4")
    # Caedrel 左上框 x=0..296, y=0..254，2.30x 放大 -> 680x584，加邊框與標題條 -> 692x638，置中於 (614, 258)
    fc = (
        f"[0:v]split=2[base][cam];"
        f"[cam]crop=296:254:0:0,scale=680:584:flags=lanczos,unsharp=3:3:0.35,"
        f"pad=692:638:6:48:color=0xFF2E4D,"
        f"drawbox=x=6:y=6:w=680:h=42:color=0x11141E@0.94:t=fill,"
        f"drawtext=fontfile='{FONT}':text='放大看：Caedrel 現場嚇傻反應':fontsize=26:fontcolor=white:x=(w-text_w)/2:y=14[pip];"
        f"[base][pip]overlay=614:258:enable='between(t,0.2,7.9)'[v]"
    )
    run([
        "-ss", "304.6", "-t", "7.9", "-i", src,
        "-filter_complex", fc, "-map", "[v]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", dst,
    ], "c6_2b_caedrel_pip")
    run(["-ss", "3.5", "-i", dst, "-frames:v", "1", "-q:v", "2", str(VER / "fx_c6_2b_3.5s.jpg")], "verify c6_2b")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    VER.mkdir(parents=True, exist_ok=True)
    build_h1_selfie_first()
    build_duo_cam_pip("eBbgrrEPkzY.mp4", 338.5, 27.5, "c4_3_cam_pip.mp4",
                      "放大看：Caedrel × Caps 實況台訪談", None, [5.0, 20.0])
    build_duo_cam_pip("eBbgrrEPkzY.mp4", 372.5, 23.5, "c4_4_cam_pip.mp4",
                      "放大看：Caedrel × Caps 實況台訪談", None, [10.0])
    build_duo_cam_pip("Glj5DQ5jNOY.mp4", 222.5, 38.5, "c5_5_cam_pip.mp4",
                      "放大看：Caedrel × Caps 實況台對話", "between(t,0,22.5)", [10.0, 30.0])
    build_c6_2b_caedrel_pip()
    print("ALL 5 V2 PRE-COMPOSITE CLIPS READY")
