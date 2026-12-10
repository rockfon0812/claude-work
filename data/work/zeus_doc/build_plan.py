"""Zeus 紀錄片：由分鏡定義產生長片 plan（data/plans/2026-11-27_zeus-doc-long.json）與四欄腳本（data/work/zeus_doc/腳本.md）。

用法（專案根目錄）： .venv\\Scripts\\python.exe data\\work\\zeus_doc\\build_plan.py [--no-tts]
- 旁白長度用 edge-tts 實測（快取在 data/work/zeus_doc/tts_len.json），片段長度依旁白自動分配。
- 熊博士動畫的長度是估計值（旁白＋前後留白）；Antigravity 算完 data/anim/zeus_doc_*_16x9.mp4 後，
  make_short 會以實際檔長為準（end 寫得比估計多 1 秒，超出的部分自動截掉）。
- 不渲染、不下載影片。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from shots import CHAPTERS, PLAN_HEAD, FACTS, HEADER_MD, FOOTER_MD  # noqa: E402

VOICE, RATE = PLAN_HEAD["voice"], PLAN_HEAD["rate"]
CACHE = Path(__file__).resolve().parent / "tts_len.json"
PAD = 0.8          # 每句旁白後留白（秒）


def tts_len(text: str, cache: dict, use_tts: bool) -> float:
    key = f"{VOICE}|{RATE}|{text}"
    if key in cache:
        return cache[key]
    if not use_tts:
        return len(text) / 5.3
    from make_short import probe, tts
    tmp = ROOT / "data" / "work" / "zeus_doc" / "_tts.mp3"
    words = tts(text, tmp, VOICE, RATE)
    d = probe(tmp)["duration"]
    if words:
        d = min(d, words[-1][1] + 0.15)
    tmp.unlink(missing_ok=True)
    cache[key] = round(d, 2)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    return cache[key]


def fmt(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def main() -> None:
    use_tts = "--no-tts" not in sys.argv
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    segs, rows, subs, warn = [], [], [], []
    t = 0.0
    chap_times = []
    for ch in CHAPTERS:
        chap_times.append((ch["name"], t, ch["target"]))
        ch_start = t
        for g in ch["groups"]:
            shots = g["shots"]
            for s in shots:   # 熊博士動畫：長度＝前留白＋旁白實測＋後留白（算圖後以實際檔長為準）
                if "_bear" in s:
                    s["_len"] = round(0.3 + tts_len(s.pop("_bear"), cache, use_tts) + 0.7, 2)
                    s["end"] = round(s["_len"] + 1.0, 2)
            say = g.get("say", "")
            fixed = sum(s["_len"] for s in shots if "_len" in s)
            weights = sum(s.get("_w", 1) for s in shots if "_len" not in s)
            if say:
                d = tts_len(say, cache, use_tts)
                total = max(d + PAD + g.get("extra", 0), fixed + 0.5 * weights)
            else:
                d, total = 0.0, fixed
            free = max(total - fixed, 0)
            g_start = t
            for k, s in enumerate(shots):
                s = dict(s)
                ln = s.pop("_len", None)
                w = s.pop("_w", 1)
                mx = s.pop("_max", None)
                if ln is None:
                    ln = free * w / weights if weights else 0
                ln = round(ln, 2)
                if "image" in s:
                    s["seconds"] = ln
                elif s.get("url", "").startswith("data/anim/"):
                    pass   # end 已在上面設好（估計長度＋1 秒，make_short 以實際檔長截）
                else:
                    st = float(s["start"])
                    s["end"] = round(st + ln, 2)
                    if mx is not None and s["end"] > mx + 0.01:
                        warn.append(f"{s.get('_id')} 片段超出可用範圍：{s['end']} > {mx}")
                if k == 0 and say:
                    s["say"] = say
                cue = s.pop("_cue", "")
                sid = s.pop("_id", "")
                if not sid:
                    if "image" in s:
                        sid = f"卡 {Path(s['image']).name}"
                    elif s.get("url", "").startswith("data/anim/"):
                        sid = f"熊博士 {Path(s['url']).name}"
                    else:
                        sid = f"{s['url'][-11:]} {float(s['start']):g}–{float(s['end']):g} 秒"
                    lay = []
                    if s.get("zoom"):
                        lay.append(f"zoom {s['zoom']}")
                    if s.get("fx"):
                        lay.append({"zoomin": "推近", "zoomout": "拉遠"}.get(s["fx"], s["fx"]))
                    if s.get("mute"):
                        lay.append("靜音")
                    if lay:
                        sid += "（" + "、".join(lay) + "）"
                s_view = s.pop("_view", s.get("note", ""))
                segs.append(s)
                rows.append({"t0": t, "t1": t + ln, "say": say if k == 0 else "", "sid": sid,
                             "view": s_view, "cue": cue, "fact": g.get("fact", "") if k == 0 else "",
                             "orig": s.pop("_orig", ""), "cont": "（接上句）" if (say and k > 0) else ""})
                t += ln
            for sb in g.get("subs", []):
                subs.append(sb)
            if say and d + 0.2 > total:
                warn.append(f"旁白放不下：{say[:16]}…")
        if ch.get("target"):
            dev = (t - ch_start) - ch["target"]
            if abs(dev) > 4:
                warn.append(f"章節「{ch['name']}」{t - ch_start:.1f}s，目標 {ch['target']}s（差 {dev:+.1f}）")
    # 原片字幕的歸屬檢查（make_short 依原片秒數找第一個涵蓋它的片段，不看網址）
    for s0, e0, txt in subs:
        hit = [s for s in segs if "image" not in s and float(s["start"]) <= s0 < float(s["end"])]
        if not hit:
            warn.append(f"字幕找不到片段：{s0} {txt}")
        elif len({h.get('url') for h in hit}) > 1 or (hit and e0 > float(hit[0]["end"]) + 0.05):
            warn.append(f"字幕歸屬可能錯：{s0}–{e0} {txt}（{[h.get('url', '')[-11:] for h in hit]}）")
    item = dict(PLAN_HEAD)
    item["segments"] = segs
    item["subs"] = subs
    item["facts"] = FACTS
    out = ROOT / "data" / "plans" / "2026-11-27_zeus-doc-long.json"
    out.write_text(json.dumps([item], ensure_ascii=False, indent=1), encoding="utf-8")
    # 腳本
    md = ["## 分鏡表", "",
          "由 `data/work/zeus_doc/build_plan.py` 從分鏡定義 `shots.py` 產生，和 plan 同一份來源；時間是成品時間（熊博士動畫為估計值，算圖後以實際長度為準）。",
          "旁白聲線 zh-CN-YunxiNeural（使用者 11-28 選定：熊博士全頻道統一聲）、語速 " + RATE + "；每句後的 [F..] 是 fact id（plan `facts`）。", ""]
    md.append(f"**總長 {fmt(t)}（{t:.1f} 秒）**　章節：" + "；".join(
        f"{n} {fmt(a)}" for n, a, _ in chap_times))
    md.append("")
    ci = 0
    for n, a, tg in chap_times:
        pass
    cur = None
    starts = {round(a, 2): (n, tg) for n, a, tg in chap_times}
    chars = 0
    for r in rows:
        key = round(r["t0"], 2)
        if key in starts and starts[key][0] != cur:
            cur = starts[key][0]
            nxt = [a for n2, a, _ in chap_times if a > r["t0"] + 0.01]
            end = nxt[0] if nxt else t
            md += ["", f"### {cur}（{fmt(r['t0'])}–{fmt(end)}，{end - r['t0']:.0f} 秒；方案書 {starts[key][1]} 秒）", "",
                   "| 時間軸 | 口播逐字稿 | 畫面素材與運鏡指令 | 字卡／特效與音效提示 |", "|---|---|---|---|"]
        say = r["say"]
        chars += len(say)
        say_cell = (say + (f" {r['fact']}" if r["fact"] else "")) if say else (r["orig"] or r.get("cont") or "（無旁白）")
        md.append(f"| {fmt(r['t0'])}–{fmt(r['t1'])} | {say_cell} | {r['sid']}：{r['view']} | {r['cue']} |")
    md += ["", f"旁白字數（plan 的 say，不含原聲字幕與熊博士動畫口白）：{chars} 字。", ""]
    (ROOT / "data" / "work" / "zeus_doc" / "腳本.md").write_text(HEADER_MD + "\n".join(md) + FOOTER_MD, encoding="utf-8")
    print(f"總長 {t:.1f}s（{fmt(t)}），片段 {len(segs)}，旁白 {chars} 字")
    for n, a, tg in chap_times:
        print(f"  {fmt(a)} {n}（目標 {tg}s）")
    for w in warn:
        print("  ! " + w)


if __name__ == "__main__":
    main()
