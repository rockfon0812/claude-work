"""從 Keria 長片 v3 直接擷取段落，做成 9:16 Shorts（使用者 12-10：「剪出 short 直接擷取影片段落就好」）。

版面：原片 16:9 完整置中（寬 1080），上下用同一段畫面放大、模糊、壓暗補滿；上方放一行大標。
不鏡像、不變速，聲音直接用長片的旁白和配樂，頭尾各淡入淡出 0.3 秒。
起訖秒數是長片實際的切點（用 scene 偵測校正過 plan 的累積誤差）。

  .venv\\Scripts\\python.exe -X utf8 data\\work\\2026-12-09_keria\\shorts_cut.py [kf01 ...]
"""
import subprocess, sys, json
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "output/2026-12-09/gaming/01_他答應過_熊博士研究筆記_No_01/long.mp4"
OUT = ROOT / "output/2026-12-10/gaming"
FONT = str(ROOT / "assets/fonts/GenSenRounded2TW-H.otf")
FF = imageio_ffmpeg.get_ffmpeg_exe()

SHORTS = [
    # id, 資料夾名, 起, 訖, 大標兩行, 長片段落
    ("kf01", "01_他答應過_Deft的世界冠軍", 215.0, 264.8, ["他答應過", "要幫 Deft 拿世界冠軍"], "R24–R28"),
    ("kf02", "02_一個開一個收_Keria與Peyz", 431.1, 485.03, ["一個開，一個收", "Keria × Peyz"], "R41–R45"),
    ("kf03", "03_四歲在網咖_Keria從哪裡來", 41.5, 93.93, ["4 歲在網咖", "Keria 從哪裡來？"], "R06–R10"),
    ("kf04", "04_可以走卻留下_Keria續約到2029", 364.4, 416.57, ["可以走", "他為什麼留下？"], "R36–R39"),
]


def title_png(lines, path):
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sizes = [118, 78]
    y = 300
    for i, t in enumerate(lines):
        f = ImageFont.truetype(FONT, sizes[min(i, 1)])
        w = d.textlength(t, font=f)
        fill = (242, 177, 52) if i == 0 else (239, 230, 210)
        d.text(((1080 - w) / 2, y), t, font=f, fill=fill, stroke_width=8, stroke_fill=(0, 0, 0))
        y += sizes[min(i, 1)] + 40
    im.save(path)


def cut(sid, name, s, e, lines, rows):
    od = OUT / name
    od.mkdir(parents=True, exist_ok=True)
    tp = od / "_title.png"
    title_png(lines, tp)
    dur = e - s
    vf = ("[0:v]split[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:2,eq=brightness=-0.28[bg];"
          "[b]scale=1080:-2[fg];"
          "[bg][fg]overlay=0:(H-h)/2[v1];[v1][1:v]overlay=0:0,format=yuv420p[v]")
    af = f"afade=t=in:st=0:d=0.3,afade=t=out:st={dur-0.3:.2f}:d=0.3"
    out = od / "short.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{s}", "-t", f"{dur}", "-i", str(SRC), "-i", str(tp),
                    "-filter_complex", vf, "-map", "[v]", "-map", "0:a", "-af", af,
                    "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-r", "30",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    # 封面：取 1/3 處一格
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{dur*0.33:.2f}", "-i", str(out), "-frames:v", "1", str(od / "cover.jpg")], check=True)
    tp.unlink()
    print(sid, name, f"{dur:.1f}s", rows)
    return od, dur


if __name__ == "__main__":
    only = set(sys.argv[1:])
    res = {}
    for row in SHORTS:
        if only and row[0] not in only:
            continue
        od, dur = cut(*row)
        res[row[0]] = {"dir": str(od), "seconds": round(dur, 2), "src_seconds": [row[2], row[3]], "rows": row[5]}
    (OUT / "keria_shorts_cut.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
