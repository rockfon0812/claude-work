"""聽聲音：用本機語音辨識（faster-whisper）把影片的一段或成品檔轉成帶時間的文字。

用法：
  python tools/listen.py <網址> --start S --end E [--lang zh|en|ko|ja]     聽原片的一段（沒有字幕軌時用）；時間是原片秒數
  python tools/listen.py --file <本機檔> [--start S --end E]             本機檔也可只聽一段（印出的時間是原檔秒數）
  python tools/listen.py --file output\...\short.mp4                        聽成品：確認旁白有念完、原音內容
輸出： 每行「起–訖｜文字」。一次最多聽 300 秒。第一次使用會下載模型（small 約 0.5 GB），之後離線可用。
限制： 只用 CPU，60 秒的聲音大約要 20–60 秒；人名、隊名、遊戲術語常聽錯，重要的專有名詞要另外從畫面或網頁確認。
       中文輸出可能是簡體，引用時自己轉成繁體。有配樂或多人同時說話時準確度會下降。
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from common import DATA, FFMPEG, load_config
from make_short import download, run_ff


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--lang")
    ap.add_argument("--model", help="tiny／base／small／medium（越大越準越慢）；預設：聽成品（--file）用 medium，其他讀 config 的 whisper_model 或 small")
    args = ap.parse_args()
    cfg = load_config()

    import os
    import warnings
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")   # Windows 沒開開發人員模式時的提示，不影響使用
    warnings.filterwarnings("ignore")
    work = DATA / "work" / f"listen_{os.getpid()}"
    work.mkdir(parents=True, exist_ok=True)
    try:
        if args.file:
            src, offset = Path(args.file).resolve(), 0.0   # ffmpeg 在工作資料夾執行，相對路徑會找不到
            if not src.exists():
                raise SystemExit(f"找不到檔案：{src}")
        else:
            if not args.url or args.start is None or args.end is None:
                raise SystemExit("聽原片要給網址與 --start --end")
            if args.end - args.start > 300:
                raise SystemExit("一次最多聽 300 秒，請縮小範圍")
            src, offset = download(args.url, work, (args.start, args.end)), args.start
        wav = work / "a.wav"
        cut = []
        if args.file and args.start is not None:   # 本機長檔只聽一段（12-03 統籌發現 --file 會忽略 --start/--end、整支轉錄）
            cut = ["-ss", str(args.start)] + (["-to", str(args.end)] if args.end is not None else [])
            offset = args.start
        run_ff(cut + ["-i", str(src), "-vn", "-ac", "1", "-ar", "16000", str(wav)], work, "取出聲音")

        from faster_whisper import WhisperModel
        # 檢查成品（--file，通常 <60 秒）預設用 medium：small 會漏掉開頭旁白、聽錯字（統籌 11-18 審 Toyz 發現）
        name = args.model or ("medium" if args.file else cfg.get("whisper_model", "small"))
        model = WhisperModel(name, device="cpu", compute_type="int8")
        segments, info = model.transcribe(str(wav), language=args.lang, vad_filter=True, beam_size=5)
        print(f"模型 {name}｜語言 {info.language}（把握度 {info.language_probability:.2f}）｜"
              + (f"成品檔 {src.name}" if args.file else f"原片 {args.start:.0f}–{args.end:.0f} 秒"))
        n = 0
        for s in segments:
            print(f"{s.start + offset:.1f}–{s.end + offset:.1f}｜{s.text.strip()}")
            n += 1
        if not n:
            print("（沒有辨識到說話聲）")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
