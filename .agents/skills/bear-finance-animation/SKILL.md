---
name: bear-finance-animation
description: >-
  製作「熊博士金融知識」系列：以頻道泰迪熊實拍人偶當主持人的金融知識動畫，每集 1 支 16:9 長片（5–10 分鐘）＋2–3 支 9:16 導流 Shorts。
  涵蓋選題查證、劇本、場景 JSON、算圖（tools/anim_bear.py）、品質檢查、審片與上架包。第 1 集（索羅斯，2026-11-25）是範本。
---

# 熊博士金融知識：製作技能包

本檔是 Claude Code 2026-11-25 做完 EP01〈索羅斯與 1992 黑色星期三〉後整理的流程。照著做，可以從選題做到上架包。
共用硬規則在 `.agents/rules/claude-sync.md`，一定要先讀。

## 0. 分工與底線
- 分工：Antigravity（或任何製作 agent）負責製作；Claude Code 負責審片，佇列在 `docs/review_queue.md`；使用者自己上架。**任何 agent 都不上架。**
- 每一集都要有：1 支長片、2–3 支 Shorts、縮圖、上架包。
- 內容底線：
  - 不碰政治，包括人物的政治捐款、政府對他的指控、台灣政治新聞。
  - 不碰陰謀論與反猶謠言。
  - 不給投資建議。片尾一定念「本片只做知識介紹，不構成任何投資建議」，Shorts 要有「不是投資方法」之類的字樣。
  - 「巨鱷、狙擊、殺手、搞垮」這類字眼不能當事實寫；媒體稱號要寫明「媒體稱號」，並說出是誰這樣叫的。
- 每個數字都要有網址，並標等級：official／report／disputed。「據報導」的數字，旁白和畫面都要說「據報導」。
- 我們自己的轉述**不加引號**，要標「轉述」；只有讀過原文的話才能做成引言卡。我們的詮釋要標「用 XX 來看＝本頻道解讀」。

## 1. 流程（每一步交什麼）
| 步驟 | 誰 | 交出 |
|---|---|---|
| 1 選題查證 | 素材 agent（shorts-scout） | `data/briefs/<日期>_finance-<主題>.json`：facts（每條 id、text、level、url、date）、do_not_use、shorts_ideas；另交市場研究 `_finance-market.md` |
| 2 劇本 | 主筆 | `data/plans/<日期>_finance-<主題>_方案.md`：四欄表格「段 | 口播 | 畫面 | 字卡音效」，每句旁白後標 [事實編號] |
| 3 劇本審 | 統籌（shorts-director） | `docs/reviews/<日期>_finance-<主題>_script.md`。7.5 分以下就改，改完再開工 |
| 4 場景 | 主筆 | `data/anim/build_epNN.py` 產生 `epNN_<主題>.json`；`build_shorts_epNN.py` 產生 3 支 Shorts JSON |
| 5 算圖＋自查 | 製作 | 見第 4、5 節 |
| 6 成品審 | 統籌 | `docs/reviews/<日期>_finance-<主題>_epNN.md`，16 分制，每支 ≥13 且沒有 0 分才過 |
| 7 交件 | 製作 | `output/<日期>/finance/`：mp4、縮圖、`EPNN_上架包.md`；在 review_queue 加一列 |

## 2. 劇本寫法（EP01 審過兩輪學到的）
- **骨架**（約 6–8 分鐘，旁白約 1,800–2,000 字；**配音鎖定 `zh-CN-YunxiNeural`**，長片 `+0%`、Shorts `+6%`，大約每秒 5 字）：
  1. 鉤子 30 秒：第一格就是衝突數字（例如利率 10%→12%→15%），15 秒內點出不對稱（一家基金 vs 一國央行）。
  2. 人物：時間軸 3–4 格就好，埋一個懸念（「等一下揭曉」，**不要寫章號**，插入新段落後章號會錯）。
  3. 背景機制：用最少的字講規則。
  4. **觀念課 20–25 秒**（例如「放空是什麼」）：放在高潮之前，不然觀眾聽不懂高潮。
  5. 高潮：逐時重演，每 3–8 秒一個數字跳出來。
  6. 理論：用循環圖講，不要連續 50 秒的條列字。
  7. 後續與爭議：雙方說法並列，並寫出後來的和解或結果。
  8. CTA：讓觀眾二選一投票下一集，然後念免責聲明。
- 一句旁白要講完整，可以跨好幾個畫面。每 30 秒要有一個小高潮：數字跳動、boom 音效、轉場或換背景。
- 爭議段：只講讀到原文的話；搜尋摘要不算原文。對當事人不利的那半句也要講，例如「承認早期賣過泰銖」，才公平。

## 3. 場景 JSON（引擎 `tools/anim/`，完整格式見 `tools/anim/README.md`）
- 從 `data/anim/build_ep01.py` 複製改寫，輔助函式都在裡面：`scene()`、`counter()`、`T()`（文字）、`tag()`、`clock()`、`TL()`（時間軸）。
- 背景：`study`（書房＋黑板）、`board`（黑板特寫）、`trading`（交易大廳）、`gradient`。
- 元件：`counter`（跳動數字，最常用）、`timeline`、`bullets`、`cycle`（循環圖，`"down": true` 是紅色反向版）、`quote`（只放讀過原文的話）、`text`、`tag`、`title`、`flags`、`linechart`（沒有真實數據就要加「示意圖」標籤，最好不用）。
- 熊博士：頂層 `"character": "plush"`、`"glasses": true`（使用者選了戴眼鏡）。**姿勢只用 `rest`／`explain`／`think`（都是正面）**。
  `point`、`wave`、`look` 有合成接縫或眼鏡對位問題，等使用者補拍「熊自己舉手」的照片後再開。build 檔最後會自動把 point 改成 explain、wave 改成 rest。
- 配樂依場景切換：在場景寫 `"bgm": {"mood": "epic", "name": "Volatile Reaction"}`，一直用到下一個寫 bgm 的場景。
  - EP01 的配法：開頭 epic/Killers → 人物 calm/Deliberate Thought → 背景末段 epic/Crossing the Chasm → 觀念課 calm → 高潮 epic/Volatile Reaction → 理論 calm → 結尾 calm/Inspired。
- 旁白裡的 `[T5]` 這類事實編號由 build 檔自動移出、存進 `facts` 欄位，不會念出來。
- Shorts：`"sub_max_chars": 12`、`"rate": "+6%"`，第一個場景 `say_delay` 設 0.05，第一格就是衝突數字。結尾用問句導長片，並能接回開頭循環。**Shorts 不加片尾。**

## 4. 算圖指令（專案根目錄）
```
.venv\Scripts\python.exe data\anim\build_ep01.py                     # 產生場景 JSON
.venv\Scripts\python.exe tools\anim_bear.py preview data\anim\ep01_soros.json --aspect 16:9 --t 5 --t 60   # 抽幾格先看版面
.venv\Scripts\python.exe tools\anim_bear.py render data\anim\ep01_soros.json --aspect 16:9 --out data\anim\ep01_soros_16x9.mp4 --workers 4
.venv\Scripts\python.exe tools\anim_bear.py render data\anim\ep01_short1.json --aspect 9:16 --out data\anim\ep01_short1_9x16.mp4 --workers 4
```
- 速度：長片每 1 秒影片約 0.55 秒算圖（6 分鐘片約 4 分鐘）；Shorts 約 1.3–1.6 秒。
- 引擎會自動做三件事：
  - 響度正規化到 -14 LUFS（頂層 `"loudness"` 可改）。
  - 配樂循環接縫交叉淡化。
  - 寫入 `data/learning/produced.jsonl`，所以可以用 `learn.py score`。
- **標準開頭＋片尾銜接（11-25 鎖定版模板）**：
  - 熊博士引擎已升級至 `plush2-v16`（徹底修復右臂雙手殘影與右頸領口斷裂，之後每集直接沿用，只改主題與標題文案）。
  - **品牌開頭影片**：長片固定銜接 `3.2s` 16:9 開頭（模板見 `assets/intro/bear_finance_intro_16x9.mp4`）；Shorts 固定銜接 `1.8s` 9:16 開頭（模板見 `assets/intro/bear_finance_intro_9x16.mp4`）。
  - **片尾**：長片最後接 `assets/outro/bear_outro_16x9.mp4`（8 秒）；**Shorts 依規則不加片尾**。
  - **無縫銜接指令規則**：一律用 ffmpeg `xfade=transition=fade`＋音軌等功率 `acrossfade=d=0.45:c1=qsin:c2=qsin`（Shorts `0.25s`）＋`alimiter=limit=0.89`，確保接點零爆音、真峰值 ≤ -1 dBTP、`gap_check.py` 數位靜音空洞為 **0 個**。
- **縮圖與 Shorts 封面（11-25 鎖定版模板）**：
  - 長片縮圖（16:9）：從長片抓定格關鍵數字畫面，裁掉下方 14% 字幕區，疊上 ≤4 個中文字黃色大字＋副標。
  - Shorts 直式封面（9:16，`1080×1920`）：固定套用深色金融網格背景＋依支分色光暈（紅／藍／綠）＋數據毛玻璃卡＋大號黃字主標＋紅色副標膠囊＋底部實拍 `plush2-v16` 戴眼鏡熊博士與木書桌，每集 3 支 Shorts 皆產出專屬封面與 `EPNN_Shorts_上架包.md`。

## 5. 自查清單（送審前全部做完）
1. `tools\gap_check.py <mp4>`：數位靜音空洞要 0 個。
2. 響度：`ffmpeg -i <mp4> -af ebur128 -f null -`，I 約 -14 LUFS。
3. `tools\sheet.py <mp4> --every 5`（長片）或 `--every 2`（Shorts），用 Read 逐格看：
   - 字有沒有超出框、和其他字重疊、被切斷詞。
   - 黑板有沒有空太久（一行字撐 10 秒以上就算空）。
   - 第一格字幕有沒有殘句（例如日期被切開）。
   - 熊有沒有被裁到。
4. 抽 3–4 格全解析度看細節，例如計數器的長單位會不會擠出框；長單位要設 size 0.16。
5. 直式：條列與循環圖字級至少 0.06。

## 6. 上架包範本（EP01：`output/2026-11-25/finance/EP01_上架包.md`）
- **長片**：
  - 3 個標題：好奇心、恐懼損失、反常識各一。
  - 縮圖檔名。
  - 說明欄：章節時間軸（從 `data/anim/work/<名>/plan.json` 每個場景的 `_start` 取得）、主要出處、免責聲明、熊博士形象說明、配樂授權行（Kevin MacLeod CC BY 4.0，列出每首曲名）。
  - 標籤、置頂留言（「本片只談 XX 事件」＋下一集二選一投票）。
- **Shorts**：每支 2 個標題，都要有 `#shorts`；相關影片連到本集長片；置頂留言。
- **上架順序**：先上長片，2–3 小時後上 S1，S2、S3 隔天各一支。
- **要使用者親耳聽的**：配音語氣、配樂音量、人名念法。念錯的字加進 `assets/tts_pronunciation.json`。

## 7. 踩過的坑
- 卡通熊被使用者退回（「動畫感太重」）。之後一律用實拍照片人偶，照片在 `assets/bear/photos/`。
- 搜尋結果可能落後：EP01 前一天一度把「黃仁勳復職」誤判成查無來源。重大事件要查官方新聞稿，不要只看第一頁搜尋結果。
- `say_check` 這類工具和 AI 語音辨識（listen.py）不會辨識英文或韓文原聲段，那段沒有字不代表是靜音，以 gap_check 為準。
- TTS 多音字：「沒時間」會被念成 mò，所以詞典已把它換成「沒有時間」。
- 配樂音檔頭尾有靜音，直接循環會斷音；`tools/anim/audio.py` 的 `_loop()` 已處理。
- 統籌給的秒數建議也要自己看畫面驗證。EP01 統籌建議的合照區間 313.2–318.0 秒，其實頭尾是訪談鏡頭。

## 8. 下一集
- 主題由 EP01 片尾的觀眾投票決定：日本泡沫或 LTCM。
- 想加「指黑板／揮手」動作，要先請使用者補拍照片：白牆背景、熊自己舉手（用東西撐住，不要有人手入鏡）。
