"""B 組上傳資訊整理（統籌修改單第 1 條，硬條件 8）：make_short 產生 上傳資訊.txt 後跑一次。
- 說明欄出處只留一行（含 새벽 오브＋網址），刪掉「原出處」重複行；
- 補「版權風險：中」；TikTok 來源補 새벽 오브；補置頂留言建議。
畫面上的出處字不放韓文（字型會變方框），所以只在文字檔裡改。
用法：.venv\\Scripts\\python.exe data\\work\\keria_pacify\\stack_b\\fix_upload.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
P = ROOT / "output/2026-12-02/gaming/05_Keria又被鬼貼臉_B/上傳資訊.txt"
ONSCREEN = "2026-11-30 Keria 直播（SOOP）｜YouTube 轉載"
FULL = "2026-11-30 Keria 直播（SOOP）｜YouTube 새벽 오브 轉載"
URL = "https://www.youtube.com/watch?v=DAX2vJ15Fps"

lines = P.read_text(encoding="utf-8").split("\n")
out, skip = [], False
for i, ln in enumerate(lines):
    if skip:
        skip = False
        continue
    if ln == f"原出處：{ONSCREEN}":
        out.append(f"出處：{FULL} {URL}")
        skip = lines[i + 1].strip() == URL
        continue
    if ln.startswith("本片為二次創作剪輯"):
        out.append(ln)
        out.append("版權風險：中（個人直播轉載）")
        continue
    if ln.startswith(f"（來源：{ONSCREEN}"):
        ln = ln.replace(f"（來源：{ONSCREEN}", f"（來源：{FULL} {URL}")
    if ln == "【檢查】":
        out += ["【置頂留言建議】", "換你玩，你敢一個人玩到通關嗎？", ""]
    out.append(ln)
text = "\n".join(out)
assert text.count("새벽 오브") == 2 and "原出處" not in text and "data/work" not in text, "出處整理失敗"
P.write_text(text, encoding="utf-8")
print("上傳資訊.txt 已整理")
