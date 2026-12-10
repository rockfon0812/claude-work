"""B 組（Keria 重剪 v3b）：把 stack/ 的直式素材接成一支本機 reel，給 make_short 用。

為什麼要 reel（不是直接用 stack/mXX.mp4）：
1. make_short 的 `subs` 只看秒數、不看網址，找「第一個涵蓋該秒數的片段」。stack 每個檔都從 0 秒開始，
   直接用會讓所有字幕都掉進第一段。接成一支後每個瞬間有自己的秒數區間，字幕才會對到正確片段。
2. pop／impact 的逐詞大字幕固定在 y=0.66H（約 1267px），stack 的視訊框在 760–1354，會壓到 Keria 的嘴和下巴。
   這裡把版面整體上移 230px（去掉上方空白），視訊框變成 530–1124，字幕就落在視訊框下方。
   下方空出的高度用 stack 本身的霧化背景（1360–1920 那段）拉長補滿。不鏡像、不變速、不變調。

用法：.venv\\Scripts\\python.exe data\\work\\keria_pacify\\stack_b\\build_reel.py
產出：data/work/keria_pacify/stack_b/reel_b.mp4、reel_b_index.json（每個瞬間在 reel 裡的起點與原片起點）
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FF = ROOT / ".venv/Lib/site-packages/imageio_ffmpeg/binaries/ffmpeg-win-x86_64-v9.0.2.exe"
STACK = ROOT / "data/work/keria_pacify/stack"
OUT = ROOT / "data/work/keria_pacify/stack_b"
idx = json.loads((ROOT / "data/work/keria_pacify/stack_index.json").read_text(encoding="utf-8"))["clips"]
names = [f"m{i:02d}" for i in range(1, 21)] + ["cover_1393", "cover_1518", "ghost2_2577"]

inputs, fc, cat, index, t = [], [], "", {}, 0.0
for k, n in enumerate(names):
    c = idx[n]
    frames = round((c["orig_end"] - c["orig_start"]) * 30)
    dur = frames / 30
    inputs += ["-i", str(ROOT / c["file"])]
    # m19／m20 的遊戲區是韓文大廳選單（畫面不放韓文）→ 只把遊戲區霧化，視訊框不動
    blur = f",split=2[tp{k}][tq{k}];[tq{k}]crop=1080:506:0:0,boxblur=14:2[tg{k}];[tp{k}][tg{k}]overlay=0:0" \
        if n in ("m19", "m20") else ""
    fc.append(f"[{k}:v]fps=30,split=2[t{k}][b{k}];[t{k}]crop=1080:1130:0:230{blur}[tt{k}];"
              f"[b{k}]crop=1080:560:0:1360,scale=1080:790[bb{k}];[tt{k}][bb{k}]vstack,setsar=1,format=yuv420p,"
              f"trim=end_frame={frames},setpts=PTS-STARTPTS[v{k}]")
    fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{dur:.6f},asetpts=PTS-STARTPTS[a{k}]")
    cat += f"[v{k}][a{k}]"
    index[n] = {"reel_start": round(t, 6), "dur": dur, "orig_start": c["orig_start"], "orig_end": c["orig_end"],
                "file": c["file"]}
    t += dur
fc.append(f"{cat}concat=n={len(names)}:v=1:a=1[v][a]")
cmd = [str(FF), "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", str(OUT / "reel_b.mp4")]
subprocess.run(cmd, check=True)
(OUT / "reel_b_index.json").write_text(json.dumps({
    "note": "reel_b.mp4 內秒數＝reel_start＋(原片秒數−orig_start)。版面：遊戲 0–506、視訊框 530–1124（stack 上移 230px）。",
    "total": round(t, 6), "clips": index}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"reel_b.mp4 {t:.2f}s, {len(names)} clips")
