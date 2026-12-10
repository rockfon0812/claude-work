# editor（剪輯部門）— 狀態與經驗（收工時改寫，60 行以內）
更新：2026-12-10 下午（插曲 Shorts：Muse 台灣可用＋邀請碼，待審）
## 進度
- **12-10 Muse 邀請碼 Shorts（待審）**：`output/2026-12-10/knowledge/01_Meta_AI_代理_新手_3_步驟/`，plan `data/plans/2026-12-10_muse.json`，卡片 `data/work/2026-12-10_muse/build.py`（PIL，AI 圖底＋面板）→`data/cards/2026-12-10_muse/`。上傳資訊.txt 手加備選標題＋3 行（重跑會被覆寫）。v1 成品備份 `data/work/2026-12-10_muse/v1_output/`。
- **12-09 研究筆記 No.01 Keria 長片 v2（待複審，9:20、104 段、真實畫面 41%）**：v2 素材下載 `WK/v2/dl2.py`、掃描 `WK/v2/scan2.py`、乾跑 `WK/v2/dry.py`、切點檢查 `WK/v2/edges.py`、熊段對嘴 `WK/v2/drift.py <long.mp4>`。產生器 `data/work/2026-12-09_keria/build.py`（`tts｜cards｜scenes｜bears｜plan｜all`），
  plan `data/plans/2026-12-09_keria-notebook.json`（80 段、約 9:34），卡片 `data/cards/2026-12-09_keria/`，合成片 `WK/clips/`，熊 `WK/bear/`，
  選格 `WK/picks.json`（R26 名牌條、R42 定格圈選），縮圖 `WK/make_thumb.py <outdir>`（A/B/C 三版），音效 `WK/make_sfx.py`→`assets/sfx/notebook/`。
  新工具 `tools/notebook_card.py`（手帳卡片 cards＋場景合成 scene＋demo）。場景圖用擬真版 AI-01～19（插畫版在 assets/scenes/keria_illust/ 不用）。
  上架要在 Studio 勾「經過修改或合成的內容」。配樂新曲放 `assets/bgm/somber/`（不放 calm/，免得 pick_bgm 雜湊改掉別支的選曲）。
- **12-09 kr04 v2 待複看**：`output/2026-12-09/gaming/04_學弟真的訂了_學長卻不相信/`；plan #3 是擱置佔位，不要對 #3 跑 make_short。
- **12-09 繪畫教室長片 v6**：`data/work/2026-12-06_chameleon/build_v6.py`，待複審；已上架短片的畫面字要使用者自己改。
- **12-09 kr02 v2**：`output/2026-12-09/gaming/02_Oner單排狂虧Peyz/`，片段 `build_kr02.py [片段名…]` 可單獨重做。

## 長片手帳風（12-09 Keria 實測）
- 旁白對時：`Row.kw("關鍵字")` 用 TTS 逐詞時間；TTS 回傳的字**沒有標點、有時是替換後念法**（Pyosik→標西克、Keria→Kerrya），比對前兩邊都去標點，原字找不到再用 `_apply_pronunciation` 後的念法找。先跑全部 @關鍵字檢查再算圖（一次掛掉就是 20 分鐘）。
- 快取簽章要含**引用圖檔的修改時間**（同名換圖：插畫版→擬真版）；缺圖的卡片／場景跳過並印 SKIP，不要整批掛掉。
- 場景合成：卡片底圖的起始畫面要是整張卡（舊版先裁 80%，R25 對照卡兩側字被切）；照片／AI 圖才用 0.8 視野留推近空間。
- AI 圖有字：先試裁切（視窗寬＝0.8/z），裁不掉就重生（AI-05 v2＝seed 202，舊圖 WK/ai05/AI-05_v1.png）。
- anim_bear 熊段在 make_short 靜音，旁白由 make_short 重念（edge-tts 同字同聲同速＝同音檔，嘴型對得上）；熊影片裡的 sfx 會被靜音，要搬到 plan 該段 sfx（場景時間＝片段時間）。
- 字卡壓臉：轉播定格上的標籤先抽最後一格看（R43 11/0/5 原放 y0.20 壓到選手臉→改右上 y0.11）；拍立得底下的字會被時間軸條、字幕擋，標籤放上方。
- 手動換行用 Edit 工具改 Python 字串，**不要用 sed 寫 `\n`**（會插入真的換行→SyntaxError）。
- 冷開場「不放配樂」也不能有數位死寂：gap_check 抓到 0–17 秒 0.7–1.1 秒空洞 → 自合成低頻墊底 `notebook/drone.wav` 掛 R01 sfx。腳本要「保留原聲」的段先 listen 確認真的有人聲（R14 只有頒獎音樂→改靜音、說明欄同步改）。
- 熊段快取簽章另存 `bear/<name>.sig`（json 要給 anim_bear 讀，12-09 把簽章寫進 json 害 7 段熊全部算圖失敗、靜默沿用舊檔）。
- 熊段對嘴驗證：成品音訊和 TTS 快取 mp3 做互相關（前段／後段偏移相減＝漂移），HsiaoChen ±1% 重試若落在熊段會漂移，要重算那段。
- Flickr 頁面 curl/urllib 被 reset：用 WebFetch 拿 live.staticflickr.com 原圖網址再 curl；`_n` 小圖網址會 410。
- yt-dlp 同一段不要開兩個行程（.part 被鎖）；`--download-sections` 對長 VOD 會卡死（.part 不長）→ 掃描改用 `WK/v2/scan2.py`（-g 取直連＋ffmpeg 逐格 seek，幾十秒出縮圖表），短影片（<20 分）直接整支下載。

## 工具與版面規則（實測，沿用）
- make_short 的 `subs` 只看秒數不看網址；16:9 長片 item 一定寫 `"layout": "zoom", "zoom": 1.0`。
- 長片片段快取 data/cache/parts 看本機檔 mtime＋大小：同路徑同長度重做要確認 mtime 有變。
- HsiaoChen `+0%` 偶爾回空音訊，tts 會 ±1% 重試（say_check 印警告），回報要寫。
- 一個片段只能一個 callout；跳字放胸口 y 0.62–0.70；畫面字不能有韓文；本機網址不進上傳資訊出處→description 手寫全部出處。
- 子畫面、逐詞字幕、stream_stack、直式 callouts 規則同前（見 12-09 以前版本的 kr04／繪畫教室筆記）。

## 被退回／必守規則
- 統籌 12-08（繪畫教室 v4）：「同一局」「誰被找到」逐格看計時器／擊殺訊息；倒數對 TTS 逐詞時間；排行只放畫面讀得到的數字；字幕以燒錄字幕為準。
- 統籌 12-08（kr02）：說話者標籤以畫面上那張臉為準；拼接原話不可合成一句加引號；不寫誇大詞。
- 統籌 12-05（W50）：預錄段先量短期響度（≥-20 LUFS）；跳字等換景；縮圖大字和畫面人物一致。
- 使用者 12-05：旁白不要太多（短片原聲 ≥80%）；笑點中不插旁白。原聲段對聲音切；不確定說話者就不標名。
- 舊節目標年代；不暗示沒發生的因果；跳字不能比原話強。
- 統籌 12-09（kr04）：本名漢字查不到就不寫；字卡寫絕對年月；標題不替選手點名；冷開場用高潮原聲。
- 統籌 12-09（kr02）：切點 30fps 逐格、離邊界 ≥1 格；字幕起訖對齊燒錄字幕 ≤0.3s；浮水印要入鏡；原片沒拍到的結局不寫。
- 使用者 12-09（繪畫教室 v5）：答案要有證據才框（框被找到後變白的整個區域）；霧化用 inpaint；調亮要在字卡寫。
- 使用者 12-09（Keria）：畫面上不寫來源（全放說明欄）、不寫 credit_on_screen；音效自己合成不下載；配樂只用 Kevin MacLeod；AI 場景要在說明欄與 Studio 揭露。
- 腳本每句要能指到研究包條目；腳本寫的畫面要逐格核對（R02 3575.5 後交叉淡出到別人、R43 是賽後不是推主堡、R14 原音只有頒獎音樂聽不到人聲）。
- **必做（第二次犯：11-28 Zeus 長片、12-09 Keria 長片）：時間軸條／進度條／名條不可放字幕區**。16:9 narrated 字幕在 y≈0.86–0.96H；時間軸條一律放最上緣 0–58px（notebook_card.timeline_strip 已改），其他底部資訊條 ≤0.82H。交件前 sheet 逐格找「字幕壓字」。
- 統籌 12-09（Keria 14/16）：標籤不可截字（R04 寫了 `key[1:]` 吃掉「一」）；手寫字貼上緣要 ≥0.15H（推近會再裁）；AI 圖有字裁不掉就用 genimg.py 新 seed＋no signs 重生，放大檢查無字才用；章節卡一律問句；張嘴無聲的原片 ≤3 秒；留白段墊底噪不留數位死寂；旁白避免歧義數字（「接著連拿三屆」→「一連拿了三屆」）。
- **使用者 12-09（Keria v2，必守）：引言直接講、不強調出處**——旁白不說「他在官方訪談裡說」「受訪說」「在紀錄片裡說」；直接「Keria 說：…」「Faker 的父親說：…」，出處只放說明欄。
- **使用者 12-09（必守）：人物檔案長片真實畫面 40–50%**（官方轉播、官方紀錄片／訪談、Flickr 官方照）；AI 只留童年／網咖／練習生等沒有影像的段落。找素材：LCK 官方 Case Files／官方紀錄片一支就能補十幾段（Keria = -dyK1IYdbMo）；乾跑 `WK/v2/dry.py` 算比例與檔尾超出。T1 一律念「踢萬」（字典鎖定）。
- 交件前必跑 say_check、sheet、gap_check、audio_check、listen --file。

## 全自製 Shorts（12-10 Muse 實測）
- 圖檔片段推近 1.10 倍：內容框要在 0.08–0.80W，推到最大才不會進右側 15%；要抄的字（邀請碼）那張 `fx: none`。
- pop 大標預設約 0.22–0.31H，會壓到卡片上方徽章 → `title_y` 0.085＋`title_anim: false`；卡片徽章不要和大標同字。
- genimg 描述別寫 surfaces/interface 這類含 face 的字（BANNED 會擋）；FLUX 走廊盡頭常生亂碼字，放大看中央再用。
- TTS「AI代理Muse」連寫會被聽成 News → 寫成「AI代理 Muse」（中間空格）；邀請碼寫「X、D、X、G、C、E」，聽寫正確。

## 本輪最好／最差
- 最好（12-10 Muse）：四張 1.15 秒例子卡快切（每格 pop）＋「等等！它會不會亂刷卡？」紅黑轉折卡（riser→boom），沒有影片素材也每 1–5 秒有新資訊。
- 最差（12-10 Muse v1）：第一格只有小大標，沒有大字鉤子；卡片推近後右緣到 0.88W。要先算推近後的邊界，再畫卡片。
