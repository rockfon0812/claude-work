"""B 組 v3（12-02 使用者「Keira鬼片遊戲畫面可以大一點」：改用 stack_big/ 遊戲區 1080x748 版面；v2 備份 build_reel_v2.py）。
舊說明（v2）：B 組 v2（Keria 重剪）：把 stack/ 的直式素材接成一支本機 reel，給 make_short 用。v1 備份：build_reel_v1.py。

v2 版面（統籌擇優修改單第 3、4 條）：
- 一般片段：**照 stack 原版面，不再上移**（遊戲區 230–736 完整；視訊框 754–1360）。字幕改用 plan 的 word_y 放到視訊框下方。
- m15（開頭鉤子用）：大標固定畫在 y≈400–535，原版面會壓住鬼臉 → 這一個片段改成「視訊框縮小放上方（6–394）、
  大標在中間、遊戲區放 550–1056」，第 0 格鬼臉完整露出；鉤子後白閃回到一般版面。
- m19／m20 遊戲區是韓文大廳選單 → 只霧化遊戲區。
- 不鏡像、不變速、不變調。

為什麼仍用 reel：每個瞬間在 reel 裡有自己的秒數，item 層 subs 直接對到正確片段；m15 的鉤子版面也要先合成。
用法：.venv\\Scripts\\python.exe data\\work\\keria_pacify\\stack_b\\build_reel.py
產出：reel_b.mp4、reel_b_index.json（reel_start＋(原片秒−orig_start)＝reel 秒）
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FF = ROOT / ".venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
OUT = ROOT / "data/work/keria_pacify/stack_b"
idx = json.loads((ROOT / "data/work/keria_pacify/stack_index.json").read_text(encoding="utf-8"))["clips"]
for _c in idx.values():   # v3：同名檔改讀 stack_big/（遊戲 190–938、視訊框寬 560 在 962–1424）
    _c["file"] = _c["file"].replace("/stack/", "/stack_big/")
names = [f"m{i:02d}" for i in range(1, 21)] + ["cover_1393", "cover_1518", "ghost2_2577"]

GAME = "crop=1080:748:0:190"            # stack_big 的遊戲區
CAMBOX = "crop=732:606:174:754"          # stack 的視訊框（含黑邊）

inputs, fc, cat, index, t = [], [], "", {}, 0.0
for k, n in enumerate(names):
    c = idx[n]
    frames = round((c["orig_end"] - c["orig_start"]) * 30)
    dur = frames / 30
    inputs += ["-i", str(ROOT / c["file"])]
    tail = f"setsar=1,format=yuv420p,trim=end_frame={frames},setpts=PTS-STARTPTS[v{k}]"
    if False and n == "m15":   # v3：大標可用 title_y 移到最上方，鉤子不必另外排版
        fc.append(f"[{k}:v]fps=30,split=3[a{k}][g{k}][c{k}];"
                  f"[a{k}]boxblur=30:3,eq=brightness=-0.12[bg{k}];"
                  f"[g{k}]{GAME}[gg{k}];[c{k}]{CAMBOX},scale=468:388:flags=lanczos[cc{k}];"
                  f"[bg{k}][cc{k}]overlay=306:6[o1{k}];[o1{k}][gg{k}]overlay=0:550,{tail}")
    elif n in ("m19", "m20"):
        fc.append(f"[{k}:v]fps=30,split=2[a{k}][g{k}];[g{k}]{GAME},boxblur=14:2[gg{k}];"
                  f"[a{k}][gg{k}]overlay=0:190,{tail}")
    else:
        fc.append(f"[{k}:v]fps=30,{tail}")
    fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur:.6f},asetpts=PTS-STARTPTS[a{k}x]")
    cat += f"[v{k}][a{k}x]"
    index[n] = {"reel_start": round(t, 6), "dur": dur, "orig_start": c["orig_start"], "orig_end": c["orig_end"],
                "file": c["file"]}
    t += dur
fc.append(f"{cat}concat=n={len(names)}:v=1:a=1[v][a]")
cmd = [str(FF), "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(OUT / "reel_b_big.mp4")]
subprocess.run(cmd, check=True)
(OUT / "reel_b_big_index.json").write_text(json.dumps({
    "note": "reel_b.mp4 內秒數＝reel_start＋(原片秒數−orig_start)。v2：一般片段照 stack 原版面；m15 為鉤子版面（框上、遊戲 550–1056）。",
    "total": round(t, 6), "clips": index}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"reel_b_big.mp4 {t:.2f}s, {len(names)} clips")
