"""短影音市場研究：抓 YouTube 上的英雄聯盟 Shorts，統計什麼樣的內容觀看數高。

資料來源：
  1. 主題標籤的 Shorts 頁（config: research_hashtags）——只有 id 與觀看數
  2. 關鍵字搜尋加上 #shorts（config: research_keywords）——只留 3 分鐘以內
接著對觀看數最高的 N 支逐一抓完整資料（標題、長度、上傳日、按讚、頻道訂閱數）。

用法： python tools/research.py [--enrich 40] [--per-source 80]
輸出： data/research/<日期>.json（原始資料）、data/research/<日期>.md（統計報告）
"""
from __future__ import annotations

import argparse
import re
import statistics
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime

from common import DATA, TODAY, load_config, write_json, ytdlp_json

STOP = {"shorts", "short", "lol", "英雄聯盟", "league", "of", "legends", "leagueoflegends",
        "the", "and", "for", "with", "you", "this"}
# 標籤頁常混入借標籤的無關影片（足球、迷因），用這個條件濾掉
LOL = re.compile(r"英雄聯盟|英雄联盟|聯盟精華|league\s*of\s*legends|leagueoflegends|\blol\b|\blck\b|\blpl\b|\blec\b|"
                 r"faker|riot\s*games|summoner'?s rift|召喚峽谷|worlds 20\d\d|世界賽", re.I)


def from_hashtag(tag: str, n: int) -> list[dict]:
    info = ytdlp_json(f"https://www.youtube.com/hashtag/{tag}/shorts",
                      ["--flat-playlist", "--playlist-end", str(n)])
    return [{"id": e["id"], "views": int(e.get("view_count") or 0), "found_by": f"#{tag}"}
            for e in (info or {}).get("entries") or [] if e and e.get("id")]


def from_search(keyword: str, n: int) -> list[dict]:
    info = ytdlp_json(f"ytsearch{n}:{keyword} #shorts", ["--flat-playlist"])
    return [{"id": e["id"], "views": int(e.get("view_count") or 0), "found_by": keyword}
            for e in (info or {}).get("entries") or []
            if e and e.get("id") and e.get("duration") and e["duration"] <= 180]


def enrich(row: dict) -> dict | None:
    v = ytdlp_json(f"https://www.youtube.com/shorts/{row['id']}", ["--skip-download"], timeout=120)
    if not v or not v.get("duration"):
        return None
    up = v.get("upload_date")
    age = (date.today() - datetime.strptime(up, "%Y%m%d").date()).days if up else None
    views = int(v.get("view_count") or row["views"])
    blob = " ".join([v.get("title") or "", " ".join(v.get("tags") or []), (v.get("description") or "")[:300]])
    if not LOL.search(blob):
        return {"id": row["id"], "relevant": False}
    return {
        "relevant": True,
        "zh": bool(re.search(r"[一-鿿]", v.get("title") or "")),
        "id": row["id"],
        "url": f"https://www.youtube.com/shorts/{row['id']}",
        "found_by": row["found_by"],
        "title": v.get("title") or "",
        "channel": v.get("channel") or "",
        "subscribers": v.get("channel_follower_count"),
        "duration": int(v["duration"]),
        "views": views,
        "likes": v.get("like_count"),
        "upload_date": up,
        "age_days": age,
        "views_per_day": round(views / max(age, 1)) if age is not None else None,
        "tags": (v.get("tags") or [])[:15],
    }


def bucket(sec: int) -> str:
    for hi, name in ((15, "0–15 秒"), (30, "16–30 秒"), (45, "31–45 秒"), (60, "46–60 秒")):
        if sec <= hi:
            return name
    return "61 秒以上"


def words(r: dict) -> set[str]:
    t = r["title"]
    found = re.findall(r"#(\w+)", t) + re.findall(r"[【\[](.+?)[】\]]", t) + r["tags"]
    return {w.strip().lower() for w in found if w.strip().lower() not in STOP and len(w.strip()) >= 2}


def med(v: list) -> str:
    return f"{int(statistics.median(v)):,}" if v else "—"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--enrich", type=int, default=100, help="抓完整資料的支數（依觀看數由高到低）")
    ap.add_argument("--per-source", type=int, default=80)
    args = ap.parse_args()
    cfg = load_config()

    pool: dict[str, dict] = {}
    for tag in cfg["research_hashtags"]:
        got = from_hashtag(tag, args.per_source)
        print(f"#{tag}: {len(got)} 支")
        for r in got:
            pool.setdefault(r["id"], r)
    for kw in cfg["research_keywords"]:
        got = from_search(kw, min(args.per_source, 50))
        print(f"搜尋「{kw}」: {len(got)} 支")
        for r in got:
            pool.setdefault(r["id"], r)
    if not pool:
        raise SystemExit("沒有抓到任何影片，請檢查網路或 yt-dlp 版本。")

    top = sorted(pool.values(), key=lambda r: -r["views"])[: args.enrich]
    with ThreadPoolExecutor(4) as ex:
        got = [r for r in ex.map(enrich, top) if r]
    failed = len(top) - len(got)
    rows = [r for r in got if r["relevant"]]
    off_topic = len(got) - len(rows)
    if not rows:
        raise SystemExit("抓到的影片都與英雄聯盟無關，請調整 config 的標籤與關鍵字。")
    write_json(DATA / "research" / f"{TODAY}.json", {"pool_size": len(pool), "enriched": rows})

    zh = [r for r in rows if r["zh"]]
    L = [f"# 英雄聯盟短影音市場快照（{TODAY}）", "",
         f"- 樣本池：{len(pool)} 支不重複 Shorts（{len(cfg['research_hashtags'])} 個主題標籤頁＋"
         f"{len(cfg['research_keywords'])} 組關鍵字搜尋）。",
         f"- 對其中觀看數最高的 {len(top)} 支抓完整資料：{len(rows)} 支確實是英雄聯盟內容"
         f"（其中中文標題 {len(zh)} 支），{off_topic} 支是借標籤的無關影片已排除，{failed} 支抓取失敗。",
         "- 限制：這是搜尋與標籤頁的樣本、而且只看頭部影片，不是全站統計；"
         "只看得到成功的影片，看不到同類型但沒紅的影片，所以不能直接推論「這樣做就會紅」。", ""]

    by_b = defaultdict(list)
    for r in rows:
        by_b[bucket(r["duration"])].append(r)
    L += ["## 頭部影片的長度", "", "| 長度 | 支數 | 觀看數中位數 | 每日觀看中位數 |", "|---|---:|---:|---:|"]
    for name in ("0–15 秒", "16–30 秒", "31–45 秒", "46–60 秒", "61 秒以上"):
        g = by_b.get(name)
        if g:
            L.append(f"| {name} | {len(g)} | {med([r['views'] for r in g])} | "
                     f"{med([r['views_per_day'] for r in g if r['views_per_day'] is not None])} |")

    ages = [r["age_days"] for r in rows if r["age_days"] is not None]
    if ages:
        recent = sum(1 for a in ages if a <= 30)
        L += ["", f"上傳時間：{recent} 支是近 30 天內上傳，{len(ages) - recent} 支更早（天數中位數 {med(ages)}）。"]

    L += ["", "## 近 90 天上傳、每日觀看數最高的影片（最能代表現在的流量）", "",
          "| 每日觀看 | 總觀看 | 天數 | 秒數 | 頻道（訂閱） | 標題 | 連結 |", "|---:|---:|---:|---:|---|---|---|"]
    fresh = [r for r in rows if r["age_days"] is not None and r["age_days"] <= 90]
    for r in sorted(fresh, key=lambda r: -r["views_per_day"])[:15]:
        sub = f"{r['subscribers']:,}" if r["subscribers"] else "?"
        t = r["title"].replace("|", "｜")[:60]
        L.append(f"| {r['views_per_day']:,} | {r['views']:,} | {r['age_days']} | {r['duration']} | "
                 f"{r['channel']}（{sub}） | {t} | {r['url']} |")

    L += ["", "## 總觀看數最高的 15 支", "", "| 總觀看 | 天數 | 秒數 | 頻道 | 標題 | 連結 |", "|---:|---:|---:|---|---|---|"]
    for r in sorted(rows, key=lambda r: -r["views"])[:15]:
        t = r["title"].replace("|", "｜")[:60]
        L.append(f"| {r['views']:,} | {r['age_days']} | {r['duration']} | {r['channel']} | {t} | {r['url']} |")

    L += ["", "## 中文標題的頭部影片（最接近台灣市場）", "",
          "| 總觀看 | 每日觀看 | 天數 | 秒數 | 頻道 | 標題 | 連結 |", "|---:|---:|---:|---:|---|---|---|"]
    for r in sorted(zh, key=lambda r: -r["views"])[:15]:
        t = r["title"].replace("|", "｜")[:60]
        L.append(f"| {r['views']:,} | {r['views_per_day']:,} | {r['age_days']} | {r['duration']} | "
                 f"{r['channel']} | {t} | {r['url']} |")

    by_c = defaultdict(list)
    for r in rows:
        by_c[r["channel"]].append(r["views"])
    L += ["", "## 頭部影片中出現 2 支以上的頻道", "", "| 頻道 | 支數 | 觀看數中位數 |", "|---|---:|---:|"]
    for c, v in sorted(((c, v) for c, v in by_c.items() if len(v) >= 2), key=lambda x: -len(x[1]))[:15]:
        L.append(f"| {c} | {len(v)} | {med(v)} |")

    wv = defaultdict(list)
    for r in rows:
        for w in words(r):
            wv[w].append(r["views"])
    L += ["", "## 頭部影片常見的標籤與關鍵字（出現 3 次以上）", "", "| 關鍵字 | 次數 |", "|---|---:|"]
    for w, n in Counter({w: len(v) for w, v in wv.items() if len(v) >= 3}).most_common(25):
        L.append(f"| {w} | {n} |")

    out = DATA / "research" / f"{TODAY}.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"報告：{out}")


if __name__ == "__main__":
    main()
