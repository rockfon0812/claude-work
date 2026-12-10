"""找出長影片裡最值得剪的片段：用 YouTube 的「最多人重播」熱度曲線，並列出章節與可用字幕。

用法： python tools/hotspots.py <YouTube 網址> [--length 30] [--top 5]
輸出： 印出熱度最高的幾個區間（秒）、所在章節、字幕語言；同時存 data/info/<id>.json 供 transcript.py 使用。
沒有熱度曲線的影片（觀看數不夠或太新）會明講，改用章節＋逐字稿判斷。
"""
from __future__ import annotations

import argparse

from common import DATA, write_json, ytdlp_json


def fetch_info(url: str) -> dict:
    info = ytdlp_json(url, ["--skip-download", "--no-playlist"], timeout=180)
    if not info:
        raise SystemExit("抓不到影片資訊")
    keep = {k: info.get(k) for k in ("id", "title", "channel", "duration", "view_count", "upload_date",
                                      "language", "chapters", "heatmap", "subtitles", "automatic_captions")}
    write_json(DATA / "info" / f"{info['id']}.json", keep)
    return keep


def windows(heat: list[dict], duration: float, length: int, top: int) -> list[tuple[float, float, float]]:
    """把熱度曲線換成每秒數值，滑動視窗取平均，挑出互不重疊的前幾名。跳過開頭 5%（片頭永遠偏高）。"""
    n = int(duration)
    per = [0.0] * n
    for h in heat:
        for t in range(int(h["start_time"]), min(int(h["end_time"]) + 1, n)):
            per[t] = h["value"]
    skip = int(n * 0.05)
    scored, cur = [], sum(per[skip:skip + length])
    for s in range(skip, n - length):
        scored.append((cur / length, s))
        cur += per[s + length] - per[s]
    picked: list[tuple[float, float, float]] = []
    for score, s in sorted(scored, reverse=True):
        if all(abs(s - p[0]) >= length for p in picked):
            picked.append((float(s), float(s + length), score))
            if len(picked) == top:
                break
    return picked


def chapter_at(chapters: list[dict] | None, t: float) -> str:
    for c in chapters or []:
        if c["start_time"] <= t < c["end_time"]:
            return c.get("title") or ""
    return ""


def fmt(t: float) -> str:
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--length", type=int, default=30)
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args()
    info = fetch_info(args.url)

    print(f"{info['title']}\n頻道：{info['channel']}｜長度 {fmt(info['duration'])}｜"
          f"觀看 {info.get('view_count') or 0:,}｜上傳 {info.get('upload_date')}｜語言 {info.get('language')}")
    manual = sorted(info.get("subtitles") or {})
    auto = info.get("automatic_captions") or {}
    print(f"人工字幕：{', '.join(manual) or '無'}｜自動字幕：{'有' if auto else '無'}")

    if info.get("heatmap"):
        print(f"\n最多人重播的 {args.length} 秒區間（熱度 0–1）：")
        for s, e, score in windows(info["heatmap"], info["duration"], args.length, args.top):
            ch = chapter_at(info.get("chapters"), s)
            print(f"  {fmt(s)}–{fmt(e)}（start={s:.0f} end={e:.0f}）熱度 {score:.2f}" + (f"｜章節：{ch}" if ch else ""))
        print("注意：區間起訖是機械切的，請用 transcript.py 看前後文，把起點對到一句話的開頭、終點對到講完。")
    else:
        print("\n這支影片沒有熱度曲線，請用章節與逐字稿（transcript.py）挑片段。")
    if info.get("chapters"):
        print("\n章節：")
        for c in info["chapters"]:
            print(f"  {fmt(c['start_time'])}  {c.get('title')}")


if __name__ == "__main__":
    main()
