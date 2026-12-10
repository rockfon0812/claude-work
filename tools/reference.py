"""蒐集「別人的 Shorts」當學習資料：每個類別從主題標籤的 Shorts 頁分層抽樣，累積成資料集。

用法： python tools/reference.py <類別>|all [--per-tag 150] [--enrich 60]
輸出： 追加到 data/learning/reference.jsonl（每列一支影片在某一天的快照）。
       同一支影片隔幾天再抓一次就能算出「這幾天實際漲了多少」。抓完後跑 `tools/learn.py report`。

抽樣方式：
  1. 讀 config 每個類別的 reference_hashtags，抓 youtube.com/hashtag/<標籤>/shorts（只有 id 與觀看數）。
  2. 依觀看數排序後**等距抽樣**——高、中、低觀看都抽到。只看頭部會得出「紅的都這樣做」，
     但其實不紅的也這樣做；有紅有不紅才比得出差別。
  3. 補抓完整資料，只留：90 秒以內、標題含中文（目標市場）、符合該類別 relevance 字詞（有設定的話）。
     標籤頁有很多借標籤的無關影片，這一步會濾掉不少，實際寫入的支數會比抽的少。
"""
from __future__ import annotations

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime
from urllib.parse import quote

from common import DATA, TODAY, load_config, ytdlp_json

OUT = DATA / "learning" / "reference.jsonl"


def from_hashtag(tag: str, n: int) -> list[tuple[str, int]]:
    info = ytdlp_json(f"https://www.youtube.com/hashtag/{quote(tag)}/shorts",
                      ["--flat-playlist", "--playlist-end", str(n)])
    return [(e["id"], int(e.get("view_count") or 0)) for e in (info or {}).get("entries") or [] if e and e.get("id")]


def stratified(pool: list[tuple[str, int]], n: int) -> list[str]:
    pool = sorted(pool, key=lambda x: -x[1])
    if len(pool) <= n:
        return [i for i, _ in pool]
    step = len(pool) / n
    return [pool[int(k * step)][0] for k in range(n)]


def enrich(args: tuple[str, str, list[str]]) -> dict | None:
    vid, cat, relevance = args
    v = ytdlp_json(f"https://www.youtube.com/shorts/{vid}", ["--skip-download"], timeout=120)
    if not v or not v.get("duration") or not v.get("upload_date"):
        return None
    title = v.get("title") or ""
    if v["duration"] > 90 or not re.search(r"[一-鿿]", title):
        return None
    blob = (title + " " + " ".join(v.get("tags") or []) + " " + (v.get("description") or "")[:300]).lower()
    if relevance and not any(w.lower() in blob for w in relevance):
        return None
    age = (date.today() - datetime.strptime(v["upload_date"], "%Y%m%d").date()).days
    views = int(v.get("view_count") or 0)
    return {
        "snapshot": TODAY, "category": cat, "id": vid, "title": title, "channel": v.get("channel") or "",
        "channel_url": v.get("channel_url") or "", "subscribers": v.get("channel_follower_count"),
        "duration": int(v["duration"]), "views": views, "likes": v.get("like_count"),
        "comments": v.get("comment_count"), "upload_date": v["upload_date"], "age_days": age,
        "views_per_day": round(views / max(age, 1)), "tags": (v.get("tags") or [])[:20],
        "has_subs": bool([k for k in (v.get("subtitles") or {}) if k != "live_chat"]),
    }


def main() -> None:
    cfg = load_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("category", choices=list(cfg["categories"]) + ["all"])
    ap.add_argument("--per-tag", type=int, default=150)
    ap.add_argument("--enrich", type=int, default=60, help="每個類別抽幾支補抓完整資料")
    args = ap.parse_args()
    cats = list(cfg["categories"]) if args.category == "all" else [args.category]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seen_today = set()
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["snapshot"] == TODAY:
                    seen_today.add(r["id"])

    for cat in cats:
        c = cfg["categories"][cat]
        tags = c.get("reference_hashtags") or c.get("hashtags") or []
        pool: dict[str, int] = {}
        for tag in tags:
            got = from_hashtag(tag, args.per_tag)
            print(f"[{cat}] #{tag}: {len(got)} 支")
            for i, v in got:
                pool.setdefault(i, v)
        pick = stratified([(i, v) for i, v in pool.items() if i not in seen_today], args.enrich)
        with ThreadPoolExecutor(4) as ex:
            rows = [r for r in ex.map(enrich, [(i, cat, c.get("relevance") or []) for i in pick]) if r]
        with OUT.open("a", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"[{cat}] 樣本池 {len(pool)} 支，分層抽 {len(pick)} 支，過濾後寫入 {len(rows)} 支 → {OUT}")


if __name__ == "__main__":
    main()
