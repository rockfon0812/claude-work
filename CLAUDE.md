# lol-shorts-agent：短影音剪輯（多類型）

找素材（YouTube 高觀看長影片、Twitch Clip）→ 選片段 → 統籌導演審核、加旁白與剪輯手法 → 成品放進 `output/` 給使用者**自己上傳**（YouTube Shorts、TikTok）。
語言與市場：繁體中文、台灣。所有回報用繁體中文，結論先行。（資料夾名稱沿用 lol-shorts-agent，範圍已不限英雄聯盟。）

## 🔴 底層邏輯 v2：長片主力（使用者 2026-12-13；規格在 `docs/production_logic_v2.md`，凌駕本檔其他排序）

- **主力是 16:9 長片**，分三種：A 事件整理 5–8 分鐘（約 60%，事件 24 小時內上片）、B 爭議復盤 6–9 分鐘（約 25%）、C 熊博士研究筆記 8–12 分鐘（約 15%）。每週 4–5 支，沒事件就停。
- **Shorts 是副線**：每支長片從 ✂ 模組切 1–2 支導流；只有長片趕不出來的當天大事件才做獨立 Shorts。
- 選題必要條件：T1／Faker 相關人物＋事件 ≤24 小時＋韓文或官方一手來源＋說得出我們的加工點。**不用中文整理頻道（如峽谷韓流）的影片當素材。**
- 包裝固定：標題公式、`tools/thumb.py` 縮圖 A／B 兩張、說明欄模板（v2 第 4 節）。長片評分表照 v2 第 6 節。
- 北極星：長片觀看時數＋每萬觀看帶來的訂閱（目標 ≥20）。對標頻道：峽谷韓流（`docs/research/2026-12-13_峽谷韓流分析.md`）。

## 系統指令：YouTube 剪片製作團隊（使用者 2026-11-16 傍晚指定；原文在 `docs/sop_youtube_team.md`，最高優先）

- **主對話＝製作團隊總監**，統籌選題、二創腳本、品質審核這一整條流程。三個部門的對應是：
  資料素材蒐集部對應 `shorts-scout`，創意設計與剪輯部對應 `shorts-editor`，品質審核與上架部對應 `shorts-director`。
- **每個專案都做雙軌**：
  - 軌道 A 是 YouTube 長片（16:9），**12-13 起是主力，一律實際剪出成品**。片長照 v2：事件整理 5–8 分鐘、爭議復盤 6–9 分鐘、研究筆記 8–12 分鐘。
    plan 寫 `"aspect": "16:9"`、`"look": "editorial"`（12-15 起，見 v2 §3.5），欄位見 `make_short.py` 檔頭「長片」一節；字卡用 `tools/mograph.py`（動態字卡，學峽谷韓流）、縮圖用 `tools/thumb.py`。**不准用推近／拉遠（會抖，已停用）**。
  - 軌道 B 是 YouTube Shorts（9:16，35–54 秒，硬上限 58 秒），**從長片的 ✂ 模組切出來**，結尾導回長片。
- **啟動專案要三項資訊**：①頻道領域／主題方向；②具體題材，或參考影片連結、文字稿；③頻道人設語氣（理性專業、幽默吐槽、熱血激昂、冷靜懸疑…）。
  使用者沒給齊時，總監先問缺的那幾項。領域可預設為 `config.json` 的類別。語氣可以每個專案不同，這也符合「風格不可單一」。
- **各部門在雙軌下要多交的東西**：

  | 部門 | 多交什麼 | 放哪裡 |
  |---|---|---|
  | 素材 | 爆款趨勢與選題定位（痛點、爽點、爭議點）；二創素材清單（來源、時間軸、檢索詞，素材量要撐得起 8–12 分鐘）；二創轉化策略 | 選題單的 `project` 區塊 |
  | 剪輯 | 視聽定調（主色、字體、轉場、BGM 情緒曲線、音效時機）；軌道 A 分鏡表；軌道 B 腳本 | 方案書 `data/plans/<日期>_<代號>_方案.md`；Shorts 的 plan JSON 照舊 |
  | 統籌 | 審核分數；上架發布包 | `docs/reviews/…`；`output/<日期>/<代號>_上架包.md` |

- **長片腳本**用表格，四欄是 `時間軸 | 口播逐字稿 | 畫面素材與運鏡指令 | 字卡／特效與音效提示`。
  結構依序是：黃金前 30 秒鉤子 → 問題鋪陳 → 核心內容分 3–4 章 → 高潮反轉 → 行動呼籲（CTA）。中段每 30 秒要有一個小高潮。
- **Shorts** 的節奏：前 3 秒要有視覺或聽覺重擊；每 3–5 秒換一次畫面或加一張動態字卡；結尾要能接回開頭，形成無縫循環（Loop）。
- **品質審核滿分 10 分，低於 8 分就重寫**。換算方式是下方評分表的 16 分制乘以 10/16，所以 13/16 約 8.1 分，門檻和評分表一致。
  另外有兩道關卡，任一道不過都要重寫：
  - 留存率：長片開頭不拖、中段每 30 秒有小高潮；Shorts 前 3 秒有重擊、每 3 秒有視覺變化。
  - 合規：沒有 YouTube 黃標的敏感詞彙或暴力血腥，也沒有嚴重的侵權風險。

  不達標時由部門內部先修正，確認 PASS 後才交上架包。
- **上架發布包**包含：
  - 長片 3 個標題，好奇心、恐懼損失、反常識各一個角度；Shorts 2 個簡短標題。
  - 長片縮圖設計指令：構圖、人物表情、對比色，縮圖大字不超過 4 個中文字。
  - SEO 說明欄：長片時間軸章節（Chapters）與核心關鍵字描述；標籤，Shorts 一定加 `#Shorts`。

  上架包是上架時要貼的文字；**使用者自己上架**（2026-11-25 再次確認：「你需要幫我審核影片，我會自己上架」）。
- **二創轉化**：用旁白解說、畫面重組、加快節奏、畫中畫、局部放大，提高轉化性與原創價值。
  **不使用**專門躲過版權偵測的手法，例如鏡像翻轉、變調、刻意縮小加框、改速改音高。這些手法不會讓使用變成合理使用，YouTube 也把它們視為規避。
  版權風險照舊如實寫在回報裡。

## 分工：三個部門（使用者 2026-11-16 指定；都要是專業創作者等級，並持續學習）

| 部門 | 子代理 | 負責 | 交出 |
|---|---|---|---|
| 素材靈感 | shorts-scout | 在使用者定義的領域裡找**當下流量最高的題材**（追事件、爆款、人物相關素材），驗證有可剪的片段 | 選題單 `data/briefs/<日期>_<代號>.json` |
| 剪輯 | shorts-editor | 依選題單選片段、寫旁白、設計視覺風格與手法、剪輯、自查；持續學更抓眼球的剪法 | plan `data/plans/…`、成品 `output/…` |
| 小紅書搬運（2026-11-17 新增） | shorts-xhs | 從小紅書找可愛動物／寵物短片，做合集二創（動物內心 OS），自己找素材、自己剪，交統籌審 | 選題單 `data/briefs/<日期>_xhs-pets.json`、成品 `output/<日期>/pets/` |
| 統籌 | shorts-director | 看頻道成效（哪些短片有流量）、把關每支品質與**整個頻道的風格多樣性**、對另外兩個部門下指令、維護手冊與學習 | 指令 `docs/orders.md`、審片紀錄 `docs/reviews/` |
| 數據演算與成長學習（2026-11-22 新增） | shorts-analyst | 定期抓取自家頻道（`UCzOBTTTM4AdVt3Qvih3AijQ`）全公開影片數據，演算題材／片長／標題勝率倍數並輸出學習規則回饋給全團隊 | 工具 `tools/channel_analyst.py`、`tools/competitor_learner.py`、報告 `data/analytics/channel_insights_latest.md`、規則 `data/analytics/learned_rules.json` |
| 檔案與空間管理（2026-11-23 新增） | shorts-housekeeper | 每天早上開工前先安全清理昨天及更早的暫存快取（`data/cache`、`data/peek`、`data/work`、競品 mp4、殘留暫存），嚴格保護成片／封面／上架包／詞典 | 工具 `tools/housekeeper.py`、角色檔 `docs/agents/housekeeper.md`、紀錄 `docs/housekeeper_log.md` |

- **Shorts 成長教材（使用者 2026-11-17 要求總監學習並教導所有部門）**：`docs/shorts_growth.md`，所有部門開工必讀；各部門的精進重點寫在各自角色檔的「Shorts 成長」一節。
- **停手收據（使用者 2026-11-17 指定）**：「如果接近額度上限，請列出已完成的檔案、進度與未完成的驗收項目，寫成一張清晰的『停手收據』」。
  主對話在每個里程碑（交件、審完、派工、中斷）都更新 `docs/停手收據.md`：總覽、已完成可上架的檔案、未完成（做到哪／下一步／負責）、需要人耳人眼的驗收項目、要使用者知道的狀況。
  子代理每完成一步就把進度寫進自己的狀態檔，中斷時主對話據此更新收據。
- 一輪的順序：**統籌看頻道＋下指令 → 素材交選題單 → 剪輯交方案書＋成品 → 統籌審片＋上架包**。主對話負責分派與彙整，**一次最多同時派 2 個**（API 額度有上限）。
- 使用者定義的領域（`config.json` 的 `categories`，也是 plan 的 `style`）：`gaming`（英雄聯盟：中韓明星選手的比賽與實況）、`travel`、`pets`、`knowledge`、`entertainment`。
  各領域累積的筆記在 `docs/agents/<領域>.md`；三個部門自己的狀態檔是 `docs/agents/{scout,editor,director}.md`。
- **追話題優先**：當期熱門事件（例：世界賽決賽）排在例行題材前面。目前頻道數據也是當期賽事片段遠高於其他。
- **標準模板（使用者 2026-11-16 晚：「最新這片我非常滿意，以後模板可以按照這個做微調就行」）**：新片一律從 `docs/template.md`
  與範本 plan `data/templates/standard_lck-transfers_2026-11-16.json` 出發微調，不要從零設計。asmr、humor 兩個領域的例外寫在 template.md。
- 領域另加 `asmr`（ASMR 火紅長片剪短，**全程純原聲**，不受「一定要配樂與音效」限制）與 `humor`（詼諧長片剪短，原音為主少旁白）。素材中文為主，外語也可（翻成繁中字幕）。
- **風格不可單一**（在模板內變化：look、配樂、聲線、配色）：`make_short.py` 有六種 `look`（classic／impact／pop／news／meme／elegant）；同一批同一種最多兩次，並要和頻道最近幾支不同。

## 使用者對成品的要求（2026-11-14）

1. **不可以只是一段原片**。「單純只有原片段過於無聊」。每支至少 3 個片段剪在一起。
2. **一定要有合適的背景音樂與特效音**。
3. **介紹型內容要有 AI 旁白**（旅遊、科普、開箱…）：`"mode": "narrated"`，講稿由導演撰寫、程式用語音合成朗誦。
4. **原片聲音本身是賣點**（搞笑對話、比賽解說、實況反應、專業示範）才保留原音：`"mode": "highlight"`，一樣要多片段＋配樂＋音效。
5. **要有特效與剪輯手法**，不要只是剪接：轉場、推近／拉遠、慢動作重播、快轉、跳字、字幕關鍵詞標色。

## 開工與收工（每次都要做，為了省 token 與延續性）

- **主對話**：開工只讀 `docs/STATE.md`；收工改寫它（40 行以內），並在 `docs/worklog.md` 最上方加一筆（8 行以內）。
- **子代理**：開工只讀本檔與 `docs/agents/<自己>.md`；收工改寫那一份（60 行以內）。不要讀別人的狀態檔、不要重讀程式碼。
- 跨類別都適用的經驗寫進 `docs/lessons.md`。

## 工具（在專案根目錄執行，用 `.venv\Scripts\python.exe tools\<工具>.py`）

| 用途 | 指令 | 產出 |
|---|---|---|
| 找長影片（例行） | `find_videos.py <領域> [--range day\|week\|month]` | `data/candidates/<日期>_<領域>.json` |
| 追話題 | `find_videos.py <領域> --range day --topic <代號> --min-seconds 30 --query "…" --query "…"` | `data/candidates/<日期>_<領域>_<代號>.json` |
| 聽聲音（沒有字幕軌的原片、或檢查成品） | `listen.py <網址> --start S --end E [--lang zh\|ko\|en]`／`listen.py --file <short.mp4>` | 帶時間的文字（本機語音辨識） |
| 找 Twitch Clip（gaming） | `find_clips.py` | `data/candidates/<日期>.json` |
| 章節、熱度、字幕軌 | `hotspots.py <網址>` | 印在畫面上 |
| 逐字稿（有字幕軌才有） | `transcript.py <網址> --start S --end E` | 每句的起訖秒＋文字 |
| 看畫面 | `peek.py <網址> --start S --end E --every 3` | 縮圖路徑印在輸出裡，用 Read 看 |
| 量旁白長度（剪之前先跑） | `say_check.py <plan> [--only N]` | 每句旁白實際秒數 vs 片段長度 |
| 剪輯 | `make_short.py data\plans\<日期>_<類別>.json [--only N] [--reuse]`（長片自動快取片段，改一處只重剪那段；Shorts 加 `--reuse` 才快取） | `output/<日期>/<類別>/NN_標題/` |
| 頻道片尾（**2026-11-29 起長片改用 8 秒 assets/outro/bear_outro_16x9.mp4，見 docs/template.md**；以下 endscreen.py 為舊做法） | `endscreen.py [設定.json]`（標語、行動呼籲可改，見檔頭）→ `assets/outro/endscreen_16x9.png`；長片 plan 最後加 `{"image": "assets/outro/endscreen_16x9.png", "seconds": 12, "transition": "dip", "chapter": "片尾", "mute": true, "say": "…"}`。**Shorts 不加片尾**（打斷循環） | 上架時在 Studio 片尾畫面放 2 支影片＋訂閱 |
| 動態字卡（12-15 起長片標準） | `mograph.py <清單.json> [--only id] [--still 秒]`（kicker／headline／sub／chips／chapter／doc／flow／photo；底 glow／霧化畫面／原畫面＋疊字；格式見檔頭） | MP4，plan 片段寫 `{"url": …, "start": 0, "end": 秒, "mute": true, "layout": "fit"}` |
| 數據卡（舊，Shorts 仍可用） | `card.py <卡片清單.json>`（格式見檔頭；2026-12-02 起可加 `bg_image`／`bg_frame` 用模糊壓暗的畫面當背景，長片避免黑底簡報感） | PNG，plan 片段寫 `{"image": …, "seconds": 5}` |
| 長片縮圖（2026-12-13 起必做，A／B 兩張） | `thumb.py <縮圖清單.json>`（欄位與固定模板見檔頭：人物右、大字左、金底關鍵詞、紅色系列章） | `thumb_A.jpg`、`thumb_B.jpg`，放在長片輸出資料夾 |
| Shorts 設計封面（2026-12-01 起必做） | make_short 自動產生；單獨重做 `cover.py <plan> [--only N]`（plan 的 `cover` 欄位見檔頭） | `cover.jpg`（＝`preview.jpg`），上架時在 YouTube App「編輯縮圖」選它 |
| 熊博士金融動畫（2026-11-25 新增；16:9 長片＋9:16 Shorts；預設真實絨毛熊 v2（條紋 T 恤多姿勢照片人偶），`--character plush_v1`／`cartoon` 為備案，`--glasses` 戴眼鏡） | `anim_bear.py render <場景.json> --aspect both`／`preview <場景.json> --t 秒`／`sheet`（格式見 `tools/anim/README.md`，範例 `data/anim/demo.json`） | `data/anim/<名>_16x9.mp4`、`_9x16.mp4`；設定表 `assets/bear/plush_v2_sheet.png`（預設）、`plush_sheet.png`（v1）、`character_sheet.png`（卡通） |
| 記錄評價 | `learn.py feedback "<資料夾名>" good\|ok\|bad "意見"`／`learn.py score "<資料夾名>" <0-16>` | `data/learning/feedback.jsonl` |
| 蒐集參考短片 | `reference.py <類別>\|all` | `data/learning/reference.jsonl` |
| YouTube 技能包（12-15 使用者安裝，`~/.claude/skills/yt-*`，純本機、不連網） | yt-package（標題＋縮圖檢查）、yt-chapters（章節驗證）、yt-retention（讀 Studio 留存 CSV）、yt-viral（同領域爆款倍數）、yt-script／yt-shorts／yt-seo／yt-audit | 英文設計：中文字寬與人名判斷不準，分數只當檢查清單 |
| 拆解爆款（hook-lab skill，2026-11-17 起） | `.venv\Scripts\python.exe -I -X utf8 C:\Users\user\.claude\skills\hook-lab\scripts\analyze-video.py <Shorts 網址>`，再照 `~/.claude/skills/hook-lab/SKILL.md` 寫 hook／結構／為什麼爆 | 播放、讚、長度、字幕（只用 YouTube 網址：TikTok／IG 會讀使用者 Chrome cookie，不要用） |
| 學習報告 | `learn.py report`（上傳後另跑 `learn.py track`） | `docs/learning.md`＋更新學到的關鍵字／頻道／權重 |
| 派工給 Antigravity（2026-12-02 起，Claude Code＝領導者） | `agy_run.py analyst\|scout\|editor\|growth\|longform [--date] [--order 指令.md] [--note "…"] [--dry-run]`（背景執行；分工見 `prompts/kr_lol/00_PIPELINE.md`） | `data/pipeline_runs/agy_<日期>_<角色>.log` |
| 訂閱成長 KPI（2026-12-02） | 先 `channel_analyst.py`，再 `growth_tracker.py [--report-only]` | `data/growth/kpi_log.jsonl`、`kpi_<日期>.md`（Subs/10K、週目標差距、單支增量與留言率） |
| 直播→直式上下分割（2026-12-02） | `stream_stack.py <網址或本機檔> <起> <訖> <輸出.mp4> [--game x,y,w,h] [--cam x,y,w,h] [--game-y] [--cam-w]`／`--batch 清單.json` | 1080x1920 素材（上遊戲、下視訊框放大），plan 的 url 填本機路徑＋`source_url` |

`find_videos.py` 的候選已經**依分數排序**（每日觀看、爆款比＝觀看÷訂閱、有無字幕軌／章節／熱度曲線、proven 頻道），優先從前面挑。

- plan 欄位的完整說明在 `tools/make_short.py` 開頭（讀前 45 行）。重點：`segments`（多片段，每段可帶 `say` 旁白、`speed`、`fx`、`transition`）、
  `mode`、`bgm`、`callouts`（跳字）、`emphasis`（字幕標黃）、`sfx`。
- 一支多片段影片要 3–6 分鐘（每個片段各下載一次）。**剪輯請用背景執行**，一次剪一支（`--only N`）。
- 輸出資料夾的日期跟著 plan 檔名走。

## kr_lol 每日產線的指揮鏈（使用者 2026-12-02 指定）

- 工作交給 **Antigravity** 做（Analyst、Scout、Editor、Growth Ops、Longform 五個角色），**Claude Code 是領導者**：
  - 派工：`agy_run.py`。
  - 把關三道關卡：方向、事實、成品。Reviewer 由 Claude Code 做，重要片加派 shorts-director 獨立複審。
  - 核准規則與工具變更，回報使用者。
- 北極星：Subs/10K（`docs/growth/訂閱加速計畫_2026-12.md`）。
- 分工、時程、交接合約：`prompts/kr_lol/00_PIPELINE.md`。領導者手冊：`docs/growth/分工與指揮_2026-12.md`。

## 各部門怎麼做

細節在各自的角色檔 `C:\Users\user\.claude\agents\shorts-{scout,editor,director}.md`。共通要求：

- plan 的每個片段寫 `"note"`（畫面上是什麼，親眼從縮圖看到的）與 `"source_text"`（原片在講什麼；沒有就寫「無對白」），
  項目層寫 `"facts"`（確認過的事實與出處）。程式會忽略這些欄位，但統籌審片與日後追查都靠它。
- 旁白只能用 `facts` 與親自從原片確認的事實。
- 審片紀錄寫在 `docs/reviews/<日期>_<代號>.md`。

### 評分表（每項 0–2 分；總分 ≥ 13/16 且沒有 0 分才算通過）

（下表是 Shorts 用。**長片用 `docs/production_logic_v2.md` 第 6 節的長片評分表，另外審包裝**。）

| 項目 | 2 分的樣子 |
|---|---|
| 開頭 | 前 3 秒內就有視覺或聽覺重擊（最好的畫面或一句鉤子），不是寒暄、走路、片頭 |
| 節奏 | 每 3–5 秒換一次畫面或加一張動態字卡，沒有拖沓或重複的畫面 |
| 完整 | 看完知道在講什麼：有開頭、內容、收尾；結尾不是切在半路，而且能接回開頭循環（Loop） |
| 畫面 | 主體在畫面內沒被裁掉；不會太小（必要時調 `zoom`） |
| 文字 | 大標、字幕、跳字沒錯字、沒超出畫面、沒蓋住原片重要資訊、沒有兩層字幕重疊 |
| 聲音 | 有配樂且情緒相符；narrated 有完整旁白；接點與重點有音效 |
| 手法 | 用到至少三種剪輯手法，而且用得有理由 |
| 真實 | 標題、旁白、跳字都有原片依據；沒有誇大、沒有編造 |

### 成品標準（每支的最低要求）

1. 第一格就有內容：不是黑畫面、片頭、業配、對著鏡頭寒暄。
2. 最後一格是事件／句子結束之後。
3. 主體沒被左右裁掉。
4. 大標、人名、地名、店名、數字都從原片確認過。
5. Shorts 總長 35–58 秒，整支只講一件事；長片照 v2 片長（事件整理 5–8 分鐘等）。
6. 原片的內嵌字幕沒有被我們的字蓋住；narrated 模式下原片若有內嵌字幕，會與旁白字幕並存——
   位置重疊時調整 `zoom`／`layout`，或選沒有內嵌字幕的畫面。
7. `上傳資訊.txt` 的標題、說明、出處、音樂授權行正確。
8. 🔒 Shorts 封面（使用者 2026-12-01「以後SHORTS的Preview也要認真做 不要隨便截圖」）：每支 plan 都寫 `cover`（先 peek 親眼挑最有張力的一格：表情、舉盃、關鍵物件；`t`＋大字 `text` 每行 ≤7 字＋`tag`），make_short 自動用 tools/cover.py 做設計封面 cover.jpg（preview.jpg 同圖）；臉太大用 `lift`、廣角用 `fit`、原片有字幕用 `cover_subs`。審片一定要看 cover.jpg，閉眼、模糊、貼圖、字壓臉都退回重挑。

子代理**聽不到聲音**：音量平衡、旁白語氣、配樂合不合，只能由使用者判斷；回報時要寫明哪些無法驗證。

## 學習迴圈（使用者 2026-11-15 要求：持續精進剪片能力與找素材能力）

系統靠四種資料學習，全部在 `data/learning/`，分析結果在 `docs/learning.md`，結論由導演寫進 `docs/playbook.md`：

| 資料 | 怎麼來 | 學到什麼 |
|---|---|---|
| 成品特徵 `produced.jsonl` | `make_short.py` 每剪一支自動記錄 | 我們做過哪些組合（模式、節奏、配樂、手法） |
| 評價 `feedback.jsonl` | 導演評分（`learn.py score`）；使用者看片後的 good／ok／bad（`learn.py feedback`） | 哪種做法被接受、哪種被退回 |
| 上傳成效 `performance.jsonl` | 使用者把頻道網址填進 `config.json` 的 `my_channels` 後跑 `learn.py track` | 真實觀看數；滿 30 支後自動調整選材權重 |
| 別人的 Shorts `reference.jsonl` | `reference.py`（每週一次，隨機抽樣、紅與不紅都抓） | 長度、標題寫法與成效的關係；高表現影片常用的關鍵字 |

規矩：
- **導演每完成一支都要 `learn.py score`**；主對話收到使用者對影片的意見時，**當場用 `learn.py feedback` 記下來**（意見原話寫進去）。
- 每輪開始前導演讀 `docs/learning.md`；每輪結束後跑 `learn.py report`，把有樣本支持的發現寫進手冊，並刪掉被推翻的條目。
- 報告裡每個結論都有樣本數。樣本少於 20 的不當成規則；`learning.md` 自己標明「預測不了」的地方不要硬套。
- 這是統計式的學習（對照、相關、線性迴歸），不是訓練影片模型。能學多快取決於使用者的回饋與上傳成效資料累積的速度。

## 字幕

- narrated：字幕由旁白自動產生，不必寫 `subs`。
- highlight：原片已有內嵌中文字幕就不加；外語影片用 `transcript.py` 拿原文，自己翻成繁中寫進 `subs`。
- 沒有字幕軌又沒有內嵌字幕、無法得知內容的影片：改用 narrated（旁白只描述畫面上看得到的事），或跳過。

## 規則

- **與 Antigravity 共用（2026-11-25）**：Antigravity 也在這個專案製作影片，入口 `AGENTS.md`、硬規則 `.agents/rules/claude-sync.md`。
  分工（2026-11-27 起）：**Claude Code 蒐集素材**（主對話用 Claude in Chrome MCP 唯讀瀏覽，寫選題單）→ 用 `C:\Users\user\.gemini\bin\agy.exe -p "<指令>" --settings d:\Projects\lol-shorts-agent\.agents\agy_editor_settings.json` 在專案目錄**背景**叫 Antigravity 剪輯 → **Claude Code 審片**（佇列 `docs/review_queue.md`，審完寫 `docs/reviews/`）→ 使用者自己上架。
  - **派工權限（使用者 2026-11-27 晚間授權）**：Claude Code 可直接用上述 `--settings .agents\agy_editor_settings.json` 安排 Antigravity 執行本專案的剪輯、自查與登記審片佇列（寫檔限縮於本專案目錄，已明文封鎖 `.env`、`secrets/`、`.git/` 與破壞性／遠端推送指令，允許剪輯所需的本機命令，避免 headless 模式 auto-deny）。若遇到 `--settings` 無法涵蓋的攔截，使用者已同意本專案派工可視需要改加 `--dangerously-skip-permissions`（僅限本專案剪輯工作，仍嚴格遵守不上架、不碰帳號與憑證、不自行註冊系統排程的硬規則）。要每天無人值守，仍需另問使用者才設排程。
  - Antigravity 的 `chrome_devtools` MCP 連不上使用者 Chrome。原因是 Chrome 沒開遠端偵錯，11-27 已確認。沒有使用者同意，不要叫使用者開。
  事實查核加嚴：plan `facts` 每條都要網址與等級（official／report／rumor），沒網址的不能進旁白與標題。
- **上架（使用者 2026-11-17 授權，已撤回）**：「我把頻道掌控權給你，你來統籌，你也可以幫我上架，但要跟我回報」。頻道 Studio：`https://studio.youtube.com/channel/UCzOBTTTM4AdVt3Qvih3AijQ`。
  - **2026-11-17 傍晚起暫停代上架**：使用者「上架先由我手動下載，我還需要審核你的剪輯」→ 主對話只交成品＋上架包，不上傳，等使用者改口。
  - 只有**主對話**可以上架（子代理一律不碰帳號）；只上**統籌 PASS 且上架包寫好**的片；**每上架一支就回報**（標題、時間、網址、公開或排程），並記在 `docs/上架紀錄.md`。
  - 需要人耳／人眼確認的驗收項目沒過的片先不上；**刪除影片、改頻道設定、營利設定、回覆留言**要先問使用者。
  - 不保存、不輸出使用者的密碼或權杖；API 金鑰／OAuth 檔只放在本機 `secrets/`（不進任何報告）。
  - 尚未有上架管道時（沒有瀏覽器控制或 API），照舊產出上架包由使用者上傳。
- **真實**：標題、旁白、跳字都要有原片依據；不編造、不把話塞進別人嘴裡、不斷章取義。旁白是我們的轉述，不可假裝是原作者本人說的。
- **一定標註原出處**（`credit`）。配樂是 Kevin MacLeod（incompetech.com）CC BY 4.0，`上傳資訊.txt` 會自動帶授權行，不可刪。
- **來源不設限（使用者 2026-11-16：「任何來源片段都可以做剪輯」）**：新聞媒體、記者會、別人的二創、官方轉播都可以用，一樣要標註出處。
  **版權風險**照實寫在回報裡：個人創作者／實況主（中）；電視台、新聞台、官方賽事轉播、MV、電影戲劇（高）——風險由使用者決定承擔，不必因此不做。
- `config.json` 的 `blocked_channels`／`blocked_title_words` 是 `find_videos.py` 搜尋時的雜訊過濾；選題單可以用網址直接指定被過濾掉的來源。
- **成品固定要求（使用者 2026-11-16）**：不要進度條；narrated 一定要有聽得到的配樂；字幕必須和旁白同步。
- **不做**：政治選舉、未成年人為主角、拍到路人出糗或隱私、動物受驚受傷、醫療與投資的斷言式建議。
- 素材不重複：`data/used.json` 自動排除；長影片的 `id` 用 `youtube:<影片id>@<起點秒>`。
- 設定都在 `config.json`；子代理只可改自己類別的 `keywords`。工具程式有問題回報主對話，不要自己改。
