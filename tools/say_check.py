"""剪輯前先量旁白：把 plan 裡每個片段的 say 合成語音，量出實際秒數，和片段長度比對。不下載影片、不渲染。

用法： python tools/say_check.py data/plans/<日期>_<類別>.json [--only 1,3]
輸出： 每段「片段長度／旁白秒數／夠不夠」。旁白要比片段短 0.2 秒以上才放得進去。
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from common import DATA, load_config, read_json
from make_short import probe, segments_of, settings, tts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--only")
    args = ap.parse_args()
    cfg = load_config()
    items = read_json(Path(args.plan), None)
    if not isinstance(items, list):
        raise SystemExit(f"讀不到 plan：{args.plan}")
    only = {int(x) for x in args.only.split(",")} if args.only else None
    work = DATA / "work" / f"saycheck_{Path(args.plan).stem}"
    work.mkdir(parents=True, exist_ok=True)
    bad = 0
    for i, item in enumerate(items, 1):
        if only and i not in only:
            continue
        st = settings(item, cfg)
        print(f"\n第 {i} 項 {item.get('title')}（{st['mode']}）")
        if st["mode"] != "narrated":
            print("  不是 narrated，略過")
            continue
        segs = segments_of(item) if item.get("segments") else []
        lens = [(float(s["end"]) - float(s["start"])) / float(s.get("speed") or 1.0) for s in segs]
        total = sum(lens)
        for k, seg in enumerate(segs, 1):
            length = lens[k - 1]
            say = (seg.get("say") or "").strip()
            if not say:
                print(f"  {k}. 片段 {length:4.1f}s｜（無旁白：接著播前一段的旁白）")
                continue
            # 旁白可以跨到後面沒有旁白的片段
            j = k
            while j < len(segs) and not (segs[j].get("say") or "").strip():
                length += lens[j]
                j += 1
            mp3 = work / f"{i}_{k}.mp3"
            words = tts(say, mp3, st["voice"], st["rate"])
            d = probe(mp3)["duration"]
            if words:   # 與 make_short 相同：語音檔結尾的空白不算
                d = min(d, words[-1][1] + 0.15)
            room = length - 0.2
            if d > room:
                bad += 1
                verdict = f"念不完，多 {d - room:.1f}s → 片段延長到 {d + 0.3:.1f}s，或刪約 {int((d - room) * 4) + 1} 個字"
            elif room - d > 2.5:
                verdict = f"OK（片段多出 {room - d:.1f}s 沒有旁白，可考慮縮短片段或加一句）"
            else:
                verdict = "OK"
            print(f"  {k}. 片段 {length:4.1f}s｜旁白 {d:4.1f}s｜{len(say)} 字｜{verdict}\n     {say}")
        print(f"  總長 {total:.1f}s")
    shutil.rmtree(work, ignore_errors=True)
    if bad:
        print(f"\n有 {bad} 段旁白放不進片段。", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
