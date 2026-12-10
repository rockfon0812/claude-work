"""找剪短影音的素材：搜尋 YouTube 近期高觀看的長影片，補抓完整資料後用多個訊號評分排序。

用法： python tools/find_videos.py <類別> [--range day|week|month] [--per-keyword 20] [--enrich 24]
       追話題： python tools/find_videos.py gaming --range day --topic worlds-final --min-seconds 30 \
                  --query "BLG GEN 決賽" --query "Bin 奪冠 採訪"
       類別見 config.json 的 categories
輸出： data/candidates/<日期>_<類別>.json（依分數排序），並印出前 20 名與各項訊號。

評分訊號（權重在 data/learning/weights.json，learn.py 累積夠多成效資料後會調整；沒有檔案時用下面的預設值）：
  velocity   每日觀看數（越新、漲越快越高）——平台正在推的影片
  outlier    觀看數 ÷ 頻道訂閱數——小頻道的爆款，代表題材本身有吸引力而不是靠粉絲
  subs_track 有人工字幕軌——可以用 transcript.py 精準選段
  chapters   有章節——好切
  heatmap    有「最多人重播」曲線——知道哪段最好看
  proven     來源頻道以前做出過通過審核／使用者喜歡的片（learn.py 學到的）
關鍵字來源：config 的 keywords ＋ learn.py 從高表現 Shorts 學到的詞（data/learning/keywords_<類別>.json）
           ＋ proven 頻道的最新上傳。
"""
from __future__ import annotations

import argparse
import math
import statistics
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from urllib.parse import quote

from common import DATA, TODAY, load_config, read_json, write_json, ytdlp_json

# YouTube 搜尋參數：依觀看數排序＋類型=影片＋上傳時間
SP = {"day": "CAMSBAgCEAE%3D", "week": "CAMSBAgDEAE%3D", "month": "CAMSBAgEEAE%3D"}
LEARN = DATA / "learning"
DEFAULT_WEIGHTS = {"velocity": 1.0, "outlier": 1.0, "subs_track": 0.6, "chapters": 0.3, "heatmap": 0.3, "proven": 0.8}
ZH = ("zh-TW", "zh-Hant", "zh-Hant-TW", "zh-HK", "zh")


def row_from(e: dict, keyword: str) -> dict | None:
    if not e or not e.get("id") or not e.get("duration"):
        return None
    ch = e.get("channel") or e.get("uploader") or ""
    return {"id": f"youtube:{e['id']}", "url": f"https://www.youtube.com/watch?v={e['id']}",
            "title": e.get("title") or "", "channel": ch, "channel_url": e.get("channel_url") or "",
            "credit": f"YouTube @{ch}", "duration": int(e["duration"]),
            "views": int(e.get("view_count") or 0), "keyword": keyword}


def search(keyword: str, rng: str, n: int) -> list[dict]:
    url = f"https://www.youtube.com/results?search_query={quote(keyword)}&sp={SP[rng]}"
    info = ytdlp_json(url, ["--flat-playlist", "--playlist-end", str(n)])
    return [r for r in (row_from(e, keyword) for e in (info or {}).get("entries") or []) if r]


def channel_latest(channel_url: str, n: int) -> list[dict]:
    info = ytdlp_json(channel_url.rstrip("/") + "/videos", ["--flat-playlist", "--playlist-end", str(n)])
    rows = []
    for e in (info or {}).get("entries") or []:
        r = row_from(e, "proven 頻道")
        if r:
            r["channel"] = r["channel"] or (info or {}).get("channel") or ""
            r["channel_url"] = channel_url
            r["credit"] = f"YouTube @{r['channel']}"
            rows.append(r)
    return rows


def enrich(r: dict) -> dict:
    v = ytdlp_json(r["url"], ["--skip-download", "--no-playlist"], timeout=120)
    if not v:
        r["enriched"] = False
        return r
    up = v.get("upload_date")
    age = (date.today() - datetime.strptime(up, "%Y%m%d").date()).days if up else None
    views = int(v.get("view_count") or r["views"])
    subs = v.get("channel_follower_count")
    manual = [k for k in (v.get("subtitles") or {}) if k != "live_chat"]
    r.update({
        "enriched": True, "views": views, "upload_date": up, "age_days": age,
        "views_per_day": round(views / max(age or 1, 1)),
        "subscribers": subs, "outlier": round(views / max(subs or 0, 1000), 2),
        "likes": v.get("like_count"), "language": v.get("language"),
        "manual_subs": manual, "zh_subs": any(k in manual for k in ZH),
        "auto_subs": bool(v.get("automatic_captions")),
        "chapters": len(v.get("chapters") or []), "heatmap": bool(v.get("heatmap")),
        "channel_url": v.get("channel_url") or r.get("channel_url") or "",
        "tags": (v.get("tags") or [])[:12],
    })
    return r


def zscores(vals: list[float]) -> list[float]:
    if len(vals) < 2:
        return [0.0] * len(vals)
    m, s = statistics.mean(vals), statistics.pstdev(vals) or 1.0
    return [(x - m) / s for x in vals]


def score(rows: list[dict], weights: dict, proven: set[str]) -> None:
    zv = zscores([math.log10(max(r["views_per_day"], 1)) for r in rows])
    zo = zscores([math.log10(max(r["outlier"], 0.01)) for r in rows])
    for r, a, b in zip(rows, zv, zo):
        parts = {"velocity": a, "outlier": b, "subs_track": 1.0 if r["zh_subs"] else 0.0,
                 "chapters": 1.0 if r["chapters"] >= 3 else 0.0, "heatmap": 1.0 if r["heatmap"] else 0.0,
                 "proven": 1.0 if r["channel_url"] and r["channel_url"] in proven else 0.0}
        r["signals"] = {k: round(v, 2) for k, v in parts.items()}
        r["score"] = round(sum(weights.get(k, 0) * v for k, v in parts.items()), 2)


def main() -> None:
    cfg = load_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("category", choices=list(cfg["categories"]))
    ap.add_argument("--range", choices=list(SP), default="week")
    ap.add_argument("--per-keyword", type=int, default=20)
    ap.add_argument("--enrich", type=int, default=24, help="補抓完整資料並評分的支數（依觀看數取前 N；0＝不評分）")
    ap.add_argument("--query", action="append",
                    help='追話題用：改用這些關鍵字搜尋（可重複給），不用類別的固定關鍵字。例：--query "BLG GEN 決賽" --query "Bin 奪冠"')
    ap.add_argument("--topic", help="話題代號（英數），會加在輸出檔名後面，例：worlds-final")
    ap.add_argument("--min-seconds", type=int, help="覆蓋最短長度（追話題時賽後訪問等短片也要，可設 30）")
    args = ap.parse_args()
    cat = cfg["categories"][args.category]
    used = set(read_json(DATA / "used.json", []))
    block = [b.lower() for b in cfg.get("blocked_channels", [])]
    words = [w.lower() for w in cfg.get("blocked_title_words", [])]
    lo = args.min_seconds or cat.get("min_seconds", cfg["long_min_seconds"])
    hi = cfg["long_max_seconds"]
    weights = {**DEFAULT_WEIGHTS, **read_json(LEARN / "weights.json", {}).get("weights", {})}
    learned = read_json(LEARN / f"keywords_{args.category}.json", {})
    proven = {c["channel_url"] for c in learned.get("proven_channels", []) if c.get("channel_url")}

    pool: dict[str, dict] = {}
    if args.query:
        keywords = list(args.query)
    else:
        keywords = list(cat["keywords"]) + [k for k in learned.get("keywords", []) if k not in cat["keywords"]]
    for kw in keywords:
        got = search(kw, args.range, args.per_keyword)
        tag = "（學到的）" if not args.query and kw not in cat["keywords"] else ""
        print(f"「{kw}」{tag}: {len(got)}")
        for r in got:
            pool.setdefault(r["id"], r)
    for ch in sorted(proven) if not args.query else []:
        got = channel_latest(ch, 8)
        print(f"proven 頻道 {ch}: {len(got)}")
        for r in got:
            pool.setdefault(r["id"], r)

    def ok(r: dict) -> bool:
        return (lo <= r["duration"] <= hi
                and not any(u.startswith(r["id"]) for u in used) and r["url"] not in used
                and not any(b in r["channel"].lower() for b in block)
                and not any(w in r["title"].lower() for w in words))

    cands = sorted((r for r in pool.values() if ok(r)), key=lambda r: -r["views"])
    print(f"（共 {len(pool)} 支，排除長度不符／已用過／封鎖清單後剩 {len(cands)} 支）")

    if args.enrich and cands:
        head = cands[: args.enrich]
        with ThreadPoolExecutor(4) as ex:
            head = list(ex.map(enrich, head))
        good = [r for r in head if r.get("enriched")]
        score(good, weights, proven)
        good.sort(key=lambda r: -r["score"])
        cands = good + [r for r in head if not r.get("enriched")] + cands[args.enrich:]

    out = DATA / "candidates" / (f"{TODAY}_{args.category}" + (f"_{args.topic}" if args.topic else "") + ".json")
    write_json(out, cands)
    print(f"\n{cat['name']}：{len(cands)} 個候選 → {out}")
    print("權重：" + "、".join(f"{k} {v}" for k, v in weights.items()) + "\n")
    for i, r in enumerate(cands[:20], 1):
        m, s = divmod(r["duration"], 60)
        if r.get("enriched"):
            flags = "".join(f for f, on in (("字", r["zh_subs"]), ("章", r["chapters"] >= 3), ("熱", r["heatmap"]),
                                            ("★", r["signals"]["proven"] > 0)) if on) or "-"
            subs = f"{r['subscribers']:,}" if r["subscribers"] else "?"
            print(f"{i:>2}. 分數 {r['score']:>5}｜日均 {r['views_per_day']:>8,}｜爆款比 {r['outlier']:>6}｜{flags:<4}｜"
                  f"{m}:{s:02d}｜{r['age_days']} 天前｜{r['channel']}（訂閱 {subs}）")
        else:
            print(f"{i:>2}. （未評分）{r['views']:>10,} 次｜{m}:{s:02d}｜{r['channel']}")
        print(f"    {r['title'][:60]}\n    {r['url']}")
    print("\n旗標：字＝有中文人工字幕軌　章＝有章節　熱＝有最多人重播曲線　★＝做出過好片的頻道")


if __name__ == "__main__":
    main()
