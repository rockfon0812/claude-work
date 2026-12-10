"""抓 YouTube 影片本身的字幕軌（不需安裝語音辨識），印出帶時間的逐字稿。

用法： python tools/transcript.py <YouTube 網址> [--start 秒] [--end 秒] [--lang zh-TW]
優先順序：人工中文字幕 > 人工原文字幕 > 自動字幕（影片原語言）。
輸出： 每行「開始秒–結束秒｜文字」，同時存 data/transcripts/<id>_<語言>.json。
       這些時間是原影片的秒數，可以直接填進 plan 的 subs。
影片完全沒有字幕軌時會失敗——那種情況才需要語音辨識（faster-whisper）。
"""
from __future__ import annotations

import argparse
import json
import urllib.request

from common import DATA, read_json, write_json
from hotspots import fetch_info

ZH = ("zh-TW", "zh-Hant", "zh-Hant-TW", "zh-HK", "zh", "zh-CN", "zh-Hans")


def pick(info: dict, want: str | None) -> tuple[str, str, list[dict]] | None:
    """回傳（語言, 種類, 格式清單）。"""
    manual = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    if want:
        for kind, src in (("人工", manual), ("自動", auto)):
            if want in src:
                return want, kind, src[want]
        return None
    for lang in ZH:
        if lang in manual:
            return lang, "人工", manual[lang]
    orig = info.get("language")
    for lang in ([orig] if orig else []) + [k for k in manual if k != "live_chat"]:
        if lang in manual:
            return lang, "人工", manual[lang]
    # 自動字幕：先找影片原語言（有配音軌的影片會有好幾個 -orig，不能隨便拿第一個）
    base = orig.split("-")[0] if orig else None
    order = ([f"{orig}-orig", f"{base}-orig", orig, base] if orig else []) + [k for k in auto if k.endswith("-orig")]
    for lang in order:
        if lang in auto:
            return lang, "自動", auto[lang]
    return None


def load_events(formats: list[dict]) -> list[dict]:
    url = next((f["url"] for f in formats if f.get("ext") == "json3"), None)
    if not url:
        raise SystemExit("這條字幕軌沒有 json3 格式")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    rows = []
    for ev in data.get("events", []):
        text = "".join(s.get("utf8", "") for s in ev.get("segs") or []).replace("\n", " ").strip()
        if not text:
            continue
        s = ev.get("tStartMs", 0) / 1000
        rows.append({"start": round(s, 2), "end": round(s + ev.get("dDurationMs", 0) / 1000, 2), "text": text})
    # 自動字幕的每一行會延伸到下一行出現之後，把結束時間收到下一行開始
    for a, b in zip(rows, rows[1:]):
        if a["end"] > b["start"]:
            a["end"] = b["start"]
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--lang")
    args = ap.parse_args()

    info = fetch_info(args.url)  # 字幕網址有時效，每次重抓
    got = pick(info, args.lang)
    if not got:
        langs = sorted(info.get("subtitles") or {})
        raise SystemExit(f"找不到可用字幕（人工字幕：{langs or '無'}；自動字幕：{'有' if info.get('automatic_captions') else '無'}）")
    lang, kind, formats = got
    rows = load_events(formats)
    write_json(DATA / "transcripts" / f"{info['id']}_{lang}.json", rows)

    end = args.end if args.end is not None else info["duration"]
    print(f"{info['title']}｜字幕：{kind} {lang}｜{args.start:.0f}–{end:.0f} 秒")
    for r in rows:
        if r["end"] >= args.start and r["start"] <= end:
            print(f"{r['start']:.1f}–{r['end']:.1f}｜{r['text']}")


if __name__ == "__main__":
    main()
