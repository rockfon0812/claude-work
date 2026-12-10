"""學習迴圈：把「做了什麼」和「結果如何」記下來，定期統計，回頭調整選材與剪法。

用法：
  python tools/learn.py feedback "<成品資料夾名的一部分>" good|ok|bad ["意見"]     使用者看片後的評價
  python tools/learn.py score    "<成品資料夾名的一部分>" <0-16> ["備註"]           導演的評分
  python tools/learn.py track                                                      抓自己頻道已上傳短片的觀看數（config: my_channels）
  python tools/learn.py report                                                     產生 docs/learning.md 並更新學到的關鍵字／頻道／權重

資料都在 data/learning/：
  produced.jsonl     make_short.py 每剪一支自動記一筆（模式、片段數、節奏、配樂、手法、來源…）
  feedback.jsonl     使用者評價與導演評分
  performance.jsonl  上傳後的觀看數快照（track）
  reference.jsonl    別人的 Shorts（reference.py 蒐集）
  keywords_<類別>.json  學到的搜尋關鍵字與 proven 頻道（find_videos.py 會讀）
  weights.json       find_videos.py 的評分權重（自己的成效資料滿 30 支才會自動調整）

這是統計式的學習，不是神經網路：資料量小的時候，硬套複雜模型只會學到雜訊。報告裡每個結論都附樣本數。
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from common import DATA, ROOT, TODAY, load_config, read_json, write_json, ytdlp_json

LEARN = DATA / "learning"
MIN_OWN = 30  # 自己的成效資料至少要這麼多支才調整選材權重
STOP = {"shorts", "short", "fyp", "foryou", "viral", "trending", "funny", "tiktok", "youtube", "youtubeshorts",
        "shortvideo", "reels", "video", "viralvideo", "shortsfeed", "熱門", "推薦"}


def read_jsonl(name: str) -> list[dict]:
    p = LEARN / name
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def append_jsonl(name: str, row: dict) -> None:
    LEARN.mkdir(parents=True, exist_ok=True)
    with (LEARN / name).open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def find_produced(key: str) -> dict:
    rows = [r for r in read_jsonl("produced.jsonl") if key in r["name"] or key in r.get("file", "")]
    if not rows:
        raise SystemExit(f"produced.jsonl 裡找不到名稱含「{key}」的成品（只有 2026-11-15 之後剪的才有紀錄）")
    return rows[-1]  # 同一支重剪多次時取最後一次


# ---------- 紀錄 ----------

def cmd_feedback(args) -> None:
    p = find_produced(args.key)
    append_jsonl("feedback.jsonl", {"when": datetime.now().isoformat(timespec="seconds"), "who": "user",
                                    "file": p["file"], "name": p["name"], "style": p["style"],
                                    "verdict": args.verdict, "comment": args.comment or ""})
    print(f"已記錄：{p['name']} → {args.verdict}")


def cmd_score(args) -> None:
    p = find_produced(args.key)
    append_jsonl("feedback.jsonl", {"when": datetime.now().isoformat(timespec="seconds"), "who": "director",
                                    "file": p["file"], "name": p["name"], "style": p["style"],
                                    "score": args.score, "comment": args.comment or ""})
    print(f"已記錄：{p['name']} → 導演 {args.score}/16")


def norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", (s or "").lower().replace("#shorts", ""))


def cmd_track(_args) -> None:
    cfg = load_config()
    chans = cfg.get("my_channels") or []
    if not chans:
        raise SystemExit('還沒設定自己的頻道：在 config.json 加上 "my_channels": ["https://www.youtube.com/@你的頻道"]，'
                         "上傳後再跑一次。只讀公開的觀看數，不需要登入。")
    produced = read_jsonl("produced.jsonl")
    n = 0
    for ch in chans:
        info = ytdlp_json(ch.rstrip("/") + "/shorts", ["--flat-playlist", "--playlist-end", "200"])
        for e in (info or {}).get("entries") or []:
            t = norm(e.get("title"))
            if not t:
                continue
            match = next((p for p in reversed(produced)
                          if norm(p.get("yt_title") or p["title"]) and
                          (norm(p.get("yt_title") or p["title"]) in t or t in norm(p.get("yt_title") or p["title"]))), None)
            append_jsonl("performance.jsonl", {"snapshot": TODAY, "video_id": e.get("id"), "title": e.get("title"),
                                               "views": int(e.get("view_count") or 0),
                                               "file": match["file"] if match else None})
            n += 1
    print(f"已記錄 {n} 支上傳影片的觀看數快照。對得上成品的才會進入分析。")


# ---------- 統計工具 ----------

def med(v: list) -> str:
    return f"{int(statistics.median(v)):,}" if v else "—"


def spearman(x: list[float], y: list[float]) -> float:
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for pos, i in enumerate(order):
            r[i] = pos
        return r
    rx, ry = rank(x), rank(y)
    mx, my = statistics.mean(rx), statistics.mean(ry)
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / den if den else 0.0


def ridge(X: list[list[float]], y: list[float], lam: float = 1.0) -> list[float]:
    """最小平方法加一點正則化（純 Python 解聯立方程），回傳係數（第一個是截距）。"""
    A = [[1.0] + r for r in X]
    k = len(A[0])
    M = [[sum(a[i] * a[j] for a in A) + (lam if i == j and i else 0.0) for j in range(k)] for i in range(k)]
    b = [sum(a[i] * t for a, t in zip(A, y)) for i in range(k)]
    for i in range(k):
        piv = max(range(i, k), key=lambda r: abs(M[r][i]))
        M[i], M[piv], b[i], b[piv] = M[piv], M[i], b[piv], b[i]
        if abs(M[i][i]) < 1e-12:
            continue
        for r in range(i + 1, k):
            f = M[r][i] / M[i][i]
            b[r] -= f * b[i]
            M[r] = [u - f * w for u, w in zip(M[r], M[i])]
    w = [0.0] * k
    for i in range(k - 1, -1, -1):
        w[i] = (b[i] - sum(M[i][j] * w[j] for j in range(i + 1, k))) / M[i][i] if abs(M[i][i]) > 1e-12 else 0.0
    return w


FEATURES = ["長度≤20秒", "長度21–40秒", "標題字數", "標題有問號", "標題有數字", "標題有【】", "標題 # 數", "頻道訂閱數(log)"]


def feats(r: dict) -> list[float]:
    t = r["title"]
    return [1.0 if r["duration"] <= 20 else 0.0, 1.0 if 20 < r["duration"] <= 40 else 0.0,
            float(len(re.sub(r"#\S+", "", t).strip())), 1.0 if re.search(r"[?？]", t) else 0.0,
            1.0 if re.search(r"\d", t) else 0.0, 1.0 if re.search(r"[【\[]", t) else 0.0,
            float(len(re.findall(r"#", t))), math.log10(max(r.get("subscribers") or 0, 100))]


def standardize(X: list[list[float]]):
    cols = list(zip(*X))
    mu = [statistics.mean(c) for c in cols]
    sd = [statistics.pstdev(c) or 1.0 for c in cols]
    return [[(v - m) / s for v, m, s in zip(r, mu, sd)] for r in X]


# ---------- 報告 ----------

def reference_section(cat: str, rows: list[dict], L: list[str], cfg: dict) -> dict:
    """分析別人的 Shorts；回傳學到的關鍵字。"""
    latest: dict[str, dict] = {}
    first: dict[str, dict] = {}
    for r in rows:
        first.setdefault(r["id"], r)
        latest[r["id"]] = r
    data = [r for r in latest.values() if r["views"] > 0]
    L += [f"### {cfg['categories'][cat]['name']}（{cat}）", ""]
    if len(data) < 20:
        L += [f"樣本只有 {len(data)} 支，不足 20 支，不做分析。先跑 `tools/reference.py {cat}`。", ""]
        return {}
    y = [math.log10(r["views_per_day"] + 1) for r in data]
    L += [f"樣本 {len(data)} 支（隨機抽樣，紅與不紅都有）；每日觀看中位數 {med([r['views_per_day'] for r in data])}，"
          f"前 25% 門檻 {int(statistics.quantiles([r['views_per_day'] for r in data], n=4)[2]):,}。", ""]

    grown = [(latest[i]["views"] - first[i]["views"], (datetime.strptime(latest[i]["snapshot"], "%Y-%m-%d")
              - datetime.strptime(first[i]["snapshot"], "%Y-%m-%d")).days) for i in latest
             if latest[i]["snapshot"] != first[i]["snapshot"]]
    if grown:
        L += [f"有 {len(grown)} 支被抓過兩次以上，可算實際成長（下次報告起會用成長量取代累計量）。", ""]

    L += ["| 長度 | 支數 | 每日觀看中位數 |", "|---|---:|---:|"]
    for name, lo, hi in (("≤20 秒", 0, 20), ("21–40 秒", 21, 40), ("41–60 秒", 41, 60), ("61 秒以上", 61, 999)):
        g = [r["views_per_day"] for r in data if lo <= r["duration"] <= hi]
        if g:
            L.append(f"| {name} | {len(g)} | {med(g)} |")
    L += ["", "| 標題特徵 | 有：支數／中位數 | 沒有：支數／中位數 |", "|---|---:|---:|"]
    for name, test in (("問句（？）", lambda t: bool(re.search(r"[?？]", t))), ("含數字", lambda t: bool(re.search(r"\d", t))),
                       ("【】開頭標記", lambda t: bool(re.search(r"[【\[]", t))), ("含 # 標籤", lambda t: "#" in t)):
        a = [r["views_per_day"] for r in data if test(r["title"])]
        b = [r["views_per_day"] for r in data if not test(r["title"])]
        L.append(f"| {name} | {len(a)}／{med(a)} | {len(b)}／{med(b)} |")

    # 迴歸：這些特徵合起來能解釋多少？用沒參與訓練的 25% 檢驗
    X = standardize([feats(r) for r in data])
    idx = list(range(len(data)))
    random.Random(7).shuffle(idx)
    cut = int(len(idx) * 0.75)
    tr, te = idx[:cut], idx[cut:]
    w = ridge([X[i] for i in tr], [y[i] for i in tr])
    pred = [w[0] + sum(a * b for a, b in zip(w[1:], X[i])) for i in te]
    ybar = statistics.mean(y[i] for i in tr)
    ss_res = sum((y[i] - p) ** 2 for i, p in zip(te, pred))
    ss_tot = sum((y[i] - ybar) ** 2 for i in te) or 1.0
    r2 = 1 - ss_res / ss_tot
    if r2 < 0.1:
        verdict = "幾乎預測不了：這些表面特徵（長度、標題寫法、頻道大小）解釋不了成效，下表的係數不要當成規則。"
    elif r2 < 0.4:
        verdict = "只能解釋一小部分；下表只看方向，而且要注意是不是被「頻道訂閱數」一項撐起來的。"
    else:
        verdict = "解釋力中等；但若主要來自「頻道訂閱數」，代表的是大頻道本來就有人看，不是剪法造成的。"
    L += ["", f"**預測模型**（線性迴歸，預測每日觀看數的對數；{len(tr)} 支訓練、{len(te)} 支檢驗）：檢驗集 R² = {r2:.2f}。{verdict}", "",
          "| 特徵（標準化後） | 係數 | 方向 |", "|---|---:|---|"]
    for name, c in sorted(zip(FEATURES, w[1:]), key=lambda x: -abs(x[1])):
        L.append(f"| {name} | {c:+.2f} | {'越高越多觀看' if c > 0 else '越高越少觀看'} |")

    # 學關鍵字：高表現（前 25%）影片比全體更常出現的標籤
    q3 = statistics.quantiles([r["views_per_day"] for r in data], n=4)[2]
    top = [r for r in data if r["views_per_day"] >= q3]
    all_c, top_c = Counter(), Counter()
    for r in data:
        tags = {t.strip().lower() for t in r.get("tags") or [] if t.strip()}
        all_c.update(tags)
        if r in top:
            top_c.update(tags)
    lifts = []
    for t, n in top_c.items():
        if n >= 3 and t not in STOP and len(t) >= 2 and not t.isdigit():
            lift = (n / len(top)) / (all_c[t] / len(data))
            if lift >= 1.3:
                lifts.append((lift, n, t))
    lifts.sort(reverse=True)
    L += ["", "**高表現影片特別常用的標籤**（前 25% 的出現率 ÷ 全體出現率 ≥ 1.3，且至少 3 支）："]
    L += [("、".join(f"{t}（×{lift:.1f}，{n} 支）" for lift, n, t in lifts[:10]) or "沒有達到門檻的標籤。"), ""]
    return {"keywords": [t for _, _, t in lifts[:5]]}


def own_section(L: list[str]) -> dict[str, list[dict]]:
    produced = read_jsonl("produced.jsonl")
    fb = read_jsonl("feedback.jsonl")
    perf = read_jsonl("performance.jsonl")
    latest_prod = {p["file"]: p for p in produced}
    verdict = {f["file"]: f for f in fb if f["who"] == "user"}
    dscore = {f["file"]: f for f in fb if f["who"] == "director"}
    views = {p["file"]: p for p in perf if p.get("file")}
    L += ["## 二、我們自己的成品", "",
          f"已記錄 {len(latest_prod)} 支成品（含重剪 {len(produced)} 次）、使用者評價 {len(verdict)} 支、"
          f"導演評分 {len(dscore)} 支、上傳後有觀看數 {len(views)} 支。", ""]
    if verdict:
        L += ["| 特徵 | 值 | good | ok | bad |", "|---|---|---:|---:|---:|"]
        for feat in ("style", "mode", "layout", "bgm"):
            tally = defaultdict(Counter)
            for f, v in verdict.items():
                if f in latest_prod:
                    tally[str(latest_prod[f].get(feat))][v["verdict"]] += 1
            for val, c in sorted(tally.items()):
                L.append(f"| {feat} | {val} | {c['good']} | {c['ok']} | {c['bad']} |")
        L.append("")
        bad = [v for v in verdict.values() if v["verdict"] == "bad" and v["comment"]]
        if bad:
            L += ["使用者退回的原因：", *[f"- {v['name']}：{v['comment']}" for v in bad[-10:]], ""]
    else:
        L += ['還沒有使用者評價。看完片後用 `tools/learn.py feedback "<資料夾名>" good|ok|bad "意見"` 記下來，'
              "這是目前最重要的學習訊號。", ""]
    if views:
        L += ["| 成品 | 類別 | 模式 | 觀看數 |", "|---|---|---|---:|"]
        for f, p in sorted(views.items(), key=lambda x: -x[1]["views"])[:15]:
            lp = latest_prod.get(f, {})
            L.append(f"| {lp.get('name', p['title'])} | {lp.get('style')} | {lp.get('mode')} | {p['views']:,} |")
        L.append("")
    # proven 頻道：使用者說 good，或導演給 14 分以上的來源（頻道網址從候選清單查）
    chan = {}
    for p in sorted((DATA / "candidates").glob("*.json")):
        for c in read_json(p, []):
            if c.get("channel_url"):
                chan[c["url"]] = c["channel_url"]
    proven = defaultdict(list)
    for f, lp in latest_prod.items():
        good = verdict.get(f, {}).get("verdict") == "good" or (dscore.get(f, {}).get("score") or 0) >= 14
        if good and lp.get("style") and chan.get(lp.get("url")):
            proven[lp["style"]].append({"channel": lp.get("credit"), "channel_url": chan[lp["url"]]})
    return {"proven": proven, "views": views, "latest_prod": latest_prod}


def weights_section(L: list[str], own: dict) -> None:
    L += ["## 三、選材評分權重", ""]
    views, prod = own["views"], own["latest_prod"]
    sig = {}
    for p in sorted((DATA / "candidates").glob("*.json")):
        for c in read_json(p, []):
            if c.get("signals"):
                sig[c["url"]] = c["signals"]
    pairs = [(sig[prod[f]["url"]], math.log10(v["views"] + 1)) for f, v in views.items()
             if f in prod and prod[f].get("url") in sig]
    cur = read_json(LEARN / "weights.json", {})
    if len(pairs) < MIN_OWN:
        L += [f"自己上傳且對得上選材訊號的影片只有 {len(pairs)} 支，未達 {MIN_OWN} 支，**不調整權重**（維持預設）。",
              "原因：樣本太少時算出來的相關性多半是巧合，照著調反而會學壞。", ""]
        return
    new = {}
    L += ["| 訊號 | 與上傳後觀看數的等級相關 | 新權重 |", "|---|---:|---:|"]
    for k in ("velocity", "outlier", "subs_track", "chapters", "heatmap", "proven"):
        rho = spearman([s.get(k, 0.0) for s, _ in pairs], [y for _, y in pairs])
        new[k] = round(max(0.1, 1.0 + 2.0 * rho), 2)  # 相關越高權重越大；不讓任何訊號歸零
        L.append(f"| {k} | {rho:+.2f} | {new[k]} |")
    write_json(LEARN / "weights.json", {"updated": TODAY, "n": len(pairs), "weights": new, "previous": cur.get("weights")})
    L += ["", f"已依 {len(pairs)} 支影片更新 `data/learning/weights.json`。", ""]


def cmd_report(_args) -> None:
    cfg = load_config()
    ref = read_jsonl("reference.jsonl")
    L = [f"# 學習報告（{TODAY}）", "",
         "由 `tools/learn.py report` 產生。導演每輪審片前讀這份，並把有樣本支持的結論寫進 `docs/playbook.md`。", "",
         "## 一、別人的 Shorts 教我們什麼", ""]
    learned: dict[str, dict] = {}
    for cat in cfg["categories"]:
        learned[cat] = reference_section(cat, [r for r in ref if r["category"] == cat], L, cfg)
    own = own_section(L)
    weights_section(L, own)
    for cat in cfg["categories"]:
        path = LEARN / f"keywords_{cat}.json"
        old = read_json(path, {})
        chans = {c["channel_url"]: c for c in (old.get("proven_channels") or []) + own["proven"].get(cat, [])}
        # 學到的關鍵字只寫進 suggested；要導演看過、搬到 keywords 才會被 find_videos.py 使用
        write_json(path, {"updated": TODAY, "keywords": old.get("keywords", []),
                          "suggested_keywords": learned[cat].get("keywords", old.get("suggested_keywords", [])),
                          "proven_channels": list(chans.values())})
    L += ["## 四、這次更新了什麼", "",
          "- `data/learning/keywords_<類別>.json`：",
          "  - `proven_channels`（使用者說 good 或導演 14 分以上的來源頻道）：`find_videos.py` 會自動追蹤它們的新片。",
          "  - `suggested_keywords`（高表現影片常用的標籤）：**不會自動使用**。導演判斷合用、符合該類別方向的，"
          "手動搬到同檔的 `keywords` 才生效；雜訊（平台通用標籤、不相干題材）不要搬。", ""]
    out = ROOT / "docs" / "learning.md"
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"報告：{out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("feedback")
    f.add_argument("key")
    f.add_argument("verdict", choices=["good", "ok", "bad"])
    f.add_argument("comment", nargs="?")
    f.set_defaults(fn=cmd_feedback)
    s = sub.add_parser("score")
    s.add_argument("key")
    s.add_argument("score", type=int)
    s.add_argument("comment", nargs="?")
    s.set_defaults(fn=cmd_score)
    sub.add_parser("track").set_defaults(fn=cmd_track)
    sub.add_parser("report").set_defaults(fn=cmd_report)
    args = ap.parse_args()
    for st in (sys.stdout, sys.stderr):
        try:
            st.reconfigure(encoding="utf-8")
        except Exception:
            pass
    args.fn(args)


if __name__ == "__main__":
    main()
