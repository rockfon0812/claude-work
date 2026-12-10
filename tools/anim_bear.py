"""熊博士動畫工具（金融科普動畫：16:9 長片＋9:16 Shorts）。

用法（專案根目錄）：
  .venv\\Scripts\\python.exe tools\\anim_bear.py sheet                       # 設定表 → assets/bear/plush_sheet.png（真實）＋ character_sheet.png（卡通）
  .venv\\Scripts\\python.exe tools\\anim_bear.py sprites --force             # 重新去背／拆件 → assets/bear/plush/、卡通分件 assets/bear/sprites/
  .venv\\Scripts\\python.exe tools\\anim_bear.py render data\\anim\\demo.json --aspect both
  .venv\\Scripts\\python.exe tools\\anim_bear.py preview data\\anim\\demo.json --aspect 9:16 --t 8.5
  .venv\\Scripts\\python.exe tools\\anim_bear.py render data\\anim\\demo.json --aspect 16:9 --glasses --out data\\anim\\demo_16x9_glasses.mp4

角色：JSON 的 "character": "plush"（預設，真實絨毛熊照片人偶）或 "cartoon"（卡通熊備案）；CLI 的 --character 可覆寫。
--glasses 讓真實熊戴金框眼鏡（或在 JSON 寫 "glasses": true）。

render 的 --aspect：16:9／9:16／both（預設 both）；輸出預設 data/anim/<json 檔名>_16x9.mp4 與 _9x16.mp4，
或用 --out 指定（both 時會自動加 _16x9／_9x16）。--workers N 指定平行行程數。
場景 JSON 格式見 tools/anim/README.md。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATA, ROOT  # noqa: E402


def main() -> None:
    from anim import bear as B
    from anim import render as R
    from anim.sheet import make_sheet

    ap = argparse.ArgumentParser(description="熊博士動畫工具")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s1 = sub.add_parser("sheet")
    s1.add_argument("--force", action="store_true")
    s2 = sub.add_parser("sprites")
    s2.add_argument("--force", action="store_true")
    s3 = sub.add_parser("render")
    s3.add_argument("scene")
    s3.add_argument("--aspect", default="both", choices=["16:9", "9:16", "both"])
    s3.add_argument("--out")
    s3.add_argument("--workers", type=int)
    s3.add_argument("--glasses", action="store_true", help="真實熊戴金框眼鏡（覆寫 JSON）")
    s3.add_argument("--character", choices=["plush", "plush_v1", "cartoon"], help="覆寫 JSON 的 character")
    s4 = sub.add_parser("preview")
    s4.add_argument("scene")
    s4.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    s4.add_argument("--t", type=float, action="append", required=True)
    s4.add_argument("--out-dir", default=str(DATA / "anim" / "preview"))
    s4.add_argument("--glasses", action="store_true")
    s4.add_argument("--character", choices=["plush", "plush_v1", "cartoon"])
    args = ap.parse_args()

    if args.cmd == "sheet":
        from anim.sheet import make_plush_sheet
        print(make_sheet(force=args.force))
        print(make_plush_sheet(force=args.force))
        from anim.sheet import make_plush2_sheet
        print(make_plush2_sheet(force=args.force))
        return
    if args.cmd == "sprites":
        from anim import plush as PL
        B.build_sprites(force=args.force)
        PL.build(force=args.force)
        print(B.SPRITE_DIR)
        return
    path = Path(args.scene)
    if not path.is_absolute():
        path = ROOT / path
    project = json.loads(path.read_text(encoding="utf-8-sig"))
    if args.glasses:
        project["glasses"] = True
        for sc in project.get("scenes", []):
            sc.pop("glasses", None)
    if args.character:
        project["character"] = args.character
        for sc in project.get("scenes", []):
            sc.pop("character", None)
    if args.cmd == "preview":
        for t in args.t:
            out = Path(args.out_dir) / f"{path.stem}_{args.aspect.replace(':', 'x')}_{t:06.2f}.png"
            print(R.preview(project, args.aspect, t, out, log=lambda *_: None))
        return
    aspects = ["16:9", "9:16"] if args.aspect == "both" else [args.aspect]
    for asp in aspects:
        tag = asp.replace(":", "x")
        if args.out:
            out = Path(args.out)
            if not out.is_absolute():
                out = ROOT / out
            if len(aspects) > 1:
                out = out.with_name(f"{out.stem}_{tag}{out.suffix or '.mp4'}")
        else:
            out = DATA / "anim" / f"{path.stem}_{tag}.mp4"
        info = R.render(project, asp, out, workers=args.workers)
        print(json.dumps(info, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
