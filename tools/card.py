"""畫數據卡（PNG）：長片的原創畫面——到期看板、陣容表、時間軸、消息分級清單。用 ffmpeg 畫字，不需要額外套件。

用法： python tools/card.py <卡片清單.json>
清單每一項：
  out    輸出檔（例：data/cards/2026-11-18/zeus.png）
  title  卡片大標（上方，黃字）
  rows   每一列 [標籤（3 字以內）, 內容, 等級]；等級 official 綠／report 黃／rumor 紅／none 灰（也可寫 RRGGBB）
         例：["官方", "Faker、Keria 合約到 2029", "official"]
  note   下方小字（出處、日期；例：「出處：T1 官方 X 2026-11-17」）
  size   "1920x1080"（預設，長片）或 "1080x1920"（Shorts）
  bg     背景色（預設 0E1116）
  bg_image  背景圖路徑（2026-12-02）：放大裁滿、模糊、壓暗，文字區墊半透明黑底——避免長片「黑底簡報感」
  bg_frame  {"video": 本機影片路徑, "t": 秒} 從影片取一格當背景（同上處理）；bg_dim 0–0.6 壓暗程度（預設 0.22）、bg_blur 模糊強度（預設 16）
  scale  列文字的字級倍數（預設 1；4 列以內約 70px，內容很長時設 0.8）
  rows_area [上, 下]（畫面比例，2026-12-10）：列的垂直範圍，預設直式 [0.34, 0.68]；旁白字幕較高時改 [0.18, 0.56] 避免字幕壓到列
  inline 直式卡建議 true：標籤與內容同一行、字級自動放大塞滿寬度、整塊置中（內容越短字越大，盡量 ≤12 字）
做好後在 make_short 的 plan 寫 {"image": "<out>", "seconds": 5, "fx": "zoomin"}。
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from common import ROOT, ffmpeg, load_config, read_json

LEVEL = {"official": "00C853", "report": "FFD600", "rumor": "FF4D4D", "none": "8A94A6"}


def draw(card: dict, font: str) -> Path:
    w, h = (int(x) for x in card.get("size", "1920x1080").split("x"))
    out = Path(card["out"]) if Path(card["out"]).is_absolute() else ROOT / card["out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = card.get("rows") or []
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)

        def text(name: str, s: str, size: int, color: str, x: str, y: int, box: str | None = None) -> str:
            (t / name).write_text(s, encoding="utf-8")
            deco = f":box=1:boxcolor=0x{box}:boxborderw=14" if box else ":borderw=3:bordercolor=black"
            return (f"drawtext=fontfile=font.ttc:textfile={name}:expansion=none:fontsize={size}:"
                    f"fontcolor={color}{deco}:x={x}:y={y}")

        (t / "font.ttc").write_bytes(Path(font).read_bytes())
        portrait = h > w   # 直式（Shorts）：字級跟寬度走，內容放在標籤下一行（一行約 12 個全形字）
        base = min(w, h)
        vf = [text("title.txt", card.get("title", ""), int(base * (0.095 if portrait else 0.075)), "0xFFE000",
                   "(w-text_w)/2", int(h * 0.08))]
        # 下方 15% 留給影片字幕；直式再讓開 Shorts 常駐大標（約 0.23–0.31h）與旁白字幕（約 0.70h 起）
        top, bottom = (int(h * 0.34), int(h * 0.68)) if portrait else (int(h * 0.26), int(h * 0.76))
        if card.get("rows_area"):   # 12-10：[上, 下] 比例，自訂列的垂直範圍（旁白字幕位置不同時用，避免壓字）
            top, bottom = (int(h * float(v)) for v in card["rows_area"])
        step = min(int(h * 0.14) * (2 if portrait else 1), (bottom - top) // max(len(rows), 1))
        # 11-18 長片第一版：字太小、右半邊空著 → 預設放大；scale 可再調（內容一行超過約 20 字時調小）
        size = int(min(step * (0.3 if portrait else 0.55), base * 0.065) * float(card.get("scale", 1)))
        # 11-29：直式兩行排法 5 列只剩約 39px、右半邊空著 → inline 選項：標籤與內容同一行，字級自動放大到塞滿寬度
        inline = portrait and card.get("inline")
        if inline:
            def est(s: str) -> float:   # 估字寬（以字級為 1）：全形 1、半形約 0.58
                return sum(1.0 if ord(ch) > 0x2E80 else 0.58 for ch in s)
            lab_w = max((est(str(r[0])) for r in rows), default=2)
            body_w = max((est(str(r[1])) for r in rows), default=1)
            usable = w * 0.86   # 左右各留 7%
            size = int(min(step * 0.6, usable / (lab_w + 1.2 + body_w), base * 0.075) * float(card.get("scale", 1)))
            left = int((w - size * (lab_w + 1.2 + body_w)) / 2)   # 整塊水平置中
            top = top + max(0, ((bottom - top) - step * len(rows)) // 2) + int((step - size) / 2)
        for k, row in enumerate(rows):
            label, body = str(row[0]), str(row[1])
            col = LEVEL.get(str(row[2]) if len(row) > 2 else "none", str(row[2]).lstrip("#") if len(row) > 2 else "8A94A6")
            y = top + k * step
            if inline:
                vf.append(text(f"l{k}.txt", label, size, "black", str(left), y, col))
                vf.append(text(f"b{k}.txt", body, size, "white", str(int(left + size * (lab_w + 1.2))), y))
                continue
            vf.append(text(f"l{k}.txt", label, size, "black", str(int(w * 0.08)), y, col))
            bx, by = (int(w * 0.08), y + int(size * 1.6)) if portrait else (int(w * 0.08 + size * 4.2), y)
            vf.append(text(f"b{k}.txt", body, size, "white", str(bx), by))
        if card.get("note"):
            vf.append(text("note.txt", card["note"], int(h * 0.028), "0xB0B8C4", "(w-text_w)/2", int(h * 0.79)))
        bg_src = None
        if card.get("bg_frame"):
            fr = card["bg_frame"]
            vid = Path(fr["video"]) if Path(fr["video"]).is_absolute() else ROOT / fr["video"]
            ffmpeg(["-ss", f"{float(fr.get('t', 0)):.3f}", "-i", str(vid), "-frames:v", "1", str(t / "bgsrc.png")], cwd=t)
            bg_src = t / "bgsrc.png"
        elif card.get("bg_image"):
            bg_src = Path(card["bg_image"]) if Path(card["bg_image"]).is_absolute() else ROOT / card["bg_image"]
        if bg_src is not None:
            if not bg_src.exists():
                raise RuntimeError(f"背景圖不存在：{bg_src}")
            dim, blur = float(card.get("bg_dim", 0.22)), float(card.get("bg_blur", 16))
            pre = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},gblur=sigma={blur},"
                   f"eq=brightness=-{dim}:saturation=0.85,"
                   f"drawbox=x={int(w * 0.04)}:y={int(h * 0.03)}:w={int(w * 0.92)}:h={int(h * 0.88)}:color=black@0.36:t=fill")
            ffmpeg(["-i", str(bg_src), "-vf", pre + "," + ",".join(vf), "-frames:v", "1", str(out)], cwd=t)
        else:
            ffmpeg(["-f", "lavfi", "-i", f"color=c=0x{card.get('bg', '0E1116')}:s={w}x{h}", "-vf", ",".join(vf),
                    "-frames:v", "1", str(out)], cwd=t)
    if not out.exists():
        raise RuntimeError(f"卡片沒畫出來：{out}")
    return out


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    cards = read_json(Path(sys.argv[1]), None)
    if not isinstance(cards, list):
        raise SystemExit(f"讀不到卡片清單：{sys.argv[1]}")
    font = load_config()["font_bold"]
    for c in cards:
        print("[完成]", draw(c, font))


if __name__ == "__main__":
    main()
