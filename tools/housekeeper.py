"""檔案與空間管理引擎（shorts-housekeeper 專用工具）。

用法：
  python tools/housekeeper.py [--dry-run] [--keep-days 0]

功能（每天早上開工前執行，清掉昨天以前的多餘暫存與素材大檔，節省硬碟空間）：
  1. 清理 data/cache/（已下載的原始 YouTube 影片與切段快取，最佔空間）。
  2. 清理 data/peek/（看片用暫存截圖與抓檔）。
  3. 清理 data/work/（TTS 與 ffmpeg 中繼暫存目錄）。
  4. 清理 data/analytics/competitor_sheets/*.mp4（保留極小的 hook_sheet.jpg，刪除大檔 mp4）。
  5. 清理 output/ 下殘留的 *_tmp.mp4、*.part、*.ytdl 暫存檔。
  6. 嚴格保護清單（絕不刪除）：
     - output/ 下所有成片（short.mp4、long.mp4）、封面圖（*.jpg）、上架包（*.md）
     - assets/（片尾、配樂、發音詞典、試聽檔）
     - docs/、data/analytics/*.json/*.md、data/plans/、data/briefs/
  7. 自動記錄本次釋放空間明細至 docs/housekeeper_log.md。
"""
from __future__ import annotations

import argparse
import shutil
import time
from datetime import datetime
from pathlib import Path

from common import DATA, OUTPUT, ROOT

LOG_PATH = ROOT / "docs" / "housekeeper_log.md"


def dir_size(p: Path) -> int:
    if not p.exists():
        return 0
    if p.is_file():
        return p.stat().st_size
    total = 0
    for f in p.rglob("*"):
        if f.is_file():
            try:
                total += f.stat().st_size
            except OSError:
                pass
    return total


def fmt_mb(b: int) -> str:
    if b >= 1024 ** 3:
        return f"{b / (1024 ** 3):.2f} GB"
    return f"{b / (1024 ** 2):.1f} MB"


def is_older_than(p: Path, cutoff_ts: float) -> bool:
    try:
        return p.stat().st_mtime < cutoff_ts
    except OSError:
        return False


def clean_dir_contents(target: Path, cutoff_ts: float, dry_run: bool, pattern: str | None = None) -> tuple[int, int]:
    """刪除 target 內符合時間條件（mtime < cutoff_ts）的檔案／子資料夾，回傳 (刪除數, 釋放位元組)。"""
    if not target.exists():
        return 0, 0
    count, freed = 0, 0
    items = list(target.glob(pattern)) if pattern else list(target.iterdir())
    for item in items:
        if not is_older_than(item, cutoff_ts):
            continue
        sz = dir_size(item)
        if not dry_run:
            try:
                if item.is_dir():
                    shutil.rmtree(item, ignore_errors=True)
                else:
                    item.unlink(missing_ok=True)
            except OSError:
                continue
        count += 1
        freed += sz
    return count, freed


def main() -> None:
    ap = argparse.ArgumentParser(description="每天早上開工前清理昨日以前的多餘暫存與原始素材快取")
    ap.add_argument("--dry-run", action="store_true", help="只試算可釋放空間，不實際刪除")
    ap.add_argument("--keep-days", type=float, default=0.0,
                    help="保留幾天內的快取（預設 0＝清理今日 00:00 之前的所有昨日以前暫存）")
    args = ap.parse_args()

    now = datetime.now()
    if args.keep_days <= 0:
        # 預設基準：今天凌晨 00:00:00（清掉「昨天及更早」所有多餘檔案，保留今天剛產生的）
        today_midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        cutoff_ts = today_midnight.timestamp()
        cutoff_label = today_midnight.strftime("%Y-%m-%d 00:00")
    else:
        cutoff_ts = time.time() - args.keep_days * 86400
        cutoff_label = datetime.fromtimestamp(cutoff_ts).strftime("%Y-%m-%d %H:%M")

    targets = [
        ("data/cache（原始影片與切段快取）", DATA / "cache", None),
        ("data/peek（看片暫存與截圖）", DATA / "peek", None),
        ("data/work（剪輯與配音中繼暫存）", DATA / "work", None),
        ("data/analytics/competitor_sheets/*.mp4（競品分析大檔）", DATA / "analytics" / "competitor_sheets", "*.mp4"),
    ]

    total_files, total_freed = 0, 0
    report_lines = []
    mode_tag = "DRY-RUN 試算" if args.dry_run else "實際清理完成"
    print(f"[shorts-housekeeper] 模式：{mode_tag}｜清理基準：早於 {cutoff_label}")

    for label, path, pat in targets:
        c, f = clean_dir_contents(path, cutoff_ts, args.dry_run, pat)
        total_files += c
        total_freed += f
        line = f"- {label}：{c} 項，釋放 **{fmt_mb(f)}**"
        report_lines.append(line)
        print(f"  {line}")

    # 額外掃描 output/ 下殘留的暫存檔（絕不碰成片 mp4、封面 jpg、上架包 md）
    tmp_count, tmp_freed = 0, 0
    if OUTPUT.exists():
        for pat in ("*_tmp.mp4", "*.part", "*.ytdl"):
            for f in OUTPUT.rglob(pat):
                if f.is_file() and is_older_than(f, cutoff_ts):
                    sz = f.stat().st_size
                    if not args.dry_run:
                        f.unlink(missing_ok=True)
                    tmp_count += 1
                    tmp_freed += sz
    total_files += tmp_count
    total_freed += tmp_freed
    tmp_line = f"- output/ 殘留暫存檔（*_tmp.mp4/*.part）：{tmp_count} 項，釋放 **{fmt_mb(tmp_freed)}**"
    report_lines.append(tmp_line)
    print(f"  {tmp_line}")

    print(f"[總計] 共處理 {total_files} 項，釋放空間：{fmt_mb(total_freed)}")

    if not args.dry_run:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        entry = (
            f"\n## {now.strftime('%Y-%m-%d %H:%M')}（每日開工前清理｜基準：早於 {cutoff_label}）\n"
            + "\n".join(report_lines)
            + f"\n- **合計釋放**：**{fmt_mb(total_freed)}**（共 {total_files} 項；成片／封面／上架包／詞典／分析報告均完整保留）\n"
        )
        if not LOG_PATH.exists():
            LOG_PATH.write_text("# 檔案與空間管理部（`shorts-housekeeper`）清理紀錄\n" + entry, encoding="utf-8")
        else:
            with LOG_PATH.open("a", encoding="utf-8") as fp:
                fp.write(entry)
        print(f"[紀錄已寫入] {LOG_PATH}")


if __name__ == "__main__":
    main()
