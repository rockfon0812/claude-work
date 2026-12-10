"""YouTube 標竿影片技術學習引擎（shorts-analyst 專用工具）。

用法：
  python tools/competitor_learner.py [--samples 4]

功能：
  1. 在 YouTube 搜尋高流量 LoL／電競標竿影片（涵蓋台灣／中文深度說書長片、爆款 LoL Shorts、實況爆笑剪輯、賽事名場面）。
  2. 統計高觀看影片的標題鉤子結構、片長分布、互動率與高頻關鍵字。
  3. 針對精選標竿爆款下載前 30 秒片段，透過 ffmpeg 場景偵測（scdet）實測「真實剪輯節奏（平均幾秒一刀／每分鐘切鏡數）」與「首 3 秒視覺鉤子截圖（sheet.jpg）」。
  4. 輸出結構化影片技術規則 data/analytics/competitor_craft_rules.json 與研究報告 data/analytics/competitor_craft_study_<日期>.md，供 shorts-editor 直接套用升級剪輯技術。
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

from common import DATA, TODAY, ffmpeg, write_json, ytdlp

ANALYTICS_DIR = DATA / "analytics"
STUDY_DIR = ANALYTICS_DIR / "competitor_sheets"

SEARCH_BUCKETS = [
    ("中文深度說書長片", "ytsearch8:英雄聯盟 故事 解析 Faker LCK"),
    ("爆款 LoL Shorts", "ytsearch8:League of Legends Faker T1 funny moments #shorts"),
    ("中文 LoL 短片爆款", "ytsearch8:英雄聯盟 Faker T1 LCK #shorts"),
    ("LCK 轉會與賽評分析", "ytsearch8:LCK 轉會 T1 GEN HLE 分析"),
]


def search_bucket(query: str) -> list[dict]:
    r = ytdlp(["--flat-playlist", "--dump-single-json", query], timeout=90)
    if r.returncode != 0:
        return []
    raw = r.stdout if isinstance(r.stdout, str) else r.stdout.decode("utf-8", errors="replace")
    data = json.loads(raw)
    out = []
    for e in (data.get("entries") or []):
        vid = e.get("id")
        if not vid:
            continue
        views = int(e.get("view_count") or 0)
        dur = int(e.get("duration") or 0)
        out.append({
            "id": vid,
            "title": e.get("title") or "",
            "channel": e.get("channel") or e.get("uploader") or "",
            "views": views,
            "duration": dur,
            "url": f"https://www.youtube.com/watch?v={vid}",
        })
    return sorted(out, key=lambda x: x["views"], reverse=True)


def measure_cut_rhythm(vid: str, url: str, max_sec: int = 30) -> dict:
    """下載標竿影片前 max_sec 秒，實測剪輯切鏡節奏（scdet）並產出前 12 秒視覺鉤子截圖表。"""
    STUDY_DIR.mkdir(parents=True, exist_ok=True)
    clip = STUDY_DIR / f"{vid}_30s.mp4"
    sheet = STUDY_DIR / f"{vid}_hook_sheet.jpg"
    if not clip.exists():
        try:
            r = ytdlp([
                "-f", "b[height<=480][ext=mp4]/bv*[height<=480][ext=mp4]+ba[ext=m4a]/b[height<=480]/b",
                "--download-sections", f"*0:00-0:{max_sec:02d}",
                "-o", str(clip),
                url,
            ], timeout=45)
        except subprocess.TimeoutExpired:
            return {"ok": False}
        if r.returncode != 0 or not clip.exists():
            return {"ok": False}

    # Measure scene cuts with ffmpeg scdet (threshold=10)
    r = ffmpeg(["-i", str(clip), "-vf", "scdet=threshold=10", "-f", "null", "-"])
    stderr = r.stderr if isinstance(r.stderr, str) else r.stderr.decode("utf-8", errors="replace")
    cut_times = [float(m.group(1)) for m in re.finditer(r"lavfi\.scd\.time:\s*([0-9.]+)", stderr)]
    # Measure actual clip duration
    dur_m = re.search(r"time=(\d+):(\d+):([0-9.]+)", stderr)
    dur = max_sec
    if dur_m:
        dur = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3))
    dur = max(dur, 1.0)
    cuts_per_min = round(len(cut_times) / dur * 60.0, 1)
    avg_shot_sec = round(dur / max(len(cut_times) + 1, 1), 2)
    first_3s_cuts = sum(1 for t in cut_times if t <= 3.0)

    # Generate 12-frame contact sheet (every 1s for first 12s) to study opening visual hook!
    ffmpeg([
        "-i", str(clip), "-t", "12",
        "-vf", "fps=1,scale=320:-1,tile=4x3",
        "-frames:v", "1", "-q:v", "3", str(sheet),
    ])

    return {
        "ok": True,
        "measured_sec": round(dur, 1),
        "total_cuts": len(cut_times),
        "cuts_per_min": cuts_per_min,
        "avg_shot_sec": avg_shot_sec,
        "first_3s_cuts": first_3s_cuts,
        "sheet": str(sheet) if sheet.exists() else "",
    }


def analyze_title_patterns(videos: list[dict]) -> dict:
    total = max(len(videos), 1)
    patterns = {
        "question_hook": sum(1 for v in videos if re.search(r"[?？]|為什麼|為何|怎麼|到底", v["title"])),
        "exclamation_emotion": sum(1 for v in videos if re.search(r"[!！]", v["title"])),
        "number_or_rank": sum(1 for v in videos if re.search(r"\d+", v["title"])),
        "superlative_or_contrast": sum(1 for v in videos if re.search(r"最|神|瘋|爆|竟然|居然|史上|破防|無語|狂|絕", v["title"])),
        "player_or_team_anchor": sum(1 for v in videos if re.search(r"(?i)faker|t1|lck|zeus|chovy|keria|oner|gumayusi|dk|gen|hle|blg|lpl", v["title"])),
    }
    return {k: {"count": c, "pct": round(c / total * 100, 1)} for k, c in patterns.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=int, default=4, help="實測剪輯節奏的標竿影片數量")
    args = ap.parse_args()

    ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
    buckets = {}
    all_vids = []
    for name, q in SEARCH_BUCKETS:
        vids = search_bucket(q)
        buckets[name] = vids
        all_vids.extend(vids)
        print(f"[{name}] 找到 {len(vids)} 支，最高觀看：{vids[0]['views']:,}" if vids else f"[{name}] 0 支")

    # Pick top 1 distinct high-view video from each bucket for actual ffmpeg cut-rhythm & hook-sheet measurement
    measured = []
    seen = set()
    for name, vids in buckets.items():
        for v in vids:
            if v["id"] not in seen and v["views"] >= 5000 and 0 < v["duration"] <= 1200:
                seen.add(v["id"])
                print(f"  [實測剪輯節奏] {name} -> {v['id']} ({v['views']:,} views): {v['title'][:45]}")
                m = measure_cut_rhythm(v["id"], v["url"], max_sec=30)
                if m.get("ok"):
                    measured.append({**v, "bucket": name, "craft": m})
                    break
        if len(measured) >= args.samples:
            break

    title_stats = analyze_title_patterns(all_vids)
    avg_shot_all = round(statistics.mean(x["craft"]["avg_shot_sec"] for x in measured), 2) if measured else 0.0
    avg_cpm_all = round(statistics.mean(x["craft"]["cuts_per_min"] for x in measured), 1) if measured else 0.0

    craft_rules = {
        "updated_at": TODAY,
        "total_videos_scanned": len(all_vids),
        "measured_benchmarks": len(measured),
        "title_pattern_rates": title_stats,
        "pacing_benchmarks": {
            "avg_shot_seconds_first_30s": avg_shot_all,
            "avg_cuts_per_minute": avg_cpm_all,
            "per_video": [
                {
                    "bucket": x["bucket"],
                    "id": x["id"],
                    "channel": x["channel"],
                    "views": x["views"],
                    "title": x["title"],
                    "avg_shot_sec": x["craft"]["avg_shot_sec"],
                    "cuts_per_min": x["craft"]["cuts_per_min"],
                    "first_3s_cuts": x["craft"]["first_3s_cuts"],
                    "sheet": x["craft"]["sheet"],
                }
                for x in measured
            ],
        },
        "actionable_editing_upgrades": [
            "前 3 秒必須出現至少 1 次明確視覺切換或動態強調（推近/大字/反差畫面），嚴禁靜態待機。",
            "數據卡停留時間建議控制在 8–12 秒內，或中間穿插 2–4 秒實戰／選手特寫鏡頭打破靜態疲勞（避免單張卡片連停 25 秒以上）。",
            "長片採用「懸念提問開場 → 視覺化圖表/反差畫面 → 選手金句或實戰高光佐證 → 結尾二選一投票」四拍節奏。",
            "Shorts 兩極化策略：25–30 秒純笑點／神操作片段（高重播率）＋ 46–55 秒高資訊量反差揭密（高完播＋留言論戰）。",
        ],
    }

    rules_path = ANALYTICS_DIR / "competitor_craft_rules.json"
    write_json(rules_path, craft_rules)

    # Generate human-readable craft study markdown
    md_lines = [
        f"# YouTube 標竿創作者影片技術學習報告（{TODAY}）",
        "",
        f"- **掃描標竿影片數**：{len(all_vids)} 支（跨 4 大賽道：中文深度說書長片、爆款 LoL Shorts、中文 LoL 短片、電競規則／轉會深度解析）",
        f"- **實測前 30 秒剪輯節奏樣本**：{len(measured)} 支（平均每 **{avg_shot_all} 秒** 切 1 鏡｜每分鐘 **{avg_cpm_all} 刀**）",
        "",
        "## 一、標竿爆款剪輯節奏實測（ffmpeg 場景偵測）",
        "",
        "| 賽道 | 頻道 | 觀看數 | 平均單鏡秒數 | 每分鐘切鏡數 | 前 3 秒切鏡 | 片名 |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for x in measured:
        c = x["craft"]
        md_lines.append(
            f"| {x['bucket']} | {x['channel']} | {x['views']:,} | {c['avg_shot_sec']}s | {c['cuts_per_min']} | {c['first_3s_cuts']} | {x['title'][:38]} |"
        )
    md_lines += [
        "",
        "## 二、高流量標題特徵分布",
        "",
    ]
    for k, v in title_stats.items():
        md_lines.append(f"- `{k}`：{v['count']} 支（**{v['pct']}%**）")
    md_lines += [
        "",
        "## 三、可直接套用到「熊博士」下一批影片的 4 項剪輯技術升級",
        "",
    ]
    for idx, tip in enumerate(craft_rules["actionable_editing_upgrades"], 1):
        md_lines.append(f"{idx}. {tip}")
    md_lines += [
        "",
        "## 四、標竿前 12 秒視覺鉤子截圖（供視覺拆解）",
        "",
    ]
    for x in measured:
        if x["craft"].get("sheet"):
            md_lines.append(f"- **{x['bucket']}（{x['channel']}，{x['views']:,} 觀看）**：`{x['craft']['sheet']}`")

    md_path = ANALYTICS_DIR / f"competitor_craft_study_{TODAY}.md"
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"[DONE] Rules: {rules_path}")
    print(f"[DONE] Study: {md_path}")


if __name__ == "__main__":
    main()
