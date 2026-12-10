"""搜尋可剪輯的英雄聯盟精華素材：Twitch 實況主的熱門 Clips ＋ YouTube 本週上傳的影片。

用法： python tools/find_clips.py [--per-source 15]
輸出： data/candidates/<日期>.json，依觀看數排序，並排除已用過的素材（data/used.json）。
"""
from __future__ import annotations

import argparse
from urllib.parse import quote

from common import DATA, TODAY, load_config, read_json, write_json, ytdlp_json

SP_THIS_WEEK = "EgIIAw%3D%3D"


def twitch(channel: str, rng: str, n: int) -> list[dict]:
    info = ytdlp_json(f"https://www.twitch.tv/{channel}/clips?range={rng}",
                      ["--flat-playlist", "--playlist-end", str(n)])
    rows = []
    for e in (info or {}).get("entries") or []:
        if not e or not e.get("url"):
            continue
        rows.append({
            "source": "twitch",
            "id": f"twitch:{e.get('id')}",
            "url": e["url"],
            "title": e.get("title") or "",
            "channel": channel,
            "credit": f"twitch.tv/{channel}",
            "duration": int(e.get("duration") or 0),
            "views": int(e.get("view_count") or 0),
        })
    return rows


def youtube(keyword: str, n: int, max_sec: int) -> list[dict]:
    url = f"https://www.youtube.com/results?search_query={quote(keyword)}&sp={SP_THIS_WEEK}"
    info = ytdlp_json(url, ["--flat-playlist", "--playlist-end", str(n)])
    rows = []
    for e in (info or {}).get("entries") or []:
        if not e or not e.get("id") or not e.get("duration"):
            continue
        if e["duration"] > max_sec:
            continue
        ch = e.get("channel") or e.get("uploader") or ""
        rows.append({
            "source": "youtube",
            "id": f"youtube:{e['id']}",
            "url": f"https://www.youtube.com/watch?v={e['id']}",
            "title": e.get("title") or "",
            "channel": ch,
            "credit": f"YouTube @{ch}",
            "duration": int(e["duration"]),
            "views": int(e.get("view_count") or 0),
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-source", type=int, default=15)
    args = ap.parse_args()
    cfg = load_config()
    used = set(read_json(DATA / "used.json", []))

    rows: dict[str, dict] = {}
    for ch in cfg["twitch_channels"]:
        got = twitch(ch, cfg["twitch_range"], args.per_source)
        print(f"Twitch {ch}: {len(got)}")
        rows.update({r["id"]: r for r in got})
    for kw in cfg["clip_keywords"]:
        got = youtube(kw, args.per_source, cfg["max_source_seconds"])
        print(f"YouTube「{kw}」: {len(got)}")
        rows.update({r["id"]: r for r in got})

    cands = [r for r in rows.values() if r["id"] not in used and r["url"] not in used]
    cands.sort(key=lambda r: -r["views"])
    out = DATA / "candidates" / f"{TODAY}.json"
    write_json(out, cands)
    print(f"\n共 {len(cands)} 個候選（已排除用過的 {len(rows) - len(cands)} 個）→ {out}\n")
    for i, r in enumerate(cands[:25], 1):
        print(f"{i:>2}. [{r['source']}] {r['views']:>9,} 次 {r['duration']:>4}s  {r['channel']}｜{r['title'][:50]}")
        print(f"    {r['url']}")


if __name__ == "__main__":
    main()
