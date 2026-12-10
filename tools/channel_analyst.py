"""頻道數據演算與學習引擎（shorts-analyst 專用工具）。

用法：
  python tools/channel_analyst.py <channel_id_or_url> [--top 12] [--detail 15]

功能：
  1. 抓取指定 YouTube 頻道的公開長片（/videos）與短片（/shorts）清單。
  2. 針對高觀看與近期影片補抓詳細中繼資料（按讚數、留言數、精確上傳日、標籤、時長）。
  3. 演算爆款特徵勝率（主題類別、片長區間、標題鉤子結構、長短片表現、互動率與日均觀看）。
  4. 輸出結構化學習檔 data/analytics/channel_report_<日期>.json、
     可讀分析與新片建議報告 data/analytics/channel_insights_latest.md，
     以及供各部門自動讀取的製片規則 data/analytics/learned_rules.json。
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

from common import DATA, ROOT, TODAY, write_json, ytdlp, ytdlp_json

ANALYTICS_DIR = DATA / "analytics"

TOPIC_RULES = [
    ("LoL / LCK / T1", r"(?i)\b(lol|lck|t1|faker|zeus|doran|keria|oner|gumayusi|peyz|chovy|showmaker|deft|hle|gen\.?g|dk|blg|drx|worlds)\b|英雄聯盟|轉會|世界賽|上路|打野|中路"),
    ("GTA 6 / 遊戲大作", r"(?i)\b(gta\s?6|gta\s?vi|rockstar|ishowspeed|speed|kai\s?cenat)\b|罪惡城|實況主|開玩|30幀"),
    ("Toyz / 華語實況", r"(?i)\b(toyz|sup\s?bro|moonwalk)\b|狗都不吃|摺紙袋|3469|復出首播|出獄"),
    ("韓團 / K-pop", r"(?i)\b(kpop|k-pop|mama|ive|aespa|karina|winter|le\s?sserafim|bigbang|bts|blackpink|twice|newjeans|illit)\b|張員瑛|韓團|女團|太陽"),
    ("寵物 / 萌寵紓壓", r"(?i)\b(cat|cats|dog|dogs|puppy|kitten|pet|pets|asmr)\b|貓|狗|萌寵|毛小孩|白噪音|紓壓|療癒|吃播"),
    ("搞笑 / 迷因娛樂", r"(?i)\b(funny|meme|humor|comedy|laugh)\b|搞笑|爆笑|迷因|吐槽|翻車"),
]


def normalize_channel_url(raw: str) -> tuple[str, str]:
    s = raw.strip()
    m = re.search(r"(UC[0-9A-Za-z_-]{20,})", s)
    if m:
        cid = m.group(1)
        return cid, f"https://www.youtube.com/channel/{cid}"
    if s.startswith("http"):
        base = re.sub(r"/(videos|shorts|streams|featured).*$", "", s.rstrip("/"))
        return base.split("/")[-1], base
    return s, f"https://www.youtube.com/channel/{s}"


def fetch_tab(base_url: str, tab: str, limit: int = 200) -> list[dict]:
    url = f"{base_url}/{tab}"
    r = ytdlp(["--flat-playlist", "--dump-json", "--playlist-end", str(limit), url], timeout=120)
    rows = []
    for line in r.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
            vid = d.get("id")
            if not vid:
                continue
            rows.append({
                "id": vid,
                "title": d.get("title") or "",
                "views": int(d.get("view_count") or 0),
                "duration": int(d.get("duration") or 0),
                "tab": tab,
                "url": f"https://www.youtube.com/watch?v={vid}",
            })
        except Exception:
            pass
    return rows


def classify_topic(title: str) -> str:
    for name, pat in TOPIC_RULES:
        if re.search(pat, title):
            return name
    return "其他題材"


def duration_bucket(sec: int, tab: str) -> str:
    if tab == "shorts" or (0 < sec <= 62):
        if sec <= 0:
            return "Shorts（時長未知）"
        if sec <= 30:
            return "Shorts ≤30秒"
        if sec <= 45:
            return "Shorts 31-45秒"
        return "Shorts 46-62秒"
    if sec <= 180:
        return "中短片 1-3分"
    if sec <= 360:
        return "長片 3-6分"
    return "長片 6分以上"


def title_features(title: str) -> list[str]:
    feats = []
    if re.search(r"[?？]", title):
        feats.append("疑問懸念（含問號）")
    if re.search(r"[!！]", title):
        feats.append("情緒驚嘆（含驚嘆號）")
    if re.search(r"\d+", title):
        feats.append("具體數字（數據/年份/排名）")
    if re.search(r"[：:|｜【】「」]", title):
        feats.append("結構分段（冒號/括號/豎線）")
    if "#" in title:
        feats.append("標題含 Hashtag")
    if len(title) <= 28:
        feats.append("精簡標題（≤28字）")
    else:
        feats.append("完整資訊標題（>28字）")
    return feats


def enrich_details(items: list[dict], max_detail: int = 15) -> None:
    """對觀看前段與最新影片補抓精確按讚、留言、上傳日與標籤。"""
    if not items:
        return
    by_views = sorted(items, key=lambda x: x["views"], reverse=True)
    targets = []
    seen = set()
    for x in by_views[:max_detail]:
        if x["id"] not in seen:
            targets.append(x)
            seen.add(x["id"])
    for x in items[:5]:
        if x["id"] not in seen and len(targets) < max_detail + 5:
            targets.append(x)
            seen.add(x["id"])

    today_dt = date.today()
    for x in targets:
        d = ytdlp_json(x["url"], timeout=25)
        if not d:
            continue
        x["views"] = int(d.get("view_count") or x["views"])
        x["likes"] = int(d.get("like_count") or 0)
        x["comments"] = int(d.get("comment_count") or 0)
        x["duration"] = int(d.get("duration") or x["duration"])
        x["upload_date"] = d.get("upload_date") or ""
        x["tags"] = (d.get("tags") or [])[:12]
        x["channel_name"] = d.get("channel") or d.get("uploader") or ""
        x["subscribers"] = d.get("channel_follower_count")
        if x["upload_date"] and len(x["upload_date"]) == 8:
            try:
                ud = datetime.strptime(x["upload_date"], "%Y%m%d").date()
                age = max(1, (today_dt - ud).days)
                x["age_days"] = age
                x["views_per_day"] = round(x["views"] / age, 1)
            except Exception:
                pass
        if x["views"] > 0:
            x["engagement_pct"] = round((x["likes"] + x["comments"]) / x["views"] * 100, 2)


def analyze(items: list[dict], cid: str, base_url: str, top_n: int = 10) -> dict:
    if not items:
        return {"channel_id": cid, "channel_url": base_url, "checked_at": TODAY, "total_videos": 0}

    views_list = [x["views"] for x in items]
    median_v = statistics.median(views_list)
    mean_v = round(statistics.mean(views_list), 1)
    total_v = sum(views_list)
    channel_name = next((x.get("channel_name") for x in items if x.get("channel_name")), cid)
    subs = next((x.get("subscribers") for x in items if x.get("subscribers") is not None), None)

    for x in items:
        x["topic"] = classify_topic(x["title"])
        x["bucket"] = duration_bucket(x["duration"], x["tab"])
        x["features"] = title_features(x["title"])
        x["lift_vs_median"] = round(x["views"] / max(median_v, 1), 2)

    ranked = sorted(items, key=lambda x: x["views"], reverse=True)
    top_items = ranked[:top_n]
    bottom_items = ranked[-min(5, len(ranked)):]

    def group_stats(key_fn):
        groups = defaultdict(list)
        for x in items:
            keys = key_fn(x)
            if isinstance(keys, str):
                keys = [keys]
            for k in keys:
                groups[k].append(x["views"])
        out = []
        for k, vals in groups.items():
            med = statistics.median(vals)
            out.append({
                "name": k,
                "count": len(vals),
                "total_views": sum(vals),
                "avg_views": round(statistics.mean(vals), 1),
                "median_views": round(med, 1),
                "max_views": max(vals),
                "lift_vs_median": round(med / max(median_v, 1), 2),
            })
        return sorted(out, key=lambda r: (r["median_views"], r["avg_views"]), reverse=True)

    topic_stats = group_stats(lambda x: x["topic"])
    bucket_stats = group_stats(lambda x: x["bucket"])
    feature_stats = group_stats(lambda x: x["features"])
    tab_stats = group_stats(lambda x: "Shorts 短片" if x["tab"] == "shorts" else "橫式長片")

    # Derive actionable learned rules for downstream agents (scout / editor / director)
    winning_topics = [t["name"] for t in topic_stats if t["lift_vs_median"] >= 1.2 and t["count"] >= 1][:3]
    weak_topics = [t["name"] for t in topic_stats if t["lift_vs_median"] < 0.7 and t["count"] >= 2][:2]
    winning_buckets = [b["name"] for b in bucket_stats if b["lift_vs_median"] >= 1.1][:2]
    winning_features = [f["name"] for f in feature_stats if f["lift_vs_median"] >= 1.15][:3]

    recommendations = []
    if winning_topics:
        recommendations.append(f"主力加碼賽道：{', '.join(winning_topics)}（中位數觀看顯著高於頻道基準 {median_v:.0f} 次，建議佔每週排程 60% 以上）")
    if winning_buckets:
        recommendations.append(f"最佳片長區間：{', '.join(winning_buckets)}（完播與推流表現最佳，新片優先對齊此長度）")
    if winning_features:
        recommendations.append(f"高點擊標題基因：{', '.join(winning_features)}（新片上架包標題優先套用這些結構）")
    if weak_topics:
        recommendations.append(f"降頻或改切角賽道：{', '.join(weak_topics)}（中位數低於頻道基準 70%，若要續做須更換前 3 秒鉤子或縮圖風格）")
    if top_items:
        recommendations.append(f"爆款母體延伸：針對前 3 名爆款〈{top_items[0]['title'][:28]}〉等延伸『續集／反轉／同人物不同角度』，複製已驗證受眾池")

    return {
        "channel_id": cid,
        "channel_name": channel_name,
        "channel_url": base_url,
        "subscribers": subs,
        "checked_at": TODAY,
        "summary": {
            "total_videos": len(items),
            "total_views": total_v,
            "mean_views": mean_v,
            "median_views": round(median_v, 1),
            "max_views": ranked[0]["views"],
        },
        "tab_stats": tab_stats,
        "topic_stats": topic_stats,
        "bucket_stats": bucket_stats,
        "feature_stats": feature_stats,
        "top_videos": top_items,
        "bottom_videos": bottom_items,
        "learned_rules": {
            "updated_at": TODAY,
            "channel_id": cid,
            "baseline_median_views": round(median_v, 1),
            "winning_topics": winning_topics,
            "weak_topics": weak_topics,
            "winning_buckets": winning_buckets,
            "winning_title_features": winning_features,
            "recommendations": recommendations,
        },
        "all_videos": ranked,
    }


def render_markdown(rep: dict) -> str:
    s = rep.get("summary") or {}
    lines = [
        f"# 頻道數據演算與學習報告（`shorts-analyst`）",
        "",
        f"- **頻道名稱**：{rep.get('channel_name')}（`{rep.get('channel_id')}`）",
        f"- **頻道網址**：{rep.get('channel_url')}",
        f"- **訂閱數**：{rep.get('subscribers') if rep.get('subscribers') is not None else '公開未顯示'}",
        f"- **分析日期**：{rep.get('checked_at')}",
        f"- **公開影片總數**：{s.get('total_videos', 0)} 支｜**總觀看**：{s.get('total_views', 0):,}｜**平均觀看**：{s.get('mean_views', 0):,}｜**中位數觀看**：{s.get('median_views', 0):,}｜**最高單支**：{s.get('max_views', 0):,}",
        "",
        "## 一、演算法學習結論與新片製片建議（已同步至 `learned_rules.json`）",
    ]
    for i, rec in enumerate(rep.get("learned_rules", {}).get("recommendations", []), 1):
        lines.append(f"{i}. {rec}")

    lines += ["", "## 二、觀看數最高 Top 爆款榜", "| 排名 | 類型 | 觀看數 | 倍數(vs中位數) | 時長 | 互動率 | 標題 |", "| :---: | :---: | ---: | ---: | :---: | :---: | :--- |"]
    for i, v in enumerate(rep.get("top_videos", []), 1):
        eng = f"{v['engagement_pct']}%" if "engagement_pct" in v else "-"
        dur = f"{v['duration']}s" if v.get("duration") else "-"
        tab = "Shorts" if v.get("tab") == "shorts" else "長片"
        lines.append(f"| {i} | {tab} | {v['views']:,} | {v['lift_vs_median']}x | {dur} | {eng} | [{v['title']}]({v['url']}) |")

    lines += ["", "## 三、題材賽道勝率演算", "| 題材類別 | 影片數 | 中位數觀看 | 平均觀看 | 最高觀看 | 勝率倍數(vs頻道中位數) |", "| :--- | :---: | ---: | ---: | ---: | ---: |"]
    for t in rep.get("topic_stats", []):
        lines.append(f"| {t['name']} | {t['count']} | {t['median_views']:,} | {t['avg_views']:,} | {t['max_views']:,} | **{t['lift_vs_median']}x** |")

    lines += ["", "## 四、片長與格式勝率演算", "| 片長／格式區間 | 影片數 | 中位數觀看 | 平均觀看 | 勝率倍數 |", "| :--- | :---: | ---: | ---: | ---: |"]
    for b in rep.get("bucket_stats", []):
        lines.append(f"| {b['name']} | {b['count']} | {b['median_views']:,} | {b['avg_views']:,} | **{b['lift_vs_median']}x** |")

    lines += ["", "## 五、標題結構特徵勝率", "| 標題特徵 | 出現數 | 中位數觀看 | 勝率倍數 |", "| :--- | :---: | ---: | ---: |"]
    for f in rep.get("feature_stats", []):
        lines.append(f"| {f['name']} | {f['count']} | {f['median_views']:,} | **{f['lift_vs_median']}x** |")

    lines += ["", "## 六、觀看較低影片檢討（供避坑參考）", "| 類型 | 觀看數 | 時長 | 題材 | 標題 |", "| :---: | ---: | :---: | :--- | :--- |"]
    for v in rep.get("bottom_videos", []):
        tab = "Shorts" if v.get("tab") == "shorts" else "長片"
        dur = f"{v['duration']}s" if v.get("duration") else "-"
        lines.append(f"| {tab} | {v['views']:,} | {dur} | {v['topic']} | {v['title']} |")

    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="YouTube 頻道數據演算與學習工具（shorts-analyst）")
    ap.add_argument("channel", help="頻道 ID 或網址（支援 Studio 網址或公開網址）")
    ap.add_argument("--top", type=int, default=10, help="列出前幾名爆款（預設 10）")
    ap.add_argument("--detail", type=int, default=12, help="補抓幾支影片的詳細按讚／留言／上傳日（預設 12）")
    args = ap.parse_args()

    cid, base_url = normalize_channel_url(args.channel)
    print(f"[shorts-analyst] 開始掃描頻道：{cid} ({base_url})")
    vids_long = fetch_tab(base_url, "videos")
    vids_shorts = fetch_tab(base_url, "shorts")

    merged = {}
    for x in vids_long + vids_shorts:
        if x["id"] not in merged:
            merged[x["id"]] = x
        else:
            # 若同時出現在 videos 與 shorts，保留 shorts 標記並取較大觀看數
            if x["tab"] == "shorts":
                merged[x["id"]]["tab"] = "shorts"
            merged[x["id"]]["views"] = max(merged[x["id"]]["views"], x["views"])

    items = list(merged.values())
    print(f"[shorts-analyst] 抓到公開影片：長片 {len(vids_long)} 支、Shorts {len(vids_shorts)} 支，去重後共 {len(items)} 支")
    enrich_details(items, max_detail=args.detail)

    rep = analyze(items, cid, base_url, top_n=args.top)
    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    report_json = ANALYTICS_DIR / f"channel_report_{TODAY}.json"
    rules_json = ANALYTICS_DIR / "learned_rules.json"
    insights_md = ANALYTICS_DIR / "channel_insights_latest.md"

    write_json(report_json, rep)
    write_json(rules_json, rep.get("learned_rules") or {})
    insights_md.write_text(render_markdown(rep), encoding="utf-8")

    print(f"[完成] 完整數據：{report_json}")
    print(f"[完成] 學習規則：{rules_json}")
    print(f"[完成] 分析報告：{insights_md}")


if __name__ == "__main__":
    main()
