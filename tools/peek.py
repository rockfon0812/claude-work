"""下標題／選片段前先看素材內容：輸出畫面縮圖（用 Read 工具看圖）。

用法：
  python tools/peek.py <網址> [<網址> ...]                 整支短素材，各一張 3x2 縮圖
  python tools/peek.py <網址> --start 120 --end 165 [--every 5]
                                                          長影片的一段，每 N 秒一格（3x3 一張，可能多張）；
                                                          台灣影片多半有內嵌字幕，可以直接從縮圖讀到在講什麼
輸出： data/peek/NN.jpg（或 NN_k.jpg）。素材檔看完即刪。
"""
from __future__ import annotations

import argparse
import os
import shutil
import sys

from common import DATA, ffmpeg, load_config
from make_short import download, probe


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("urls", nargs="+")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--every", type=float, default=5)
    args = ap.parse_args()
    section = (args.start, args.end) if args.start is not None and args.end is not None else None
    if section and section[1] - section[0] > 180:
        raise SystemExit("一次最多看 180 秒，請縮小範圍")

    # 每次執行用自己的資料夾，多個子代理同時 peek 才不會互相覆蓋或鎖檔
    tag = f"{os.getpid()}"
    out_dir = DATA / "peek" / tag
    out_dir.mkdir(parents=True, exist_ok=True)
    for i, url in enumerate(args.urls, 1):
        work = DATA / "work" / f"peek_{tag}_{i}"
        work.mkdir(parents=True, exist_ok=True)
        try:
            src = download(url, work, section)
            info = probe(src)
            if section:
                for old in out_dir.glob(f"{i:02d}_*.jpg"):
                    old.unlink()
                # 每格左上角印出那一格在原片的實際秒數（在取樣之前印，所以是那一格真正的時間）
                shutil.copyfile(load_config()["font_bold"], work / "font.ttc")
                stamp = (f"drawtext=fontfile=font.ttc:text='%{{eif\\:t+{section[0]:.2f}\\:d}}s':fontsize=64:"
                         "fontcolor=yellow:borderw=5:bordercolor=black:x=24:y=20")
                ffmpeg(["-i", src.name, "-vf", f"{stamp},fps=1/{args.every:.2f},scale=640:-2,tile=3x3", "-q:v", "4",
                        str(out_dir / f"{i:02d}_%d.jpg")], cwd=work)
                sheets = sorted(out_dir.glob(f"{i:02d}_*.jpg"))
                print(f"{i}. 原片 {section[0]:.0f}–{section[1]:.0f} 秒，每格間隔 {args.every:.0f} 秒"
                      f"（由左到右、由上到下；每格左上角的黃字是原片秒數，以它為準），共 {len(sheets)} 張：")
                for p in sheets:
                    print(f"   {p}")
            else:
                step = max(info["duration"] / 6, 0.5)
                out = out_dir / f"{i:02d}.jpg"
                ffmpeg(["-i", str(src), "-vf", f"fps=1/{step:.2f},scale=640:-2,tile=3x2", "-frames:v", "1",
                        "-q:v", "4", str(out)])
                print(f"{i}. {info['duration']:.0f} 秒 {info['w']}x{info['h']} → {out}")
            print(f"   {url}")
        except Exception as e:
            print(f"{i}. 失敗：{e}\n   {url}", file=sys.stderr)
        finally:
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
