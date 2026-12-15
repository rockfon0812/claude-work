"""把素材剪成 9:16 直式短影音（1080x1920）：多片段剪接、AI 旁白、背景音樂、音效、字幕、上傳文字。不會上傳。

用法：
  python tools/make_short.py data/plans/<日期>_<類別>.json [--only 1,3] [--reuse]
  （長片會把每個片段存進 data/cache/parts/，重剪時設定沒變的片段直接沿用；Shorts 加 --reuse 才用）
  python tools/make_short.py --url <網址> --title "畫面大標" --credit "twitch.tv/xxx"

plan 檔是一個清單，每一項：
  url        必填，素材網址（YouTube 或 Twitch clip）
  title      必填，畫面上方的大標；用 | 斷成兩行（第二行黃字），每行 10 個全形字以內字最大
  credit     必填，原出處（寫進上傳資訊說明欄；2026-12-09 起預設不打在畫面上，要打寫 "credit_on_screen": true）
  title_y／title_start  大標高度（畫面比例 0–1）／幾秒後才出現（第一格要露臉時用）；credit_y 出處字高度（比例）
  source_url 素材是本機檔時，寫原片網址（說明欄的出處網址用它，不印本機路徑）
  style      類別名稱（config.json 的 categories），決定版面、預設配樂、標籤與輸出資料夾
  mode       "highlight"（預設：原片聲音為主，配樂襯底）或 "narrated"（AI 旁白為主，原片聲音壓低）
  segments   片段清單，依序接在一起：[{"start": 秒, "end": 秒, "say": "這一段的旁白"}, ...]
             時間是原影片秒數。"say" 只在 narrated 模式使用；旁白念完的時間不能超過該片段長度。
             語速約每秒 3.3–5 個字（短句偏慢）：先跑 `tools/say_check.py <plan>` 量出每句的實際秒數再剪，
             不用等整支渲染完才知道念不完。
             片段可加 "url" 取自另一支影片、"mute": true 讓該段原音靜音。
             剪輯手法（每個片段可選）：
               "speed": 0.5–2.0   慢動作（0.5）或快轉（1.5–2）；同一段可先正常播、再放一次 0.5 當重播
               "fx": "zoomin"／"zoomout"   2026-12-13 起停用（zoompan 會抖，使用者要求刪掉）；寫了也不會動
               "transition": "flash"（白閃，預設）／"dip"（黑場淡入）／"fade"（深藍淡入，editorial）／"cut"（硬切）   這一段開頭的轉場
               "callout": "文字" 或 {"text": "文字", "at": 0.3, "dur": 1.8, "color": "rumor"}   這一段出現的跳字（at 是相對這一段起點的秒數）
                          color 可省略（用 look 的強調色）；消息等級 official 綠／report 黃／rumor 紅，或 RRGGBB 色碼
                          "y": 0.15 可指定這張跳字的高度（畫面高度比例 0–1；預設約 0.36），用來避開臉
               "sfx": "boom" 或 [{"name": "riser", "at": 1.0}]   這一段的音效（at 相對這一段起點）
               "layout"／"zoom"／"focus"   只改這一段的版面（見下方 layout）
               "volume": 1.8   這一段原音的倍數（乘在 orig_volume 上；1.8 約 +5 dB、0.7 約 -3 dB），用來拉平不同來源的原話音量
             快切：沒有寫 "say" 的片段會接著播前一段的旁白——一句旁白可以配 2–3 個 2–3 秒的鏡頭。
  callouts   畫面中央跳出的黃色大字 [[成品起秒, 成品訖秒, "文字"(, "顏色")], ...]，6 個字以內，用來強調重點
             （例：「重播」「只要 2,400」「0.3 秒」）；每個會自動配一聲 ding
  emphasis   字幕裡要標成黃色的關鍵詞清單，例如 ["黑豬肉", "2,400"]；字幕文字也可用 *關鍵字* 標記
  loop          true＝循環 Shorts：片尾配樂不淡出（最後一格接回第一格時音量不掉）
  progress_bar  true 才會在畫面下緣畫進度條（預設關閉：使用者 2026-11-16 反映影響觀感）
  denoise       true＝原片聲音輕度降噪（手機收音、底噪明顯時）
  loudness      整支響度目標 LUFS（預設 -14；安靜的 ASMR 可設 -18～-20，底噪比較不會被拉大）
  bgm_volume    配樂音量倍數（預設 1.0；旁白＋原音混用、覺得配樂搶戲時可調 0.6–0.8，想更明顯可到 1.3）
  cover_subs 0–0.35：把原片下緣這個比例的高度霧化，用來蓋掉原片的內嵌字幕（narrated 模式、原片有字幕時用，
             通常 0.16–0.2；也可以寫在單一片段上）。narrated 的旁白字幕會自動放在影片下方，不會疊在影片上
  start/end  舊寫法，等於只有一個片段
  look       視覺風格（**同一批不要都用同一種**；沒寫就是 classic）：
               classic  霧化背景＋上方白／黃描邊大標（全程）＋白字字幕
               impact   滿版直式＋開頭 3 秒黃底黑字大標＋逐詞跳出的大字幕（主體要集中）
               pop      滿版直式＋開頭 3 秒桃紅底白字大標＋逐詞大字幕
               news     深色純色背景＋紅色橫幅白字標題（資訊、賽事、解說）
               meme     黑底＋白色橫幅黑字標題（搞笑、反應）
               elegant  深色背景＋襯線字體米金色標題（旅遊、知識、質感）
               editorial  2026-12-13 長片標準（學峽谷韓流）：無標題帶、白底黑字字幕（人名紅）、深藍底、轉場 fade；字卡用 tools/mograph.py
             可在 config.json 的 "looks" 新增或覆蓋。"title_seconds" 可調整 impact／pop 大標停留秒數
  sub_size   一般字幕（classic／news／meme／elegant）的字級，預設 64；萌寵 OS 這類「字幕是主角」可設 76–84
  sub_font   字幕字體（2026-11-27 起；字幕一律白字黑框＋柔和陰影、不加黑底）：kai 標楷體／wenkai 霞鶩文楷／
             huninn 粉圓（Q 版）／iansui 芫荽（手寫）／rounded 源泉圓體粗／pixel 俐方體11號（像素）；沒寫就用 look 的字體
  title_anim false＝大標不做滑入動畫、第 0 格就完整出現（全程大標的 look 要無縫循環時用；預設 true）
  bgm        配樂情緒：upbeat／calm／funny／cute／epic（assets/bgm 的資料夾名），或 "none"。預設用類別設定。
             要指定曲目寫 "calm/Inspired"（同一批不要撞歌）
  sfx        額外音效 [[成品秒數, "名稱"], ...]，名稱是 assets/sfx 的檔名（whoosh／pop／ding／boom／riser）。
             開頭的 pop 與每個接點的 whoosh 會自動加，"auto_sfx": false 可關閉
  subs       highlight 模式的字幕 [[起, 訖, "文字"], ...]，時間用原影片秒數（須落在某個片段內）。
  片段 subs  片段內也可寫 "subs": [[起, 訖, "文字"]]，時間用這一段素材自己的秒數、只對應這一段（多段都是本機檔、秒數重疊時用；2026-12-02）。
  word_y     逐詞字幕（pop 等 word 模式）的高度，畫面高度比例 0–1；sub_margin 一般字幕離底像素。直式素材避臉用。
  逐詞斷點   word 模式的字幕文字可用全形「｜」手動斷組，例如 "哇，真的｜超可怕"（斷在語意邊界）。
             narrated 模式的字幕由旁白自動產生，不必寫
  orig_volume 原片音量 0–1（預設 highlight 1.0、narrated 0.12）
  voice      旁白聲音（預設 config 的 tts_voice）
  rate       旁白語速，例如 "+25%"（預設 config 的 tts_rate；使用者 11-18 嫌萌寵 OS 太慢）
  layout / zoom  覆蓋類別版面："zoom"（放大裁左右，上下霧化背景；zoom 是倍率）、"fit"（完整畫面）、
             "fill"（滿版直式：橫式影片只留約三分之一寬，主體必須集中；大標與字幕會疊在影片上）
  focus      左右裁切時保留的中心位置 0–1（0.5 中央；主體偏右就用 0.6–0.8）。zoom 與 fill 都適用
  focus_y    上下裁切時保留的中心位置 0–1（只有橫式 zoom 會上下裁；0.85＝推近到下緣，例如選手名牌）
  id         用過的紀錄，長影片寫 youtube:<影片id>@<起點秒>

長片（橫式 16:9，2026-11-18 加）：
  aspect     "16:9" 輸出 1920x1080（預設 "9:16"）。長度上限 max_seconds（預設 900）。大標只在開頭出現；
             字幕在下緣、來源標示在右上角；上傳資訊不加 #Shorts，並依片段的 chapter 產生章節時間軸。
  片段可再加（直式也能用）：
    "image": "data/cards/x.png", "seconds": 5   本機圖檔當一個片段（數據卡用 tools/card.py 畫），可配 fx 推近
    "bgm": "calm/Deliberate Thought"／"epic"／"none"   從這一段起換配樂（前後交叉淡化 1 秒）
    "credit": "YouTube @xxx"   這一段的出處（右上角／原位置跟著換）；圖檔片段預設不顯示出處
    "chapter": "Zeus 風暴"     這一段是新章節的開頭（寫進上傳資訊的章節時間軸）
  yt_title / description / hashtags  上傳用文字
  cover      Shorts 封面（2026-12-01 起每支直式片自動做設計封面；欄位與設計規格見 tools/cover.py 檔頭）：
             {"t": 原片秒數, "seg": 第幾段, "text": "大字|第二行", "tag": "官方", "focus": 0.6, "fit": false, ...}
             強烈建議每支都寫 t 與 text：挑最有張力的一格，大字 ≤7 字一行；沒寫就自動挑最清楚的一格＋title

輸出： output/<plan 檔名的日期>/[<類別>/]<序號>_<標題>/short.mp4、cover.jpg（設計封面，preview.jpg 同圖）、check.jpg、上傳資訊.txt
       check.jpg：上排＝每個片段的第一格，下排＝每個片段的最後一格（由左到右依片段順序），用來對切點
"""
from __future__ import annotations

import argparse
import array
import asyncio
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from common import DATA, FFMPEG, OUTPUT, ROOT, TODAY, ffmpeg, load_config, read_json, write_json, ytdlp

W, H = 1080, 1920


def set_canvas(aspect: str) -> None:
    """切換畫布：9:16（Shorts）或 16:9（長片）。W、H 是全模組共用的畫布尺寸，每支片開工時設定一次。"""
    global W, H
    if aspect not in ("9:16", "16:9"):
        raise RuntimeError(f"未知的 aspect：{aspect}（可用：9:16／16:9）")
    W, H = (1080, 1920) if aspect == "9:16" else (1920, 1080)


ASSETS = ROOT / "assets"
PART_CACHE = DATA / "cache" / "parts"   # 片段快取（長片預設開啟；Shorts 加 --reuse）。佔空間時整個資料夾刪掉即可
REUSE = False
DISCLAIMER = "本片為二次創作剪輯，原始畫面版權屬原作者所有；如原作者希望下架請留言告知。"
DISCLAIMER_LOL = "本片為二次創作剪輯，原始畫面版權屬原作者、賽事主辦單位與 Riot Games 所有；如權利人希望下架請留言告知。"


# ---------- 基本工具 ----------

def slug(text: str) -> str:
    s = re.sub(r"[^\w一-鿿]+", "_", text).strip("_")
    return s[:30] or "clip"


def probe(path: Path) -> dict:
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True)
    err = r.stderr.decode("utf-8", "replace")
    d = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", err)
    v = re.search(r"Video:.*?(\d{3,5})x(\d{3,5})", err)
    f = re.search(r"(\d+(?:\.\d+)?) fps", err)
    if not d and not v:   # 圖檔沒有 Duration，只要讀得到尺寸就算
        raise RuntimeError(f"讀不到媒體資訊：{path}")
    return {
        "duration": int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else 0.0,
        "w": int(v[1]) if v else 0, "h": int(v[2]) if v else 0,
        "fps": float(f[1]) if f else 30.0,
        "has_audio": "Audio:" in err,
    }


def download(url: str, work: Path, section: tuple[float, float] | None = None, name: str = "source") -> Path:
    """下載素材。給 section=(起, 訖) 時只下載那一段（長影片用），檔案的 0 秒就是「起」。也支援本機影片檔路徑。"""
    if not re.match(r"^https?://", url):
        lp = Path(url) if Path(url).is_absolute() else ROOT / url
        if lp.exists():
            if not section:
                return lp
            dst = work / f"{name}.mp4"
            s0, s1 = section
            run_ff(["-ss", f"{s0:.3f}", "-t", f"{max(0.1, s1 - s0):.3f}", "-i", str(lp),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(dst)],
                   work, f"本機裁切 {lp.name}")
            return dst
    extra = ["--socket-timeout", "20"]
    limit = 900
    if section:
        extra += ["--download-sections", f"*{section[0]:.2f}-{section[1]:.2f}", "--force-keyframes-at-cuts"]
        limit = 420  # 片段下載偶爾會卡住不動（連線停住），逾時就重試；直播回放一段常要 3–6 分鐘
    err = ""
    for _ in range(3):
        for old in work.glob(f"{name}.*"):
            old.unlink(missing_ok=True)
        try:
            # 長寬都限制在 1920 以內：橫式抓 1920x1080、直式抓 1080x1920（舊寫法 height<=1080 會把直式原片抓成 480x854）
            r = ytdlp(["-f", "bv*[height<=1920][width<=1920]+ba/b[height<=1920][width<=1920]/b", "--merge-output-format", "mp4",
                       "--no-playlist", *extra, "-o", str(work / f"{name}.%(ext)s"), url], timeout=limit)
        except subprocess.TimeoutExpired:
            err = f"超過 {limit} 秒沒下載完"
            continue
        files = [p for p in work.glob(f"{name}.*") if p.suffix not in (".part", ".ytdl")]
        if r.returncode == 0 and files:
            return files[0]
        err = r.stderr.strip()[-300:]
    raise RuntimeError(f"下載失敗（已重試 3 次）：{err}")


def loudest_window(src: Path, total: float, length: int) -> float:
    """回傳聲音能量最大的 length 秒區間的起點（秒）。"""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(src), "-vn", "-ac", "1", "-ar", "4000",
                        "-f", "s16le", "-"], capture_output=True)
    pcm = array.array("h")
    pcm.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    per_sec = [sum(x * x for x in pcm[i:i + 4000]) for i in range(0, len(pcm), 4000)]
    if len(per_sec) <= length:
        return 0.0
    cur = best = sum(per_sec[:length])
    best_i = 0
    for i in range(1, len(per_sec) - length + 1):
        cur += per_sec[i + length - 1] - per_sec[i - 1]
        if cur > best:
            best, best_i = cur, i
    return float(max(0, min(best_i, int(total) - length)))


def run_ff(args: list[str], cwd: Path, what: str) -> None:
    r = ffmpeg(args, cwd=cwd)
    if r.returncode != 0:
        # ffmpeg 的進度列會把真正的錯誤訊息擠掉，先濾掉再取最後幾行
        lines = [ln for ln in re.split(r"[\r\n]+", r.stderr.decode("utf-8", "replace"))
                 if ln.strip() and "elapsed=" not in ln and not ln.startswith("frame=")]
        errs = [ln for ln in lines if re.search(r"error|invalid|failed|cannot|unable|no such|too (big|small|large)", ln, re.I)]
        log = DATA / "work" / f"ffmpeg_error_{cwd.name}.log"
        log.write_text(" ".join(args) + "\n\n" + "\n".join(lines), encoding="utf-8")
        raise RuntimeError(f"{what}失敗（結束碼 {r.returncode}，完整訊息在 {log}）：" + " | ".join((errs or lines)[-5:])[-600:])


# ---------- 文字 ----------

def text_width(s: str) -> float:
    return sum(1.0 if ord(c) > 0x2E80 else 0.56 for c in s)


def wrap(title: str) -> tuple[list[str], int]:
    """把大標斷行，回傳（各行, 字級）。使用者自己用 | 或換行指定斷點時照用。"""
    manual = [p.strip() for p in re.split(r"[|\n]", title) if p.strip()]
    lines: list[str] = []
    for size, max_lines in ((88, 2), (72, 3), (60, 3)):
        limit = (W - 100) / size
        if len(manual) > 1:
            if len(manual) <= max_lines and all(text_width(m) <= limit for m in manual):
                return manual, size
            continue
        lines, cur = [], ""
        for ch in title.strip():
            if text_width(cur + ch) > limit:
                lines.append(cur)
                cur = ch.lstrip()
            else:
                cur += ch
        lines.append(cur)
        if len(lines) <= max_lines:
            if len(lines) == 2 and text_width(lines[1]) < 3:
                t = title.strip()
                lines = [t[:len(t) // 2], t[len(t) // 2:]]
            return lines, size
    return (manual if len(manual) > 1 else lines)[:3], 60


def ass_time(t: float) -> str:
    t = max(t, 0.0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


WHITE = r"{\c&HFFFFFF&}"


def ass_text(text: str, emphasis: list[str], accent: str = "00E0FF", base: str | None = None) -> str:
    """清掉會被當成標籤的字元；*關鍵字* 與 emphasis 清單裡的詞標成強調色（accent 是 ASS 的 BGR 色碼）。
    base：強調詞之後回復的字色（預設白；editorial 白底字幕是黑 141414）。"""
    WHITE = r"{\c&H" + base + "&}" if base else globals()["WHITE"]
    hi = r"{\c&H" + accent + "&}"
    clean = str(text).replace("\n", "\\N").replace("{", "(").replace("}", ")")
    clean = re.sub(r"\*(.+?)\*", lambda m: hi + m[1] + WHITE, clean)
    for w in emphasis:
        if w and w in clean and hi + w not in clean:
            clean = clean.replace(w, hi + w + WHITE)
    return clean


_LOL_ATOMIC_TERMS = (
    "厄薩斯", "姍娜", "凱能", "李星", "安妮", "悟空", "蒙多",
    "加里歐", "阿璃", "凱特琳", "拉克絲", "塔莉雅", "卡莎碧雅", "石化控場", "奧莉安娜", "阿祈爾", "賽勒斯", "凱莎", "巴龍", "巴龍池", "巴龍效果",
    "2打4", "1打2", "1打5", "3比0", "3比1", "3比2", "5冠王", "五冠王", "五座冠軍",
    "奢侈稅", "豪華稅", "薪資帽", "祖父條款", "忠誠條款", "星級條款",
    "反毒奶", "超級兔子人", "世紀內戰", "懷疑人生", "單方面", "霸凌",
    "韓服", "菁英", "排位", "讀取", "傻眼", "撞到", "手滑", "聯手",
    "追殺", "秒殺", "怒吼", "崩潰", "苦笑", "竟然", "對面", "自家",
    "隊友", "打野", "下路", "中路", "上路", "輔助", "戰隊", "豪門",
    "轉會", "官宣", "世界賽", "冠軍", "不敗神話", "青春風暴", "沒法玩",
    "隊內語音", "冠軍語音", "雞皮疙瘩", "生死戰", "生死團", "空降", "開團",
    "執行力", "名場面", "神操作", "世界級", "歐美賽評", "知名賽評", "賽評",
    "壓制力", "對線期", "防禦塔", "鍍層", "吃到飽", "黑科技", "熊博士",
    "大優勢", "經濟領先", "沒衝動", "沒有衝動", "禁錮", "夾子", "爆頭",
    "慶功飯堂夜", "飯堂夜", "慶功宴", "抗議卡車", "卡車", "臉垮", "散夥飯", "疊甲", "聖槍哥", "毛毛", "夏安", "丹尼",
    "黃仁勳", "輝達", "台指期", "夜盤", "台積電", "馬斯克", "川普", "白宮", "緊箍咒", "國安風險", "法遵長", "董事會", "董事長", "漲停", "供應鏈", "關鍵人", "婚外情", "連署", "貝森特",
    "訂閱", "下一集", "拆解", "更多",
)

# 不應單獨落單成一組的單字連接詞／助詞
_WEAK_SOLO = set("和跟與及在的了嗎呢啊呀吧嘛上中裡內把被讓對到從配站")


def _smart_tokenize(text: str, keep: list[str] | None = None) -> list[str]:
    """中英混合安全斷詞：英文字母／數字／選手 ID（如 Faker、BLG、Reddit、GEN.G、65%）絕對視為不可切割的原子單位，
    絕不交給 jieba 或字元長度硬切，徹底根治『到Fak』『問到B』『us根本沒』等英文斷字問題。
    """
    text = text.replace("\n", "").replace("*", "")
    extra = [w for w in (keep or []) if w] + list(_LOL_ATOMIC_TERMS)
    try:
        import logging
        import jieba
        jieba.setLogLevel(logging.ERROR)
        for w in extra:
            if not re.fullmatch(r"[A-Za-z0-9.'+\-%]+", w):
                jieba.add_word(w, freq=10 ** 6)
        has_jieba = True
    except ImportError:
        has_jieba = False

    # 先把所有英數單字／縮寫／百分比／帶點號 ID 完整切出來保護，只對純中文區段做 jieba 斷詞
    atom_pat = re.compile(r"([A-Za-z0-9]+(?:[.'+\-][A-Za-z0-9]+)*%?)")
    raw_tokens: list[str] = []
    for seg in atom_pat.split(text):
        if not seg:
            continue
        if atom_pat.fullmatch(seg):
            raw_tokens.append(seg)
        elif has_jieba:
            raw_tokens.extend(jieba.lcut(seg))
        else:
            raw_tokens.extend(list(seg))

    # 英文字之間的空格要保留（「I say」不能變「Isay」）；其他空白丟掉
    keep_toks: list[str] = []
    for i, t in enumerate(raw_tokens):
        if t.isspace():
            prev = keep_toks[-1] if keep_toks else ""
            nxt = next((x for x in raw_tokens[i + 1:] if not x.isspace()), "")
            if prev and nxt and re.search(r"[A-Za-z0-9]$", prev) and re.match(r"[A-Za-z0-9]", nxt):
                keep_toks.append(" ")
            continue
        keep_toks.append(t)
    return keep_toks


def word_pieces(text: str, keep: list[str] | None = None) -> list[str]:
    """逐詞字幕用：把一句切成 2–5.5 個全形字一組。所有英文單字／選手 ID／數字與中文詞彙均保持完整不切半。"""
    if "｜" in text:   # 2026-12-02：plan 可用全形「｜」手動指定逐詞斷點（斷在語意邊界，統籌要求）
        return [p for p in (x.strip() for x in text.split("｜")) if p]
    keep_toks = _smart_tokenize(text, keep)
    out: list[str] = []
    cur = ""
    for tok in keep_toks:
        # 標點（含「」『』）黏在前一個字上，不單獨成一組
        if re.fullmatch(r"[，。！？、；：,.!?;:」』）)…—~～]+", tok):
            cur += tok
            continue
        is_latin = bool(re.fullmatch(r"[A-Za-z0-9.'+\-%]+", tok))
        max_w = 5.6 if is_latin else 5.2
        # 若加上下一個完整詞（特別是英文 ID）會超寬，先換新組，絕不硬切英文
        if cur and cur.strip() and text_width(cur + tok) > max_w and not re.fullmatch(r"[「『（(]+", cur.strip()[-1:]):
            out.append(cur)
            cur = ""
        if tok == " " and not cur:
            continue
        cur += tok
    if cur.strip():
        # 最後剩單一中文字（不含獨立英文 ID）且併入不超寬時，併進前一組避免孤字
        if out and text_width(cur) <= 1.1 and not re.search(r"[A-Za-z0-9]", cur) and text_width(out[-1] + cur) <= 6.2:
            out[-1] += cur
        else:
            out.append(cur)
    # 避免單字連接詞／助詞（如「和」「跟」「在」）獨立成一張卡：優先併給後面較自然（例如「和ShowMaker」）
    merged: list[str] = []
    i = 0
    while i < len(out):
        p = out[i].strip()
        if len(p) == 1 and p in _WEAK_SOLO:
            if i + 1 < len(out):
                out[i + 1] = p + out[i + 1].lstrip()
                i += 1
                continue
            elif merged:
                merged[-1] += p
                i += 1
                continue
        if p:
            merged.append(p)
        i += 1
    return merged


# 跳字的顏色：消息等級（轉會、新聞整理用）或自訂 RGB 色碼。回傳 ASS 用的 BGR。
CALLOUT_COLORS = {"official": "00C853", "report": "FFD600", "rumor": "FF4D4D",
                  "green": "00C853", "yellow": "FFD600", "red": "FF4D4D", "white": "FFFFFF", "cyan": "00E5FF"}


def callout_color(name: str | None) -> str | None:
    if not name:
        return None
    rgb = CALLOUT_COLORS.get(str(name).lower(), str(name).lstrip("#").removeprefix("0x"))
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", rgb):
        raise RuntimeError(f"跳字顏色看不懂：{name}（可用 {', '.join(CALLOUT_COLORS)} 或 RRGGBB）")
    return (rgb[4:6] + rgb[2:4] + rgb[0:2]).upper()


def write_ass(path: Path, events: list[tuple[float, float, str]], margin_v: int,
              callouts: list | None = None, callout_y: int = 700, emphasis: list[str] | None = None,
              sub_top: int | None = None, look: dict | None = None, word_y: int = 1300,
              sub_size: int = 64) -> int:
    """events：成品時間軸上的字幕 (起, 訖, 文字)。callouts：畫面中央跳出來的大字 (起, 訖, 文字)。

    sub_top 有給時，字幕改成從那個 y 往下排（放在影片下方的模糊區），否則貼著影片下緣內側。
    look 決定字體、字幕形式（outline／box／word）與強調色；word 模式的字幕位置由 word_y 決定。
    """
    look = look or LOOKS["classic"]
    font, accent, mode = look["font_name"], look["accent"], look["sub"]
    align = 2
    if sub_top is not None:
        align, margin_v = 8, sub_top
    border = "3,10,0" if mode == "box" else "1,5,3"     # BorderStyle, Outline, Shadow（外框＋柔和陰影，貼進畫面）
    outline_c = "&H50000000" if mode == "box" else "&H00000000"
    primary = "&H00FFFFFF"
    if mode == "plate":   # editorial：白底黑字（BorderStyle 3 的底色用 OutlineColour）
        border, outline_c, primary = "3,9,0", "&H00F4F4F4", "&H00141414"
    pop_accent = look.get("pop_accent", accent)
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Default,{font},{sub_size},{primary},{primary},{outline_c},&HA0000000,-1,0,0,0,100,100,0,0,"
            f"{border},{align},60,60,{margin_v},1\n"
            f"Style: Word,{font},112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,"
            "1,10,4,5,40,40,0,1\n"
            f"Style: Pop,{font},104,&H00{pop_accent},&H00{pop_accent},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,"
            "1,9,3,5,40,40,0,1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    lines = []
    for ev in events:
        s, e, text = ev[:3]
        ct = ev[3] if len(ev) > 3 else None     # 旁白字幕帶著每個字的實際發音時間
        if e - s < 0.05:
            continue
        if mode == "word":
            # 逐詞跳出：一次只顯示 2–4 個字，放大彈出；強調詞整組變色
            pieces = word_pieces(str(text), emphasis)
            sizes = [len(norm_chars(p)) for p in pieces]
            spans = []
            if ct and sum(sizes) == len(ct) and all(sizes):   # 有逐字時間：每組字在它被念出來的那一刻跳出
                i = 0
                for n in sizes:
                    spans.append([max(ct[i][0] - 0.05, s), e])
                    i += n
                for a, b in zip(spans, spans[1:]):
                    a[1] = b[0]
            else:                                             # 沒有（原片字幕）：依字數平均分配
                chars = sum(len(p) for p in pieces) or 1
                cur = s
                for p in pieces:
                    dur = (e - s) * len(p) / chars
                    spans.append([cur, cur + dur])
                    cur += dur
            for p, (a, b) in zip(pieces, spans):
                hot = any(w and (w in p or p in w) for w in (emphasis or [])) or "*" in p
                col = (r"\c&H" + accent + "&") if hot else ""
                tag = (rf"{{\pos({W // 2},{word_y}){col}\fscx70\fscy70\t(0,70,\fscx112\fscy112)"
                       r"\t(70,140,\fscx100\fscy100)}")
                lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Word,,0,0,0,,{tag}"
                             + p.replace("*", "").replace("{", "(").replace("}", ")"))
            continue
        # 字幕出現時輕微放大再回彈
        pop = r"{\fad(50,0)\fscx90\fscy90\t(0,110,\fscx104\fscy104)\t(110,190,\fscx100\fscy100)}"
        lines.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Default,,0,0,0,,{pop}"
                     + ass_text(text, emphasis or [], accent, "141414" if mode == "plate" else None))
    for c in callouts or []:
        s, e, text = c[:3]
        col = callout_color(c[3] if len(c) > 3 else None)
        tint = (r"\1c&H" + col + "&") if col else ""
        # 第 5 欄：這張跳字的高度（畫面高度的比例 0–1，例如 0.15＝上方、0.8＝下方），用來避開臉
        cy = int(H * float(c[4])) if len(c) > 4 and c[4] is not None else callout_y
        pop = (rf"{{\pos({W // 2},{cy}){tint}\fad(40,140)\fscx40\fscy40\t(0,130,\fscx118\fscy118)"
               r"\t(130,230,\fscx100\fscy100)}")
        lines.append(f"Dialogue: 1,{ass_time(float(s))},{ass_time(float(e))},Pop,,0,0,0,,{pop}"
                     f"{ass_text(text, [], col or pop_accent)}")
    path.write_text(head + "\n".join(lines) + "\n", encoding="utf-8-sig")
    return len(lines)


def norm_chars(text: str) -> str:
    """只留下會被念出來的字（去掉標點、空白、強調用的 *），用來把字幕對到語音的逐詞時間。"""
    return re.sub(r"[\W_]", "", str(text))


def char_times(say: str, words: list[tuple[float, float, str]]) -> list[tuple[float, float]] | None:
    """把語音合成回報的逐詞時間攤到旁白的每個字上。回傳 norm_chars(say) 每個字的 (起, 訖)；對不起來時回傳 None。"""
    target = norm_chars(say)
    if not target or not words:
        return None
    times: list[tuple[float, float] | None] = [None] * len(target)
    ptr = hit = 0
    for a, b, w in words:
        w = norm_chars(w)
        if not w:
            continue
        pos = target.find(w, ptr)
        if pos < 0 or pos - ptr > 6:
            continue
        step = (b - a) / len(w)
        for i in range(len(w)):
            times[pos + i] = (a + i * step, a + (i + 1) * step)
        ptr, hit = pos + len(w), hit + len(w)
    if hit < len(target) * 0.7:
        return None
    # 沒對到的字：夾在前後已知的時間中間
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), words[0][0])
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.15)
            times[i] = (prev, max(nxt, prev))
    return times


def say_events(say: str, words: list[tuple[float, float, str]], at: float, dur: float) -> list[tuple]:
    """旁白的字幕事件 (起, 訖, 文字, 每個字的時間)。時間來自語音合成的逐詞時間，字幕才會和聲音同步；
    拿不到逐詞時間時退回「依字數平均分配」。"""
    chunks = split_say(say)
    times = char_times(say, words)
    if times is None or sum(len(norm_chars(c)) for c in chunks) != len(times):
        end = (words[-1][1] + 0.1) if words else dur     # 語音檔結尾有將近 1 秒的空白，不能算進去
        chars = sum(len(c) for c in chunks) or 1
        out, cur = [], at + (words[0][0] if words else 0.0)
        span = end - (words[0][0] if words else 0.0)
        for c in chunks:
            d = span * len(c) / chars
            out.append((cur, cur + d, c, None))
            cur += d
        return out
    out, i = [], 0
    for c in chunks:
        n = len(norm_chars(c))
        if not n:
            continue
        ct = [(at + a, at + b) for a, b in times[i:i + n]]
        nxt = at + times[i + n][0] if i + n < len(times) else None
        end = ct[-1][1] + 0.25
        if nxt is not None:     # 字幕停到下一句開口為止；中間停頓太久就先收掉
            end = nxt - 0.05 if nxt - ct[-1][1] < 0.6 else ct[-1][1] + 0.3
        out.append((max(ct[0][0] - 0.05, 0.0), end, c, ct))
        i += n
    return out


def split_say(text: str) -> list[str]:
    """把旁白切成字幕用的短句（依標點；超過 14 個全形字時，只在『完整詞／完整英文單字』邊界對半切，絕不把英文 ID 切半）。"""
    out: list[str] = []
    # 只依標點與換行斷句（保留英文片語中的空白，避免把 "GEN G" 或英文短語拆碎）
    for part in re.split(r"[，。！？、；：!?;:\r\n]+|(?<![A-Za-z0-9])[.,]+|[.,]+(?![A-Za-z0-9])", text):
        part = part.strip()
        if not part:
            continue
        while text_width(part) > 14:
            toks = _smart_tokenize(part)
            if len(toks) <= 1:
                break
            half = text_width(part) / 2.0
            best_idx, best_diff, acc = 1, 1e9, 0.0
            for idx in range(1, len(toks)):
                acc += text_width(toks[idx - 1])
                if toks[idx] == " ":
                    continue
                diff = abs(acc - half)
                if diff < best_diff:
                    best_diff, best_idx = diff, idx
            left = "".join(toks[:best_idx]).strip()
            right = "".join(toks[best_idx:]).strip()
            if not left or not right:
                break
            out.append(left)
            part = right
        if part:
            out.append(part)
    return out


# ---------- 設定 ----------

# 視覺風格（look）：同一個頻道不能每支都長一樣。plan 用 "look": "<名稱>" 指定；沒指定時依標題輪替。
# 欄位：layout（預設版面）、font（字體檔）、font_name（字幕用的字體名稱）、
#       title_mode（persistent 全程顯示／intro 只在開頭幾秒）、title_color、title_accent（最後一行的顏色）、
#       title_box（標題底色，None＝描邊字）、title_bar（整條橫幅底色）、bg（blur 霧化原片／或 0xRRGGBB 純色）、
#       sub（outline 白字黑邊／box 黑底白字／word 逐詞跳出的大字）、accent（字幕強調色，ASS 的 BGR）、bar（進度條顏色）
# 字幕字體（plan 的 sub_font）：檔案, 字體家族名。除 kai（Windows 內建標楷體）外都是 SIL OFL 開源字體，授權檔在 assets/fonts/
SUB_FONTS = {
    "kai": ("C:/Windows/Fonts/kaiu.ttf", "DFKai-SB"),
    "wenkai": ("assets/fonts/LXGWWenKaiTC-Medium.ttf", "LXGW WenKai TC Medium"),
    "huninn": ("assets/fonts/jf-openhuninn-2.1.ttf", "jf-openhuninn-2.1"),
    "iansui": ("assets/fonts/Iansui-Regular.ttf", "Iansui"),
    "rounded": ("assets/fonts/GenSenRounded2TW-H.otf", "GenSenRounded2 TW H"),
    "pixel": ("assets/fonts/Cubic_11.ttf", "Cubic 11"),
}

LOOKS = {
    "classic": {"layout": "zoom", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
                "title_mode": "persistent", "title_color": "white", "title_accent": "0xFFE000", "title_box": None,
                "title_bar": None, "bg": "blur", "sub": "outline", "accent": "00E0FF", "bar": "0xFFE000"},
    "impact": {"layout": "fill", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
               "title_mode": "intro", "title_color": "black", "title_accent": "black", "title_box": "0xFFE000",
               "title_bar": None, "bg": "blur", "sub": "word", "accent": "00E0FF", "bar": None},
    "news": {"layout": "zoom", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
             "title_mode": "persistent", "title_color": "white", "title_accent": "white", "title_box": None,
             "title_bar": "0xC8102E", "bg": "0x0E1116", "sub": "outline", "accent": "5050FF", "bar": "0xC8102E"},
    "meme": {"layout": "zoom", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
             "title_mode": "persistent", "title_color": "black", "title_accent": "black", "title_box": None,
             "title_bar": "white", "bg": "0x000000", "sub": "outline", "accent": "00E0FF", "bar": None},
    "elegant": {"layout": "zoom", "font": "C:/Windows/Fonts/NotoSerifTC-VF.ttf", "font_name": "Noto Serif TC",
                "title_mode": "persistent", "title_color": "0xF5E9D0", "title_accent": "0xE8B86D", "title_box": None,
                "title_bar": None, "bg": "0x14181F", "sub": "outline", "accent": "6DB8E8", "bar": "0xE8B86D"},
    # 2026-12-13 editorial（學對標頻道峽谷韓流）：沒有標題帶、白底黑字字幕（人名紅色）、深藍底、淡入換場
    "editorial": {"layout": "fill", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
                  "title_mode": "none", "title_color": "white", "title_accent": "white", "title_box": None,
                  "title_bar": None, "bg": "0x10121A", "sub": "plate", "accent": "3D26D7", "pop_accent": "4AB0E2",
                  "bar": None},
    "pop": {"layout": "fill", "font": "C:/Windows/Fonts/msjhbd.ttc", "font_name": "Microsoft JhengHei",
            "title_mode": "intro", "title_color": "white", "title_accent": "white", "title_box": "0xFF2D75",
            "title_bar": None, "bg": "blur", "sub": "word", "accent": "752DFF", "bar": "0xFF2D75"},
}


def settings(item: dict, cfg: dict) -> dict:
    """優先順序：plan 項目 > look 的預設 > 類別風格 > 全域預設。"""
    style = {}
    if item.get("style"):
        if item["style"] not in cfg["categories"]:
            raise RuntimeError(f"未知的 style：{item['style']}（可用：{', '.join(cfg['categories'])}）")
        style = cfg["categories"][item["style"]]["style"]
    mode = item.get("mode") or "highlight"
    if mode not in ("highlight", "narrated"):
        raise RuntimeError(f"未知的 mode：{mode}")
    looks = {**LOOKS, **cfg.get("looks", {})}
    name = item.get("look") or style.get("look") or "classic"
    if name not in looks:
        raise RuntimeError(f"未知的 look：{name}（可用：{', '.join(looks)}）")
    look = {**LOOKS["classic"], **looks[name], "name": name}
    return {"look": look,
            "layout": item.get("layout") or look.get("layout") or style.get("layout") or cfg["layout"],
            "zoom": float(item.get("zoom") or style.get("zoom") or cfg["zoom"]),
            "mode": mode,
            "bgm": item.get("bgm") or style.get("bgm") or cfg.get("default_bgm", "none"),
            "transition": item.get("transition") or style.get("transition") or "flash",
            "auto_motion": item.get("auto_motion", style.get("auto_motion", False)),
            "progress_bar": item.get("progress_bar", cfg.get("progress_bar", False)),
            "voice": item.get("voice") or cfg.get("tts_voice", "zh-TW-HsiaoChenNeural"),
            "rate": item.get("rate") or cfg.get("tts_rate", "+8%")}


def segments_of(item: dict) -> list[dict]:
    if item.get("segments"):
        segs = [dict(s) for s in item["segments"]]
        for k, s in enumerate(segs, 1):
            if s.get("image"):   # 圖檔片段：長度由 seconds 決定
                s["start"] = 0.0
                s["end"] = float(s.get("seconds") or 0)
            if s.get("start") is None or s.get("end") is None or float(s["end"]) <= float(s["start"]):
                raise RuntimeError(f"第 {k} 個片段的 start／end 不正確")
        return segs
    if item.get("end"):
        return [{"start": float(item.get("start") or 0), "end": float(item["end"])}]
    if item.get("style"):
        raise RuntimeError("長影片素材必須指定 segments（或 start 與 end）")
    return [{"start": None, "end": None}]  # 整支短素材（Twitch clip）


def pick_bgm(mood: str, key: str) -> Path | None:
    if mood in (None, "", "none"):
        return None
    if "/" in mood:   # 指定曲目："calm/Inspired"
        p = ASSETS / "bgm" / (mood if mood.endswith(".mp3") else mood + ".mp3")
        if not p.exists():
            raise RuntimeError(f"找不到配樂檔：{p}")
        return p
    files = sorted((ASSETS / "bgm" / mood).glob("*.mp3"))
    if not files:
        raise RuntimeError(f"找不到配樂：assets/bgm/{mood}/（可用：{', '.join(p.name for p in (ASSETS / 'bgm').iterdir() if p.is_dir())}）")
    return files[int(hashlib.md5(key.encode("utf-8")).hexdigest(), 16) % len(files)]


def _load_pronunciation_map() -> dict[str, str]:
    """載入 AI 配音發音校正詞典（assets/tts_pronunciation.json），讓韓式羅馬拼音與縮寫唸法正確，同時保留字幕英文 ID。"""
    p = ASSETS / "tts_pronunciation.json"
    if not p.exists():
        return {}
    data = read_json(p, {})
    mp: dict[str, str] = {}
    for sec in ("players", "teams_and_terms"):
        if isinstance(data.get(sec), dict):
            mp.update({str(k): str(v) for k, v in data[sec].items()})
    return mp


def _apply_pronunciation(text: str) -> tuple[str, list[tuple[str, str]]]:
    """回傳 (供 TTS 朗讀的文字, 依序替換清單 [(朗讀詞, 字幕顯示原詞)])。
    若替換結果為純中文（如 Siwoo→西烏、Keria→凱瑞亞），自動移除其前後與中文字之間的多餘空白，避免 Edge-TTS 出現不自然的卡頓斷句。
    """
    mp = _load_pronunciation_map()
    if not mp:
        return text, []
    keys = sorted(mp.keys(), key=len, reverse=True)
    pat = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(k) for k in keys) + r")(?![A-Za-z0-9])")
    repls: list[tuple[str, str]] = []

    def sub(m: re.Match) -> str:
        orig = m.group(1)
        spoken = mp[orig]
        repls.append((spoken, orig))
        return spoken

    spoken_text = pat.sub(sub, text)
    # 清除中文字與中文字之間殘留的半形空白（例如 "凱瑞亞 以為" -> "凱瑞亞以為"），徹底修正 AI 斷句卡頓
    spoken_text = re.sub(r"([\u4e00-\u9fff])[ \t]+([\u4e00-\u9fff])", r"\1\2", spoken_text)
    spoken_text = re.sub(r"([\u4e00-\u9fff])[ \t]+([\u4e00-\u9fff])", r"\1\2", spoken_text)
    return spoken_text, repls


def _restore_subtitle_words(words: list[tuple[float, float, str]], repls: list[tuple[str, str]]) -> list[tuple[float, float, str]]:
    """將 TTS 回傳的逐詞時間表中被音譯的詞還原回官方英文 ID，確保畫面字幕顯示 Siwoo／Zeus／Kiin 而非音譯漢字。"""
    if not repls or not words:
        return words
    out: list[tuple[float, float, str]] = []
    i, r_idx = 0, 0
    while i < len(words):
        if r_idx < len(repls):
            target = repls[r_idx][0].replace(" ", "")
            orig = repls[r_idx][1]
            # 11-29：中文念法替換（例：還沒→還梅）常被 TTS 併進前後詞（「名單還梅」），整詞比對不到 → 詞內直接換回
            tok = words[i][2].replace(" ", "")
            if len(tok) > len(target) and target in tok:
                out.append((words[i][0], words[i][1], tok.replace(target, orig, 1)))
                i += 1
                r_idx += 1
                continue
            acc = ""
            matched = False
            for j in range(i, min(i + 8, len(words))):
                acc += words[j][2].replace(" ", "")
                if acc == target:
                    out.append((words[i][0], words[j][1], orig))
                    i = j + 1
                    r_idx += 1
                    matched = True
                    break
                if not target.startswith(acc):
                    break
            if matched:
                continue
        out.append(words[i])
        i += 1
    return out


def tts(text: str, path: Path, voice: str, rate: str) -> list[tuple[float, float, str]]:
    """合成語音存成 path，回傳逐詞時間 [(起, 訖, 詞)]（秒，相對語音檔開頭），字幕靠它和聲音對齊。"""
    import edge_tts

    spoken_text, repls = _apply_pronunciation(text)

    async def run(r: str) -> list[tuple[float, float, str]]:
        audio, words = bytearray(), []
        async for ch in edge_tts.Communicate(spoken_text, voice, rate=r, boundary="WordBoundary").stream():
            if ch["type"] == "audio":
                audio.extend(ch["data"])
            elif ch["type"] == "WordBoundary":
                a = ch["offset"] / 1e7
                words.append((a, a + ch["duration"] / 1e7, ch["text"]))
        path.write_bytes(bytes(audio))
        return _restore_subtitle_words(words, repls)

    import time

    # 2026-12-04：zh-TW-YunJheNeural 伺服器時好時壞，同一語速可能連續 NoAudioReceived，換 ±1% 常常就有聲音。
    # 先用原語速重試，再輪流微調 ±1%（聽感不變），不換聲音；全部失敗才報錯。
    def nudge(r: str, d: int) -> str:
        m = re.fullmatch(r"([+-]?\d+)%", r.strip())
        return f"{int(m.group(1)) + d:+d}%" if m else r

    tries = [rate, rate, nudge(rate, -1), nudge(rate, 1), rate, nudge(rate, -1), nudge(rate, 1), rate]
    last = None
    for k, r in enumerate(tries):
        try:
            if path.exists():
                path.unlink()
            # 12-04：伺服器有時不回應也不報錯，整支卡住 47 分鐘 → 每次最多等 45 秒
            words = asyncio.run(asyncio.wait_for(run(r), timeout=45))
            if path.exists() and path.stat().st_size > 1000:
                if r != rate:
                    print(f"  ⚠️ {voice} 在 {rate} 沒有聲音，改用 {r}（第 {k + 1} 次）")
                return words
        except Exception as e:  # 網路服務偶爾失敗（No audio received、連不上），等一下再試
            last = e
        time.sleep(1.5 + k)
    raise RuntimeError(f"語音合成失敗（{voice} {rate}±1%，{len(tries)} 次）：{last}")


# ---------- 版面 ----------

def geometry(info: dict, layout: str, zoom: float, focus: float = 0.5, focus_y: float = 0.5) -> dict:
    """算出前景的縮放尺寸與裁切。focus 是左右裁切時要保留的中心位置（0＝最左、0.5＝中央、1＝最右）。

    layout：fit（完整畫面）／zoom（放大、裁左右，上下留霧化背景）／fill（滿版直式，橫式影片只留中間約三分之一寬）。
    橫式畫布（16:9）：fit／fill＝完整畫面置中；zoom＝放大 zoom 倍後裁成整個畫面，focus／focus_y 決定推近到哪裡。
    """
    if layout not in ("fit", "zoom", "fill"):
        raise RuntimeError(f"未知的 layout：{layout}（可用：fit／zoom／fill）")
    fo, fy = min(max(float(focus), 0.0), 1.0), min(max(float(focus_y), 0.0), 1.0)
    s = min(W / info["w"], H / info["h"])
    if W > H:
        if layout == "zoom":
            s *= max(zoom, 1.0)
        sw, sh = int(info["w"] * s / 2) * 2, int(info["h"] * s / 2) * 2
        cw, ch = min(sw, W), min(sh, H)
        return {"sw": sw, "sh": ch, "ch": ch, "full_h": sh, "cw": cw, "vertical": False, "land": True,
                "fill": False, "focus": fo, "focus_y": fy, "fg_y": (H - ch) // 2}
    vertical = info["h"] >= info["w"]
    fill = layout == "fill" and not vertical
    if fill:
        s = H / info["h"]
    elif layout == "zoom" and not vertical:
        s = min(s * zoom, H * 0.62 / info["h"])
    sw, sh = int(info["w"] * s / 2) * 2, int(info["h"] * s / 2) * 2
    return {"sw": sw, "sh": sh, "ch": sh, "full_h": sh, "cw": min(sw, W), "vertical": vertical or fill, "fill": fill,
            "focus": fo, "focus_y": 0.0,
            "fg_y": 0 if fill else (H - sh) // 2 + (0 if vertical else 50)}


def render_segment(src: Path, out: Path, work: Path, g: dict, info: dict, start: float, length: float,
                   mute: bool, speed: float = 1.0, fx: str | None = None, intro: str | None = None,
                   cover: float = 0.0, bg: str = "blur", still: bool = False, vol: float = 1.0) -> None:
    """把一個片段合成到畫布（W x H，背景＋前景），統一成 30fps／48kHz 立體聲，方便無損接合。
    bg：blur＝把原片放大霧化當背景；或 0xRRGGBB＝純色背景。still：src 是圖檔，停留 length 秒、無聲。

    speed：播放速度（0.5 慢動作～2.0 快轉）。fx：zoomin／zoomout（緩慢推近／拉遠）。
    intro：這一段開頭的轉場，flash（白閃）／dip（黑場淡入）／None（硬切）。
    """
    sw, full_h, cw, sh = g["sw"], g["full_h"], g["cw"], g["ch"]
    fo, fy = g.get("focus", 0.5), g.get("focus_y", 0.0)
    crop = f"scale={sw}:{full_h},crop={cw}:{sh}:(iw-{cw})*{fo}:(ih-{sh})*{fy}"
    if fx in ("zoomin", "zoomout") and not g.get("allow_zoompan"):
        # 2026-12-13 使用者：「畫面晃動的效果刪掉」。zoompan 每格把位置取整數像素，慢推時畫面一抖一抖，
        # 所以推近／拉遠一律停用（畫面靜止，比照對標頻道）。動態改用 tools/mograph.py 的文字淡入。
        fx = None
    if fx in ("zoomin", "zoomout"):
        # 用 zoompan 做推近／拉遠：所有尺寸固定。（逐格改變 scale 尺寸的寫法在拉遠＋滿版時會讓 ffmpeg 崩潰）
        n = max(int(length * 30), 1)
        z = f"1+0.10*on/{n}" if fx == "zoomin" else f"1.10-0.10*on/{n}"
        fg = (f"[b]fps=30,{crop},"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={cw}x{sh}:fps=30[fg]")
    elif fx in (None, "", "none"):
        fg = f"[b]{crop}[fg]"
    else:
        raise RuntimeError(f"未知的 fx：{fx}（可用：zoomin／zoomout）")
    if cover:  # 把原片下緣的內嵌字幕霧化掉（cover 是要蓋掉的高度比例）
        band = max(int(sh * cover / 2) * 2, 16)
        blur = max(2, min(18, band // 4 - 1))   # 霧化半徑不能超過色度平面高度的一半，帶子矮就用小半徑
        fg = fg[:-4] + (f"[f0];[f0]split=2[f1][f2];[f2]crop={cw}:{band}:0:{sh - band},boxblur={blur}:3[f3];"
                        f"[f1][f3]overlay=0:{sh - band}[fg]")
    tail = "setsar=1"
    if speed != 1.0:
        tail += f",setpts=PTS/{speed}"
    tail += ",fps=30"
    if intro == "flash":
        tail += ",fade=t=in:st=0:d=0.22:color=white"
    elif intro == "dip":
        tail += ",fade=t=in:st=0:d=0.3:color=black"
    elif intro == "fade":   # 2026-12-13 editorial：從深藍底淡入（對標頻道換場的做法）
        tail += ",fade=t=in:st=0:d=0.35:color=0x10121A"
    back = ("boxblur=24:4,eq=brightness=-0.14" if bg == "blur"
            else f"drawbox=x=0:y=0:w=iw:h=ih:color={bg}:t=fill")
    fc = (f"[0:v]split=2[a][b];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{back}[bg];"
          f"{fg};[bg][fg]overlay=(W-w)/2:{g['fg_y']}:shortest=1,{tail}[v]")
    # 片段長度對齊到整格（30fps），聲音也剪成完全一樣長；中間檔用無損 PCM 聲音（mkv）。
    # 舊做法用 AAC 中間檔，每段聲音比畫面短約一格、接合處補了 20–35 毫秒數位靜音，ASMR 戴耳機會聽到「喀」（統籌 11-17 審片發現）。
    frames = max(1, round(length / speed * 30))
    dur = frames / 30
    args = (["-loop", "1", "-framerate", "30", "-t", f"{length + 0.1:.3f}", "-i", str(src)] if still
            else ["-ss", f"{start:.3f}", "-t", f"{length + 0.1:.3f}", "-i", str(src)])   # 多讀 0.1 秒，聲音才夠補到整格
    if info["has_audio"] and not mute and not still:
        af = ("aresample=48000,aformat=channel_layouts=stereo" + (f",atempo={speed}" if speed != 1.0 else "")
              + (f",volume={vol:.3f}" if vol != 1.0 else "") + f",apad,atrim=0:{dur:.6f}"
              + f",afade=t=out:st={max(dur - 0.02, 0):.6f}:d=0.02")   # 接點 20 毫秒淡出，硬切換歌不爆音
        fc += f";[0:a:0]{af}[a]"
        args += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]"]
    else:
        args += ["-f", "lavfi", "-t", f"{dur:.6f}", "-i", "anullsrc=r=48000:cl=stereo",
                 "-filter_complex", fc, "-map", "[v]", "-map", "1:a:0"]
    args += ["-frames:v", str(frames), "-t", f"{dur:.6f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
             "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", str(out)]
    run_ff(args, work, "片段合成")


def finish(body: Path, out: Path, work: Path, item: dict, cfg: dict, st: dict, g: dict, total: float,
           sub_events: list, narr: list[tuple[Path, float]], sfx: list[tuple[float, str]],
           bgm: list[tuple[float, Path | None]], callouts: list | None = None,
           cuts: list[tuple[float, float]] | None = None, credits: list[tuple[float, float, str]] | None = None) -> None:
    """加上大標（滑入）、字幕、跳出大字、進度條、來源標示，並把原音、旁白、配樂、音效混在一起。
    bgm：[(成品起秒, 配樂檔或 None)]，換章換曲。credits：[(起, 訖, 出處)]，出處跟著片段換。"""
    look = st["look"]
    land = bool(g.get("land"))
    shutil.copyfile(look["font"], work / "font.ttc")   # 副檔名不影響，ffmpeg 看檔案內容
    lines, size = wrap(item["title"])
    boxed = bool(look["title_box"])
    line_h = int(size * (1.5 if boxed else 1.28))
    fg_y, sh = g["fg_y"], g["sh"]
    block = line_h * len(lines)
    intro = look["title_mode"] == "intro" or land   # 長片的大標只在開頭出現
    if land:   # 長片：大標放下半部、加半透明底（開頭常是數據卡，描邊字會和卡片文字疊在一起）
        ty = int(H * 0.60)
    elif intro:        # 只在開頭出現的大標：放在畫面上方三分之一處
        ty = int(H * 0.22) if g["vertical"] else max(170, fg_y - 60 - block)
    else:
        ty = 180 if g["vertical"] else max(170, fg_y - 60 - block)
    show = f":enable='lt(t,{float(item.get('title_seconds') or 3.2):.1f})'" if intro else ""
    # 2026-12-02：plan 可指定大標高度（title_y，畫面高度比例 0–1）與出現時間（title_start 秒，開頭第一格要露出人臉時用）
    if item.get("title_y") is not None:
        ty = int(H * float(item["title_y"]))
    if item.get("title_start"):
        t0 = float(item["title_start"])
        show = (f":enable='between(t,{t0:.2f},{float(item.get('title_seconds') or 3.2):.1f})'" if intro
                else f":enable='gte(t,{t0:.2f})'")

    vf, last = [], "0:v"
    if look["title_bar"]:   # 整條橫幅底色（新聞條、迷因白條）
        vf.append(f"[{last}]drawbox=x=0:y={ty - 30}:w=iw:h={block + 44}:color={look['title_bar']}:t=fill{show}[vbar]")
        last = "vbar"
    for i, line in enumerate(lines if look["title_mode"] != "none" else []):   # editorial：不畫標題帶
        (work / f"t{i}.txt").write_text(line, encoding="utf-8")
        color = look["title_accent"] if (len(lines) > 1 and i == len(lines) - 1) else look["title_color"]
        if boxed:
            deco = f"box=1:boxcolor={look['title_box']}:boxborderw=22"
        elif land and not look["title_bar"]:
            deco = "box=1:boxcolor=black@0.72:boxborderw=26:borderw=0"
        elif look["title_bar"]:
            deco = "borderw=0"
        else:
            deco = "borderw=9:bordercolor=black"
        # 大標逐行滑入：第二行比第一行晚 0.15 秒（title_anim=false 時第 0 格就完整出現，循環接點才不會閃空）
        d0 = 0.15 * i
        ease = f"min(1,max(0,(t-{d0})/0.3))" if item.get("title_anim", True) is not False else "1"
        vf.append(f"[{last}]drawtext=fontfile=font.ttc:textfile=t{i}.txt:expansion=none:fontsize={size}:"
                  f"fontcolor={color}:{deco}:x=(w-text_w)/2:"
                  f"y='{ty + i * line_h}-36*(1-{ease})':alpha='{ease}'{show}[v{i + 1}]")
        last = f"v{i + 1}"
    below = fg_y + sh + 34
    # 旁白字幕放在影片下方的模糊區（不和原片的內嵌字幕疊在一起）；下方空間不夠時才放回影片內側
    subs_below = st["mode"] == "narrated" and not g["vertical"] and not land and below + 190 <= H - 330
    # 滿版／直式：字幕要高於平台介面（下方說明欄與按鈕），所以離底 440；長片沒有平台介面，貼下緣
    sub_margin = 64 if land else 440 if g["vertical"] else H - (fg_y + sh) + 36
    # 逐詞字幕的位置：滿版放在畫面下方三分之一；一般版面放影片下方（有空間）或影片內側下緣
    if land:
        word_y = int(H * 0.84)
    elif g["vertical"]:
        word_y = int(H * 0.66)
    elif subs_below:
        word_y = below + 110
    else:
        word_y = min(fg_y + int(sh * 0.80), H - 470)
    # 2026-12-02：plan 可覆寫字幕高度（直式素材避臉用）——word_y 是畫面高度比例 0–1，sub_margin 是一般字幕離底像素
    if item.get("word_y") is not None:
        word_y = int(H * float(item["word_y"]))
    if item.get("sub_margin") is not None:
        sub_margin = int(item["sub_margin"])
    sub_look, fontsdir = look, ""
    if item.get("sub_font"):
        if item["sub_font"] not in SUB_FONTS:
            raise RuntimeError(f"未知的 sub_font：{item['sub_font']}（可用：{', '.join(SUB_FONTS)}）")
        fpath, family = SUB_FONTS[item["sub_font"]]
        (work / "fonts").mkdir(exist_ok=True)
        shutil.copyfile(ROOT / fpath if not Path(fpath).is_absolute() else fpath, work / "fonts" / Path(fpath).name)
        sub_look, fontsdir = {**look, "font_name": family}, ":fontsdir=fonts"
    if (sub_events or callouts) and write_ass(work / "subs.ass", sub_events, sub_margin, callouts,
                                              int(H * 0.30) if land else fg_y + int(sh * (0.36 if g["vertical"] else 0.30)),
                                              item.get("emphasis") or [], below if subs_below else None,
                                              sub_look, word_y, int(item.get("sub_size") or 64)):
        vf.append(f"[{last}]ass=subs.ass{fontsdir}[vsub]")
        last = "vsub"
    cx = "(w-text_w)/2"
    if land:
        cx, cy, csize = "w-text_w-32", 26, 28   # 長片：右上角
    elif g["vertical"]:
        cy, csize = H - 400, 30
    elif subs_below:
        cy, csize = fg_y - 46, 30   # 字幕佔了下方，來源標示移到影片上緣外側
    elif below <= H - 400:
        cy, csize = below, 36
    else:
        cy, csize = fg_y + 14, 30
    if item.get("credit_y") is not None and not land:   # 2026-12-02：出處字高度（畫面高度比例 0–1）
        cy = int(H * float(item["credit_y"]))
    # 使用者 2026-12-09：「之後生成的影片中不要寫來源，丟到上傳包、放說明欄」→ 預設不在畫面上打出處；
    # 出處仍完整寫進上傳資訊.txt。舊片要重現時 plan 寫 "credit_on_screen": true。
    runs = [c for c in (credits or [(0.0, total, item["credit"])]) if c[2]] if item.get("credit_on_screen") else []
    for k, (a, b, text) in enumerate(runs):
        (work / f"credit{k}.txt").write_text(f"來源：{text}", encoding="utf-8")
        when = "" if len(runs) == 1 else f":enable='between(t,{a:.2f},{b - 0.01:.2f})'"
        vf.append(f"[{last}]drawtext=fontfile=font.ttc:textfile=credit{k}.txt:expansion=none:fontsize={csize}:"
                  f"fontcolor=white@0.9:borderw=4:bordercolor=black@0.8:x={cx}:y={cy}{when}[vcr{k}]")
        last = f"vcr{k}"
    vf.append(f"[{last}]null[vc]")

    narrated = st["mode"] == "narrated"
    ov = float(item["orig_volume"]) if item.get("orig_volume") is not None else (0.12 if narrated else 1.0)
    inputs = ["-i", str(body)]
    # denoise：輕度降噪（原片底噪明顯時用，例如手機收音的 ASMR）
    dn = "afftdn=nr=12:nf=-50," if item.get("denoise") else ""
    af = [f"[0:a]{dn}volume={ov}[orig]"]
    mix = ["[orig]"]
    idx = 1
    nar_labels = []
    for path, at in narr:
        inputs += ["-i", str(path)]
        af.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(at * 1000)}:all=1,volume=1.5[n{idx}]")
        nar_labels.append(f"[n{idx}]")
        idx += 1
    by_name: dict[str, list[float]] = {}
    for at, name in sfx:
        by_name.setdefault(name, []).append(at)
    # 同一種音效只讀一次再分流（長片有上百個音效，一個一個當輸入會讓指令太長）
    for name, ats in by_name.items():
        p = ASSETS / "sfx" / f"{name}.wav"
        if not p.exists():
            raise RuntimeError(f"找不到音效：{name}（可用：{', '.join(x.stem for x in (ASSETS / 'sfx').glob('*.wav'))}）")
        inputs += ["-i", str(p)]
        outs = "".join(f"[x{idx}_{j}]" for j in range(len(ats)))
        af.append(f"[{idx}:a]asplit={len(ats)}{outs}" if len(ats) > 1 else f"[{idx}:a]anull[x{idx}_0]")
        for j, at in enumerate(ats):
            af.append(f"[x{idx}_{j}]adelay={int(max(at, 0) * 1000)}:all=1,volume={0.55 if name != 'pop' else 0.7}[s{idx}_{j}]")
            mix.append(f"[s{idx}_{j}]")
        idx += 1
    if nar_labels:
        af.append(f"{''.join(nar_labels)}amix=inputs={len(nar_labels)}:normalize=0:duration=longest,"
                  # 補靜音到整支長度：否則最後一句旁白念完，sidechaincompress 就跟著結束，配樂整段消失（統籌 11-16 審片發現）
                  f"apad=whole_dur={total:.2f},asplit=2[nar][nkey]")
        # 壓低配樂的觸發聲＝旁白＋原音：原話段（沒有旁白、原音放大）配樂也會讓位。
        # 一般片段原音只有 0.12 倍，小於門檻，不會觸發（11-18 長片 ShowMaker 原話段被沒壓低的配樂蓋過）
        af[0] = f"[0:a]{dn}volume={ov},asplit=2[orig][okey]"
        af.append("[nkey][okey]amix=inputs=2:normalize=0:duration=first[key]")
        mix.append("[nar]")
    # 配樂分段：每一段從自己的起點播到下一段起點，再多 1 秒和下一首交叉淡化；None＝這段沒有配樂
    pieces = []
    for j, (a, p) in enumerate(bgm):
        b = bgm[j + 1][0] if j + 1 < len(bgm) else total
        if p and b - a > 0.3:
            pieces.append((a, min(b + 1.0, total) if b < total else total, p))
    if pieces:
        vol = (0.40 if narrated else 0.10) * float(item.get("bgm_volume") or 1.0)
        for j, (a, b, p) in enumerate(pieces):
            inputs += ["-stream_loop", "-1", "-i", str(p)]
            d = b - a
            fin = 0.6 if a == 0 else 1.0
            # loop＝循環 Shorts：片尾配樂不淡出，最後一格接回第一格時音量不掉（統籌 11-25：片尾 -27 dB 不利循環）
            fout = (0.08 if item.get("loop") else 1.2) if b >= total else 1.0
            af.append(f"[{idx}:a]atrim=0:{d:.2f},aresample=48000,aformat=channel_layouts=stereo,"
                      f"afade=t=in:d={fin},afade=t=out:st={max(d - fout, 0):.2f}:d={fout},volume={vol:.3f},"
                      f"adelay={int(a * 1000)}:all=1[bm{j}]")
            idx += 1
        chain = (f"{''.join(f'[bm{j}]' for j in range(len(pieces)))}amix=inputs={len(pieces)}:normalize=0:duration=longest"
                 if len(pieces) > 1 else "[bm0]anull")
        if nar_labels:  # 旁白出現時把配樂壓低一點（約 6–7 dB），但仍聽得到；舊設定壓到幾乎無聲，使用者反映單調
            af.append(chain + "[bgraw]")
            af.append("[bgraw][key]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=450[bg]")
        else:
            af.append(chain + "[bg]")
        mix.append("[bg]")
    elif nar_labels:
        af.append("[key]anullsink")
    # loudness：整支響度目標（預設 -14 LUFS；安靜的 ASMR 原片可設 -18～-20，避免底噪被一起拉大）
    target = float(item.get("loudness") or -14)
    # 線性響度：整支只乘一個增益＋限幅，段落之間的音量比例照原樣保留。
    # 動態 loudnorm 會把個別段落拉回平均值，片段的 volume 因此失效（11-18 長片 ShowMaker 段 0.7→0.35 量起來沒變）。
    # 長片、用到 volume、或 plan 寫 "loudnorm": "linear" 時用線性；其他 Shorts 照舊用動態，聲音和以前一樣。
    linear = (W > H or item.get("loudnorm") == "linear"
              or any(isinstance(s, dict) and s.get("volume") for s in item.get("segments") or []))
    af.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first"
              + ("[aout]" if linear else f",loudnorm=I={target:g}:TP=-1.5:LRA=11[aout]"))
    vin = ["-i", str(body), "-i", "mix.wav"]
    if st["progress_bar"] and look["bar"]:  # 畫面下緣的進度條（顏色跟著 look）
        vin += ["-f", "lavfi", "-i", f"color=c={look['bar']}:s={W}x10:r=30"]
        vf.append(f"[vc][2:v]overlay=x='-w+w*t/{total:.2f}':y={min(fg_y + sh - 10, H - 10)}[vout]")
    else:
        vf.append("[vc]null[vout]")

    # 聲音和畫面分兩次合成：同一次合成時，複雜的混音（換章配樂＋多段旁白）會不定時掉 0.5–3 秒聲音、
    # 後面的旁白提早（2026-11-18 長片測試發現：只混聲音 27.20 秒完整，加上畫面變 24.2 秒）。
    # 濾鏡圖寫成檔案再讀（長片的濾鏡圖會超過 Windows 指令長度上限 32,767 字）
    (work / "agraph.txt").write_text(";".join(af), encoding="utf-8")
    if linear:   # 先混成浮點（不削波），量整支響度，再用一個增益＋限幅拉到目標
        run_ff([*inputs, "-/filter_complex", "agraph.txt", "-map", "[aout]", "-t", f"{total:.2f}",
                "-c:a", "pcm_f32le", "-ar", "48000", "premix.wav"], work, "混音")
        r = ffmpeg(["-i", "premix.wav", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], cwd=work)
        found = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr.decode("utf-8", "replace"))
        measured = float(found[-1]) if found else target
        gain = target - measured if measured > -60 else 0.0   # 幾乎無聲時不放大底噪
        run_ff(["-i", "premix.wav", "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false",
                "-c:a", "pcm_s16le", "-ar", "48000", "mix.wav"], work, "響度")
    else:
        run_ff([*inputs, "-/filter_complex", "agraph.txt", "-map", "[aout]", "-t", f"{total:.2f}",
                "-c:a", "pcm_s16le", "-ar", "48000", "mix.wav"], work, "混音")
    (work / "vgraph.txt").write_text(";".join(vf), encoding="utf-8")
    run_ff([*vin, "-/filter_complex", "vgraph.txt", "-map", "[vout]", "-map", "1:a",
            "-t", f"{total:.2f}", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
            str(out)], work, "最終合成")

    ffmpeg(["-ss", f"{min(2.0, total / 2):.2f}", "-i", str(out), "-frames:v", "1", "-q:v", "3",
            str(out.with_name("preview.jpg"))])
    # 檢查圖：上排是每個片段的第一格（轉場結束後），下排是每個片段的最後一格，由左到右依片段順序
    cuts = cuts or [(0.0, total)]
    stamps = [min(o + 0.35, o + ln / 2) for o, ln in cuts] + [max(o + ln - 0.2, o) for o, ln in cuts]
    for k, t in enumerate(stamps):
        ffmpeg(["-ss", f"{t:.2f}", "-i", str(out), "-frames:v", "1", "-vf", "scale=300:-2", "-q:v", "4",
                str(work / f"chk{k}.jpg")])
    ffmpeg(["-i", "chk%d.jpg", "-vf", f"tile={len(cuts)}x2", "-frames:v", "1", "-q:v", "4",
            str(out.with_name("check.jpg"))], cwd=work)


# ---------- 上傳文字 ----------

def upload_info(item: dict, cfg: dict, res: dict) -> str:
    cat = cfg["categories"].get(item.get("style") or "", {})
    tags = item.get("hashtags") or cat.get("hashtags") or cfg["default_hashtags"]
    hashline = " ".join("#" + t.lstrip("#").replace(" ", "") for t in tags)
    yt_title = (item.get("yt_title") or item["title"]).replace("|", " ").replace("\n", " ")
    long_form = W > H
    if not long_form and "#shorts" not in yt_title.lower() and len(yt_title) <= 91:
        yt_title += " #Shorts"
    lol = item.get("style") in (None, "gaming")
    # 2026-12-02：素材用本機檔（stream_stack 等）時，plan 寫 source_url＝原片網址，說明欄才不會印出本機路徑
    src_url = item.get("source_url") or item["url"]
    credits = [f"原出處：{item['credit']}", src_url]
    for c, u in res.get("sources", []):   # 長片：各片段的出處逐一列出
        if re.match(r"^https?://", str(u)) and (c != item["credit"] or u != src_url):
            credits += [f"原出處：{c}", u]
    if res["bgm"]:
        credits.append(f"音樂：{res['bgm']} — Kevin MacLeod (incompetech.com)，CC BY 4.0 授權 "
                       "https://creativecommons.org/licenses/by/4.0/")
    check = [f"長度：{res['seconds']} 秒｜片段數：{res['segments']}｜模式：{res['mode']}"]
    if res["mode"] == "narrated":
        check.append("旁白是 AI 語音合成、講稿為自行撰寫；YouTube 上傳時「變造或合成內容」一項請依實際情況勾選。")
    if res["bgm"]:
        check.append("配樂採 CC BY 授權，說明欄的「音樂：…」那一行必須保留。")
    check.append("上傳前請自己看過、聽過一次；剪輯他人頻道的內容有被檢舉下架的風險"
                 + ("，職業賽事轉播畫面風險更高。" if lol else "。"))
    desc = item.get("description") or ""
    chapters = [f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in res.get("chapters", [])]
    if chapters and not chapters[0].startswith("0:00"):
        chapters.insert(0, "0:00 開場")   # YouTube 章節必須從 0:00 開始
    return "\n".join([
        "【YouTube 長片】" if long_form else "【YouTube Shorts】", f"標題：{yt_title[:100]}", "說明：",
        *([desc] if desc else []), *(["", "章節：", *chapters, ""] if chapters else []),
        *credits, DISCLAIMER_LOL if lol else DISCLAIMER, hashline, "",
        "【TikTok】", "文案：", f"{yt_title.replace(' #Shorts', '')} {hashline}",
        f"（來源：{item['credit']}" + (f"｜音樂：{res['bgm']} — Kevin MacLeod, CC BY 4.0" if res["bgm"] else "") + "）", "",
        "【檢查】", *check, "",
    ])


# ---------- 主流程 ----------

def process(i: int, item: dict, cfg: dict, day_dir: Path) -> dict:
    for k in ("url", "title", "credit"):
        if not item.get(k):
            raise RuntimeError(f"plan 第 {i} 項缺少 {k}")
    set_canvas(item.get("aspect") or "9:16")
    st = settings(item, cfg)
    segs = segments_of(item)
    name = f"{i:02d}_{slug(item['title'])}"
    work = DATA / "work" / name
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    out_dir = (day_dir / item["style"] / name) if item.get("style") else (day_dir / name)
    out_dir.mkdir(parents=True, exist_ok=True)
    mx, mn = cfg["short_max_seconds"], cfg["short_min_seconds"]
    if item.get("max_seconds"):  # 2026-11-27：直式也可由 plan 放寬（Shorts 上限 180 秒）
        mx = float(item["max_seconds"])
    if W > H:
        mx, mn = float(item.get("max_seconds") or 900), 10
    narrated = st["mode"] == "narrated"

    # 1) 逐段下載並合成
    parts, offsets, t, g0, auto = [], [], 0.0, None, False
    for k, seg in enumerate(segs):
        url = seg.get("url") or item["url"]
        still = bool(seg.get("image"))
        part = work / f"part{k}.mkv"
        # 片段快取：設定沒變的片段直接沿用，只重剪改過的（長片 98 段，改一處不必重新下載 40 分鐘；統籌 11-18 要求）
        cpart = None
        if (W > H or REUSE) and seg["start"] is not None:
            img = (Path(seg["image"]) if Path(seg["image"]).is_absolute() else ROOT / seg["image"]) if still else None
            # 本機影片（定格、動畫小檔）重做後路徑不變：把 mtime＋大小放進簽章，避免沿用舊快取（2026-12-09 v6.1 踩到）
            lf = None
            if not still and url and not str(url).startswith(("http://", "https://")):
                lf = Path(url) if Path(url).is_absolute() else ROOT / url
            sig = {"v": 1, "url": None if still else url, "img": str(img) if img else None,
                   "mtime": img.stat().st_mtime if img and img.exists() else None,
                   "local": [lf.stat().st_mtime, lf.stat().st_size] if lf and lf.exists() else None,
                   "start": seg["start"], "end": seg["end"], "canvas": [W, H], "first": k == 0, "odd": k % 2,
                   "seg": {f: seg.get(f) for f in ("layout", "zoom", "focus", "focus_y", "speed", "fx", "transition",
                                                    "cover_subs", "mute", "volume")},
                   "item": {f: item.get(f) for f in ("focus", "focus_y", "cover_subs")},
                   "st": [st["layout"], st["zoom"], st["transition"], st["auto_motion"], st["look"]["bg"]]}
            cpart = PART_CACHE / (hashlib.md5(json.dumps(sig, sort_keys=True, default=str).encode()).hexdigest() + ".mkv")
            if cpart.exists() and cpart.with_suffix(".json").exists():
                shutil.copyfile(cpart, part)
                g0 = g0 or json.loads(cpart.with_suffix(".json").read_text(encoding="utf-8"))
                seg["_speed"] = float(seg.get("speed") or 1.0)
                length = probe(part)["duration"]
                parts.append(part)
                offsets.append((t, length))
                t += length
                continue
        if still:
            src = Path(seg["image"]) if Path(seg["image"]).is_absolute() else ROOT / seg["image"]
            if not src.exists():
                raise RuntimeError(f"第 {k + 1} 個片段的圖檔不存在：{src}")
            if float(seg["end"]) <= 0:
                raise RuntimeError(f"第 {k + 1} 個片段是圖檔，要寫 seconds（停留秒數）")
            info = {**probe(src), "has_audio": False}
            s0, length = 0.0, float(seg["end"])
        elif seg["start"] is None:
            src = download(url, work, None, f"src{k}")
            info = probe(src)
            s0, length = 0.0, info["duration"]
            if length > mx:
                s0, length, auto = loudest_window(src, length, min(mx, 40)), float(min(mx, 40)), True
            seg["start"], seg["end"] = s0, s0 + length
        else:
            src = download(url, work, (float(seg["start"]), float(seg["end"])), f"src{k}")
            info = probe(src)
            s0, length = 0.0, min(float(seg["end"]) - float(seg["start"]), info["duration"])
        if not info["w"]:
            raise RuntimeError(f"第 {k + 1} 個片段沒有影像")
        g = geometry(info, seg.get("layout") or ("fit" if still else st["layout"]), float(seg.get("zoom") or st["zoom"]),
                     float(seg.get("focus", item.get("focus", 0.5))), float(seg.get("focus_y", item.get("focus_y", 0.5))))
        g0 = g0 or g
        speed = float(seg.get("speed") or 1.0)
        if not 0.5 <= speed <= 2.0:
            raise RuntimeError(f"第 {k + 1} 個片段的 speed 必須在 0.5–2.0 之間")
        fx = seg.get("fx")
        # 介紹型影片：沒指定時輪流推近／拉遠，畫面才不會死板。
        # 完整畫面（fit）沒有左右餘裕，推近會裁到貼邊的字，所以不自動套用。
        if fx is None and st["auto_motion"] and g["sw"] > W + 40:
            fx = "zoomin" if k % 2 == 0 else "zoomout"
        intro = None if k == 0 else (seg.get("transition") or st["transition"])
        cover = float(seg.get("cover_subs", item.get("cover_subs") or 0) or 0)
        if not 0 <= cover <= 0.35:
            raise RuntimeError("cover_subs 必須在 0–0.35 之間")
        vol = float(seg.get("volume") or 1.0)
        if not 0 < vol <= 4:
            raise RuntimeError(f"第 {k + 1} 個片段的 volume 必須在 0–4 之間")
        render_segment(src, part, work, g, info, s0, length, bool(seg.get("mute")), speed, fx,
                       None if intro == "cut" else intro, cover, st["look"]["bg"], still, vol)
        seg["_speed"] = speed
        if cpart:
            PART_CACHE.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(part, cpart)
            cpart.with_suffix(".json").write_text(json.dumps(g), encoding="utf-8")
        length = probe(part)["duration"]
        parts.append(part)
        offsets.append((t, length))
        t += length
        if not still:   # 圖檔是使用者的，不能刪
            src.unlink(missing_ok=True)
    total = t
    if total > mx + 0.5:
        raise RuntimeError(f"總長 {total:.1f} 秒超過上限 {mx} 秒")
    if total < mn:
        raise RuntimeError(f"總長只有 {total:.1f} 秒，短於下限 {mn} 秒")

    # 2) 接合
    body = work / "body.mkv"
    if len(parts) == 1:
        body = parts[0]
    else:
        (work / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
        run_ff(["-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "body.mkv"], work, "片段接合")

    # 3) 旁白與字幕
    narr, sub_events, problems = [], [], []
    if narrated:
        if not any(s.get("say") for s in segs):
            raise RuntimeError("narrated 模式至少要有一個片段寫 say（旁白）")
        for k, seg in enumerate(segs):
            say = (seg.get("say") or "").strip()
            if not say:
                continue
            mp3 = work / f"say{k}.mp3"
            words = tts(say, mp3, st["voice"], st["rate"])
            d = probe(mp3)["duration"]
            if words:   # 語音檔結尾有將近 1 秒空白，實際念完的時間以最後一個詞為準
                d = min(d, words[-1][1] + 0.15)
            # 一句旁白可以跨到後面「沒有自己旁白」的片段（一句話配好幾個快切鏡頭）
            span, j = offsets[k][1], k + 1
            while j < len(segs) and not (segs[j].get("say") or "").strip():
                span += offsets[j][1]
                j += 1
            at, room = offsets[k][0] + 0.15, span - 0.2
            if d > room:
                problems.append(f"第 {k + 1} 段旁白念完要 {d:.1f} 秒，可用的畫面只有 {span:.1f} 秒"
                                f"（多 {d - room:.1f} 秒：延長片段，或刪掉約 {int((d - room) * 4) + 1} 個字）")
            narr.append((mp3, at))
            sub_events += say_events(say, words, at, d)
        if problems:
            raise RuntimeError("旁白放不進片段：\n       " + "\n       ".join(problems))
    # 2026-12-02：片段內 subs（時間用這一段素材自己的秒數）只對應到這一段——多段都用本機檔、秒數重疊時用這個
    for seg, (off, length) in zip(segs, offsets):
        sp = seg.get("_speed", 1.0)
        for s, e, text in seg.get("subs") or []:
            a = off + (float(s) - float(seg["start"])) / sp
            b = min(off + (float(e) - float(seg["start"])) / sp, off + length)
            if b > a:
                sub_events.append((max(a, off), b, text))
    for s, e, text in item.get("subs") or []:
        for seg, (off, length) in zip(segs, offsets):
            if float(seg["start"]) <= float(s) < float(seg["end"]):
                sp = seg.get("_speed", 1.0)
                a = off + (float(s) - float(seg["start"])) / sp
                sub_events.append((a, min(off + (float(e) - float(seg["start"])) / sp, off + length), text))
                break

    # 4) 音效與配樂
    sfx = []
    if item.get("auto_sfx", True):
        sfx.append((0.0, "pop"))
        sfx += [(off - 0.2, "whoosh") for off, _ in offsets[1:]]
    sfx += [(float(a), str(n)) for a, n in item.get("sfx") or []]
    # 配樂：整支的預設曲＋片段上寫的換曲點
    bgm = [(0.0, pick_bgm(st["bgm"], item["title"]))]
    for k, (seg, (off, _)) in enumerate(zip(segs, offsets)):
        if seg.get("bgm"):
            p = pick_bgm(seg["bgm"], f"{item['title']}#{k}")
            bgm = [x for x in bgm if x[0] < off] + [(off, p)]
    # 出處：片段沒寫就用整支的 credit；圖檔片段（自己的數據卡）預設不顯示
    credits: list[tuple[float, float, str]] = []
    for seg, (off, length) in zip(segs, offsets):
        c = seg.get("credit", "" if seg.get("image") else item["credit"])
        if credits and credits[-1][2] == c:
            credits[-1] = (credits[-1][0], off + length, c)
        else:
            credits.append((off, off + length, c))
    sources = list(dict.fromkeys((seg.get("credit") or item["credit"], seg.get("url") or item["url"])
                                 for seg in segs if not seg.get("image")))
    chapters = [(off, seg["chapter"]) for seg, (off, _) in zip(segs, offsets) if seg.get("chapter")]

    out = out_dir / ("long.mp4" if W > H else "short.mp4")
    callouts = [list(c) for c in item.get("callouts") or []]
    # 寫在片段上的跳字與音效：時間相對該片段的起點，改片段長度時不必重算
    for seg, (off, length) in zip(segs, offsets):
        c = seg.get("callout")
        if c:
            c = {"text": c} if isinstance(c, str) else c
            a = off + float(c.get("at", 0.3))
            callouts.append([a, min(a + float(c.get("dur", 1.8)), off + length), c["text"], c.get("color"), c.get("y")])
        for s in ([seg["sfx"]] if isinstance(seg.get("sfx"), (str, dict)) else seg.get("sfx") or []):
            s = {"name": s} if isinstance(s, str) else s
            sfx.append((off + float(s.get("at", 0.0)), s["name"]))
    if item.get("auto_sfx", True):
        sfx += [(float(c[0]), "ding") for c in callouts]
    finish(body, out, work, item, cfg, st, g0, total, sub_events, narr, sfx, bgm, callouts, offsets, credits)
    used_bgm = list(dict.fromkeys(p.stem for _, p in bgm if p))
    res = {"name": name, "style": item.get("style"), "file": str(out), "seconds": round(total),
           "segments": len(segs), "mode": st["mode"], "bgm": "、".join(used_bgm) or None,
           "aspect": "16:9" if W > H else "9:16", "sources": sources, "chapters": chapters,
           "start": round(float(segs[0]["start"])), "auto_window": auto, "title": item["title"],
           "credit": item["credit"], "url": item["url"], "id": item.get("id"),
           # 以下是給 learn.py 用的特徵
           "yt_title": item.get("yt_title"), "layout": st["layout"], "zoom": st["zoom"], "look": st["look"]["name"],
           "avg_seg": round(total / len(segs), 1), "callouts": len(callouts),
           "fx": sorted({s.get("fx") for s in segs if s.get("fx")}),
           "speeds": sorted({s["_speed"] for s in segs if s.get("_speed", 1.0) != 1.0}),
           "transition": st["transition"], "narr_chars": sum(len(s.get("say") or "") for s in segs),
           "first_say": next((s["say"] for s in segs if s.get("say")), None)}
    (out_dir / "上傳資訊.txt").write_text(upload_info(item, cfg, res), encoding="utf-8")
    if H > W:   # 2026-12-01 使用者：Shorts 的 Preview 要認真設計，不要隨便截圖 → tools/cover.py（覆蓋 preview.jpg）
        try:
            from cover import build_cover
            build_cover(item, segs, out_dir, st["look"], work / "cover")
        except Exception as e:
            print(f"[封面失敗，暫留截圖 preview.jpg，請用 tools/cover.py 重做] {e}", file=sys.stderr)
    shutil.rmtree(work, ignore_errors=True)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", nargs="?")
    ap.add_argument("--only", help="只處理這些序號，例如 1,3")
    ap.add_argument("--url")
    ap.add_argument("--title")
    ap.add_argument("--credit")
    ap.add_argument("--start", type=float)
    ap.add_argument("--end", type=float)
    ap.add_argument("--reuse", action="store_true", help="Shorts 也用片段快取（長片預設就用），只重剪設定改過的片段")
    args = ap.parse_args()
    global REUSE
    REUSE = args.reuse
    cfg = load_config()

    if args.url:
        if not (args.title and args.credit):
            raise SystemExit("--url 需要同時給 --title 與 --credit")
        items = [{"url": args.url, "title": args.title, "credit": args.credit, "start": args.start, "end": args.end}]
    elif args.plan:
        items = read_json(Path(args.plan), None)
        if not isinstance(items, list):
            raise SystemExit(f"讀不到 plan：{args.plan}")
    else:
        raise SystemExit("請給 plan 檔或 --url")

    only = {int(x) for x in args.only.split(",")} if args.only else None
    # 輸出日期跟著 plan 檔名走（跨午夜重剪才不會跑到隔天的資料夾）
    m = re.match(r"(\d{4}-\d{2}-\d{2})", Path(args.plan).name) if args.plan else None
    day_dir = OUTPUT / (m[1] if m else TODAY)
    existing = len([p for p in day_dir.glob("*") if p.is_dir()]) if (day_dir.exists() and args.url) else 0
    new_used: list[str] = []
    done, failed = [], []
    for i, item in enumerate(items, 1):
        if only and i not in only:
            continue
        n = i + existing
        try:
            res = process(n, item, cfg, day_dir)
            done.append(res)
            # 長影片只記「影片@起點」，同一支影片還能再剪別段；短素材連網址一起記
            new_used += [k for k in ((res["id"],) if res["style"] else (res["id"], res["url"])) if k]
            note = "（自動取聲音最大的一段，請確認有剪到重點）" if res["auto_window"] else ""
            print(f"[完成] {res['name']}  {res['seconds']} 秒｜{res['segments']} 段｜{res['mode']}｜"
                  f"配樂 {res['bgm'] or '無'}{note}\n       {res['file']}")
        except Exception as e:  # 一支失敗不影響其他支
            failed.append((n, item.get("title"), str(e)))
            print(f"[失敗] 第 {n} 項 {item.get('title')}: {e}", file=sys.stderr)
    # 寫入前才重讀，縮短多個子代理同時執行時互相覆蓋的空窗
    used = read_json(DATA / "used.json", [])
    write_json(DATA / "used.json", used + [k for k in new_used if k not in used])

    # 學習紀錄：每剪一支記一筆（重剪會再記一筆，分析時取最後一筆）
    (DATA / "learning").mkdir(parents=True, exist_ok=True)
    with (DATA / "learning" / "produced.jsonl").open("a", encoding="utf-8") as f:
        for d in done:
            f.write(json.dumps({"date": TODAY, **d}, ensure_ascii=False) + "\n")

    log = read_json(day_dir / "manifest.json", [])
    names = {(d["style"], d["name"]) for d in done}
    write_json(day_dir / "manifest.json", [x for x in log if (x.get("style"), x.get("name")) not in names] + done)
    print(f"\n完成 {len(done)} 支、失敗 {len(failed)} 支。成品在 {day_dir}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
