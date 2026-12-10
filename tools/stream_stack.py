"""直播素材 → 直式上下分割片段（上：遊戲畫面，下：放大的實況主視訊框），給 make_short 當本機素材用。

用法：
  python tools/stream_stack.py <網址> <開始秒> <結束秒> <輸出.mp4> [--game x,y,w,h] [--cam x,y,w,h] [--src-w 918]
  python tools/stream_stack.py --batch <清單.json>      清單：{"url":..., "clips":[{"name":"m01","start":592.6,"end":596.6}, ...],
                                                         "out_dir":"data/work/keria_pacify/stack", "game":[...], "cam":[...]}

座標以原片像素為準（預設值是 DAX2vJ15Fps Keria Pacify 轉載，918x720）：
  game：遊戲畫面要保留的區域。預設 0,20,918,430——刻意切在燒錄英文字幕（y≈505）、右下視訊框、左下贊助商輪播之上，
        所以遊戲區不必再用 cover_subs 霧化。
  cam ：視訊框（含 KERIA 名牌）。預設 718,455,200,165。
版面（1080x1920）：上方 0–230 留給 make_short 的大標；遊戲區寬 1080 置於 y=230；視訊框放大到寬 720 置中於遊戲區下方；
  背景是霧化的遊戲畫面。make_short 直式素材的字幕離底 440（約 y≈1400–1480），在視訊框下方，不會壓臉。
可調：--game-y（遊戲區上緣）、--cam-w（視訊框寬）；batch 清單也可寫 "game_y"、"cam_w"。遊戲區要大：game 裁窄一點（寬高比越接近 1.4，放大後越高）。
輸出 30fps、AAC 48kHz 立體聲；plan 裡把這個檔案路徑當 url，start 0、end＝片長。
不做鏡像、不改速、不變調。
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_short import download, probe  # noqa: E402
from common import FFMPEG  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
GAME_Y = 230
CAM_W = 720
GAP = 24


def _rect(s: str | list) -> list[int]:
    if isinstance(s, list):
        return [int(v) for v in s]
    return [int(float(v)) for v in s.split(",")]


def build(url: str, start: float, end: float, out: Path, game=(0, 20, 918, 430), cam=(718, 455, 200, 165),
          game_y: int = GAME_Y, cam_w: int = CAM_W, gap: int = GAP) -> Path:
    out = out if out.is_absolute() else ROOT / out
    out.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="stack_", dir=str(ROOT / "data" / "work")))
    try:
        src = download(url, work, (start, end))
        info = probe(src)
        gx, gy, gw, gh = game
        cx, cy, cw, ch = cam
        game_h = int(round(W * gh / gw / 2)) * 2
        cam_h = int(round(cam_w * ch / cw / 2)) * 2
        cam_y = game_y + game_h + gap
        fc = (
            f"[0:v]fps=30,split=3[a][b][c];"
            f"[a]crop={gw}:{gh}:{gx}:{gy},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=28:3,eq=brightness=-0.18[bg];"
            f"[b]crop={gw}:{gh}:{gx}:{gy},scale={W}:{game_h}:flags=lanczos,eq=brightness=0.05:contrast=1.06,"
            f"unsharp=5:5:0.5[game];"
            f"[c]crop={cw}:{ch}:{cx}:{cy},scale={cam_w}:{cam_h}:flags=lanczos,unsharp=5:5:0.7[cam];"
            f"[bg][game]overlay=0:{game_y}[t];"
            f"[t]drawbox=x={(W - cam_w) // 2 - 6}:y={cam_y - 6}:w={cam_w + 12}:h={cam_h + 12}:color=black@0.55:t=fill[t2];"
            f"[t2][cam]overlay=({W}-w)/2:{cam_y},format=yuv420p[v]"
        )
        cmd = [FFMPEG, "-v", "error", "-y", "-i", str(src), "-filter_complex", fc, "-map", "[v]"]
        if info.get("has_audio"):
            cmd += ["-map", "0:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-t", f"{end - start:.3f}", str(out)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr[-1500:])
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("start", nargs="?", type=float)
    ap.add_argument("end", nargs="?", type=float)
    ap.add_argument("out", nargs="?")
    ap.add_argument("--game", default="0,20,918,430")
    ap.add_argument("--cam", default="718,455,200,165")
    ap.add_argument("--game-y", type=int, default=GAME_Y, help="遊戲區上緣 y（預設 230）")
    ap.add_argument("--cam-w", type=int, default=CAM_W, help="視訊框放大後寬度（預設 720）")
    ap.add_argument("--batch")
    a = ap.parse_args()
    if a.batch:
        spec = json.loads(Path(a.batch).read_text(encoding="utf-8"))
        game, cam = _rect(spec.get("game", a.game)), _rect(spec.get("cam", a.cam))
        out_dir = Path(spec.get("out_dir", "data/work/stack"))
        for c in spec["clips"]:
            o = build(c.get("url", spec["url"]), float(c["start"]), float(c["end"]), out_dir / f"{c['name']}.mp4", game, cam,
                      int(spec.get("game_y", a.game_y)), int(spec.get("cam_w", a.cam_w)))
            print(f"{c['name']}: {o}  ({float(c['end']) - float(c['start']):.2f}s)")
        return
    if not (a.url and a.start is not None and a.end is not None and a.out):
        ap.error("需要 <網址> <開始秒> <結束秒> <輸出.mp4> 或 --batch")
    print(build(a.url, a.start, a.end, Path(a.out), _rect(a.game), _rect(a.cam), a.game_y, a.cam_w))


if __name__ == "__main__":
    main()
