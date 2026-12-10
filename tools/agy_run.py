"""派工給 Antigravity（Claude Code＝領導者用）。每個角色有固定的 prompt 檔，指令格式統一、log 統一存放。

用法：
  python tools/agy_run.py <角色> [--date 2026-12-03] [--order 額外指令檔.md] [--note "一句補充"] [--dry-run]

角色：analyst｜scout｜editor｜growth｜longform
  analyst   → prompts/kr_lol/01_ANALYST.md     每天 08:00
  scout     → prompts/kr_lol/02_SCOUT_KR.md    Analyst 完成後
  editor    → prompts/kr_lol/03_EDITOR.md      Claude Code 事實關卡通過後
  growth    → prompts/kr_lol/05_GROWTH.md      Reviewer（Claude Code）PASS 後；每週日加做週報
  longform  → prompts/kr_lol/06_LONGFORM.md    每週一提案、Claude Code 核准後製作
log：data/pipeline_runs/agy_<日期>_<角色>.log。同時最多 2 個 Antigravity（見 00_PIPELINE.md）。
建議用 Bash 的 run_in_background 執行，完成會通知。
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGY = r"C:\Users\user\.gemini\bin\agy.exe"
SETTINGS = str(ROOT / ".agents" / "agy_editor_settings.json")
ROLES = {
    "analyst": ("prompts/kr_lol/01_ANALYST.md", "流量分析師（Analyst）"),
    "scout": ("prompts/kr_lol/02_SCOUT_KR.md", "韓國 LoL 素材獵人（Scout-KR）"),
    "editor": ("prompts/kr_lol/03_EDITOR.md", "剪輯師兼設計師（Editor）"),
    "growth": ("prompts/kr_lol/05_GROWTH.md", "成長運營（Growth Ops）"),
    "longform": ("prompts/kr_lol/06_LONGFORM.md", "長片製作人（Longform）"),
}
COMMON = ("你是熊博士頻道團隊的{name}，由 Claude Code 擔任領導者。開工先讀 prompts/kr_lol/00_PIPELINE.md、"
          ".agents/rules/claude-sync.md，再完整照 {prompt} 執行今天（{date}）的工作。{order}{note}"
          "交件寫進該 prompt 規定的檔案與 status.json 你那一欄，最後在終端輸出三行：完成了什麼、檔案路徑、需要領導者決定的事。"
          "不上架、不登入、不進 Studio、不改頻道設定、不改🔒鎖定念法、不改別的角色的檔。")


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=sorted(ROLES))
    ap.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    ap.add_argument("--order", help="額外指令檔（例如當天的 agy_order.md）")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    prompt, name = ROLES[a.role]
    order = f"另外照 {a.order} 的指令辦。" if a.order else ""
    note = f"補充：{a.note}。" if a.note else ""
    text = COMMON.format(name=name, prompt=prompt, date=a.date, order=order, note=note)
    log = ROOT / "data" / "pipeline_runs" / f"agy_{a.date}_{a.role}.log"
    cmd = [AGY, "-p", text, "--settings", SETTINGS]
    if a.dry_run:
        print(text)
        print(f"\nlog → {log}")
        return
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("w", encoding="utf-8") as f:
        r = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    tail = log.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-6:]
    print("\n".join(tail))
    if r.returncode != 0:
        print(f"[agy 失敗 exit {r.returncode}] 看 {log}；後端偶爾回『empty conversation id』，重跑一次即可", file=sys.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
