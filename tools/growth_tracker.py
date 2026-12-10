"""訂閱成長追蹤（訂閱加速計畫 2026-12）：把每次 channel_analyst 的結果記成一筆，算「每萬次觀看換幾個訂閱」與週目標進度。

用法：
  python tools/growth_tracker.py                 讀最新的 data/analytics/channel_report_*.json，記一筆並輸出報告
  python tools/growth_tracker.py --report-only   不記新的一筆，只用現有紀錄出報告

先跑 `tools/channel_analyst.py UCzOBTTTM4AdVt3Qvih3AijQ` 拿到最新報告，再跑這支。
紀錄：data/growth/kpi_log.jsonl（每行 {time, subs, views, shorts_views, long_views, videos}）
報告：data/growth/kpi_<日期>.md（給 Analyst 日報與 Growth Ops 用）
只用公開數據；公開觀看含 Shorts 重播，Subs/10K 是頻道整體估計，不是單支訂閱（單支要 Studio）。
"""
from __future__ import annotations

import argparse
import glob
import json
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "growth" / "kpi_log.jsonl"
SNAP = ROOT / "data" / "analytics" / "snapshots"

# 訂閱加速計畫第八節的週目標（累計訂閱下限、上限、Subs/10K 目標）
WEEKS = [
    ("W1", "2026-12-02", "2026-12-08", 110, 130, 2.2),
    ("W2", "2026-12-09", "2026-12-15", 190, 225, 2.8),
    ("W3", "2026-12-16", "2026-12-22", 280, 330, 3.2),
    ("W4", "2026-12-23", "2027-01-01", 370, 450, 3.5),
]
# 計畫第一節已實測的歷史點（補進紀錄當起點；只在紀錄檔不存在時寫入）
SEED = [
    {"time": "2026-11-22T00:00", "subs": 6, "views": 51201},
    {"time": "2026-11-23T00:00", "subs": 7, "views": 84092},
    {"time": "2026-11-27T00:00", "subs": 24, "views": 198689},
    {"time": "2026-11-29T19:26", "subs": 45, "views": 270799},
    {"time": "2026-12-01T00:31", "subs": 50, "views": 306000},
    {"time": "2026-12-01T17:46", "subs": 51, "views": 322376},
    {"time": "2026-12-02T16:36", "subs": 56, "views": 384948},
]


def _load() -> list[dict]:
    if not LOG.exists():
        LOG.parent.mkdir(parents=True, exist_ok=True)
        LOG.write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in SEED), encoding="utf-8")
    return [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines() if l.strip()]


def _latest_report() -> dict:
    files = sorted(glob.glob(str(ROOT / "data" / "analytics" / "channel_report_*.json")))
    if not files:
        raise SystemExit("找不到 channel_report_*.json，先跑 tools/channel_analyst.py")
    return json.loads(Path(files[-1]).read_text(encoding="utf-8"))


def _rate(a: dict, b: dict) -> float | None:
    dv = b["views"] - a["views"]
    return round((b["subs"] - a["subs"]) / dv * 10000, 2) if dv > 0 else None


def _t(s: str) -> datetime:
    return datetime.fromisoformat(s[:16])


def _week(now: datetime):
    for w in WEEKS:
        if _t(w[1] + "T00:00") <= now <= _t(w[2] + "T23:59"):
            return w
    return None


def _prev_snapshot(vids: list[dict]) -> dict:
    """找一份比今天早的快照，用來算單支增量（以 id 對）。"""
    files = sorted(SNAP.glob("2026-*.json")) + sorted(SNAP.glob("2027-*.json"))
    today = datetime.now().strftime("%Y-%m-%d")
    older = [f for f in files if not f.name.startswith(today)]
    if not older:
        return {}
    data = json.loads(older[-1].read_text(encoding="utf-8"))
    return {v["id"]: v for v in data}, older[-1].name


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args()
    log = _load()
    rep = _latest_report()
    vids = rep.get("all_videos") or []
    if not a.report_only:
        views = sum(v.get("views") or 0 for v in vids)
        row = {"time": datetime.now().strftime("%Y-%m-%dT%H:%M"), "subs": rep.get("subscribers"), "views": views,
               "shorts_views": sum(v.get("views") or 0 for v in vids if v.get("tab") == "shorts"),
               "long_views": sum(v.get("views") or 0 for v in vids if v.get("tab") != "shorts"), "videos": len(vids)}
        if row["subs"] is not None:
            log.append(row)
            with LOG.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    cur = log[-1]
    now = _t(cur["time"])
    prev = log[-2] if len(log) > 1 else cur
    week_ago = next((r for r in reversed(log) if _t(r["time"]) <= now - timedelta(days=7)), log[0])
    w = _week(now)
    lines = [f"# 訂閱成長 KPI（{cur['time']}）", "",
             f"- 訂閱 **{cur['subs']}**；公開總觀看 {cur['views']:,}",
             f"- 和上一筆（{prev['time']}）比：訂閱 {cur['subs'] - prev['subs']:+d}、觀看 {cur['views'] - prev['views']:+,}、"
             f"Subs/10K＝{_rate(prev, cur)}",
             f"- 和 7 天前（{week_ago['time']}）比：訂閱 {cur['subs'] - week_ago['subs']:+d}、"
             f"觀看 {cur['views'] - week_ago['views']:+,}、Subs/10K＝{_rate(week_ago, cur)}"]
    if w:
        lines.append(f"- 本週 {w[0]}（{w[1]}～{w[2]}）目標：累計 {w[3]}–{w[4]} 訂、Subs/10K ≥ {w[5]}；"
                     f"距下限還差 {max(0, w[3] - cur['subs'])} 訂")
    if "long_views" in cur:
        lines.append(f"- 長片總觀看 {cur['long_views']:,}（Shorts {cur['shorts_views']:,}）")
    # 2026-12-04 使用者：營利門檻（擴大版 YPP：500 訂＋90 天 3 支公開上傳＋90 天 300 萬有效 Shorts 觀看，或 12 個月 3,000 小時）
    days = max((now - _t(week_ago["time"])).total_seconds() / 86400, 1)
    sv = (cur.get("shorts_views") or cur["views"]) - (week_ago.get("shorts_views") or week_ago["views"])
    per_day, sub_day = sv / days, (cur["subs"] - week_ago["subs"]) / days
    left = max(0, 500 - cur["subs"])
    eta = f"約 {left / sub_day:.0f} 天" if sub_day > 0 else "目前沒有成長"
    lines += ["", "## 營利門檻進度（擴大版 YPP）", "",
              f"- 訂閱 {cur['subs']}／500，還差 {left}；照近 {days:.0f} 天每天 {sub_day:+.1f} 的速度，{eta}",
              f"- Shorts 公開觀看近 {days:.0f} 天每天約 {per_day:,.0f}，照這速度 90 天約 {per_day * 90:,.0f}（門檻 3,000,000）",
              "- ⚠️ 公開觀看數比 Studio 的「有效觀看」高，準確數字要看 Studio「賺取收益」頁，請使用者每週回報一次"]
    old = _prev_snapshot(vids)
    if old and vids:
        prev_map, name = old
        rows = []
        for v in vids:
            p = prev_map.get(v.get("id"))
            dv = (v.get("views") or 0) - ((p or {}).get("views") or 0)
            cr = round((v.get("comments") or 0) / v["views"] * 100, 3) if v.get("views") else None
            rows.append((dv, v, cr, p is None))
        rows.sort(key=lambda r: -r[0])
        lines += ["", f"## 單支增量（對照 {name}）前 10", "", "| 增量 | 觀看 | 留言率% | 類型 | 標題 |", "|---:|---:|---:|---|---|"]
        for dv, v, cr, new in rows[:10]:
            lines.append(f"| {dv:+,}{'（新）' if new else ''} | {v.get('views') or 0:,} | {cr} | {v.get('tab')} | "
                         f"{(v.get('title') or '')[:36]} |")
        longs = [r for r in rows if r[1].get("tab") != "shorts"]
        if longs:
            lines += ["", "## 長片（導流成效）", ""] + [f"- {r[0]:+,}｜{r[1].get('views') or 0:,}｜{(r[1].get('title') or '')[:40]}"
                                                    for r in longs]
    lines += ["", "> 只用公開數據；Subs/10K 是頻道整體估計。單支帶來多少訂閱要使用者從 Studio 匯出（data/learning/studio/）。"]
    out = ROOT / "data" / "growth" / f"kpi_{now.strftime('%Y-%m-%d')}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))
    print(f"\n報告：{out}")


if __name__ == "__main__":
    main()
