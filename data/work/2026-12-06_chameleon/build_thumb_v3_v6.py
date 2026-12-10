"""v6：thumbnail_v3「這也藏人」加紅圈，圈在乳牛立牌「旁邊那一小塊黑色突起」（＝金教練，使用者 12-09 人眼判斷），
不圈立牌本身，避免看成「乳牛立牌就是金教練」。版面、字、右圖都和 v5 相同（build_thumb_v3_v5.py）。
突起在 906.3s 原格的位置：(950, 585)–(1050, 730)（v6_probe/farm_bump.jpg）。
"""
import runpy
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"d:\Projects\lol-shorts-agent")
WORK = ROOT / "data" / "work" / "2026-12-06_chameleon"
OUTDIR = ROOT / "output" / "2026-12-06" / "gaming" / "01_Faker的繪畫教室_T1躲貓貓偽裝笑瘋"
OUT = OUTDIR / "thumbnail_v3.jpg"
keep = WORK / "thumbs" / "thumbnail_v3_v5版_無圈_停用.jpg"
if OUT.exists() and not keep.exists():
    shutil.copy2(OUT, keep)

# 先用 v5 腳本重畫底圖（同樣的裁切與大字），再加紅圈
ns = runpy.run_path(str(WORK / "build_thumb_v3_v5.py"))
im = Image.open(OUT).convert("RGB")

# 906.3s 原格裁 (400,360)-(1300,1060) → cover_fit 到 691x720：縮放 720/700、左右各裁 (926-691)/2
s = 720 / 700
x0 = (round(900 * s) - int(1280 * 0.54)) // 2
bx1, by1, bx2, by2 = 950, 585, 1050, 730
X1, Y1 = (bx1 - 400) * s - x0, (by1 - 360) * s
X2, Y2 = (bx2 - 400) * s - x0, (by2 - 360) * s
pad = 22
d = ImageDraw.Draw(im)
for w, col in ((16, (0, 0, 0)), (10, (255, 36, 76))):
    d.ellipse([X1 - pad, Y1 - pad, X2 + pad, Y2 + pad], outline=col, width=w)
im.save(OUT, quality=94)
print("SAVED v6", OUT, (round(X1), round(Y1), round(X2), round(Y2)))
