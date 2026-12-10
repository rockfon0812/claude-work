# 韓國 LoL 電競 Shorts 自動化流程（總覽與交接合約）

專案根目錄：`D:\Projects\lol-shorts-agent`；頻道：熊博士 `UCzOBTTTM4AdVt3Qvih3AijQ`。所有 agent 開工前必讀：
- `.agents/rules/claude-sync.md`：共用硬規則。
- `CLAUDE.md`：工具表與評分表。
- 本檔。
- 🎯 北極星（2026-12 起）：`docs/growth/訂閱加速計畫_2026-12.md`——**觀看要轉成訂閱**。每個角色除了做好自己的片，還要做好「轉換元素」：系列歸屬、片內鉤子、相關影片、投票置頂留言、社群投票。

## 指揮鏈（使用者 2026-12-02 指定：工作交給 Antigravity 做，Claude Code 是它的領導者）

- **Claude Code＝領導者**：
  - 不下場剪片。
  - 派工：用 `tools/agy_run.py <角色>`。
  - 把關三道關卡：方向、事實、成品。
  - 核准規則變更；回報使用者；遇到要使用者決定的事就停下來問。
- **Antigravity＝執行團隊**：一人分飾 5 個角色，每個角色有自己的 prompt。只做自己角色的事，不改別的角色的檔。
- **使用者**：上架、在 Studio 操作（相關影片、置頂留言、社群貼文、頻道包裝）、匯出 Studio 數據、做最終決定。

| 順序 | 角色（執行者） | Prompt | 一句話職責 | 交出 |
|---|---|---|---|---|
| 1 | 流量分析 Analyst（Antigravity） | `01_ANALYST.md` | 看頻道流量與**訂閱轉換**，拆爆款，定今天的抓取指令與系列配額 | directive.json、日報、`data/growth/kpi_<日期>.md` |
| 2 | 素材獵人 Scout-KR（Antigravity） | `02_SCOUT_KR.md` | 抓 LCK 最新話題與素材，每個構想標系列、下集鉤子、投票題 | 選題單 |
| 3 | 剪輯 Editor（Antigravity） | `03_EDITOR.md` | 剪 9:16 Shorts，落實系列色標、A/B 指定的鉤子、說明欄轉換模板，自查 | plan＋成品 |
| 4 | 審核 Reviewer（**Claude Code 領導者**；重要片加派 shorts-director 子代理獨立複審） | `04_REVIEWER.md` | 16 分制＋事實＋轉換元素把關，PASS 才進上架包 | 審片紀錄、上架包 |
| 5 | 成長運營 Growth Ops（Antigravity）**新** | `05_GROWTH.md` | 為每支 PASS 片寫置頂投票、相關影片對應、每日社群投票；管 A/B 登記簿、播放清單與包裝建議、週報 | `data/growth/` 各檔、上架包的「轉換區塊」 |
| 6 | 長片製作 Longform（Antigravity）**新** | `06_LONGFORM.md` | 每週 1 支 6–10 分鐘 T1／LCK 深度長片＋2–3 支導流 Shorts | 長片方案書、長片成品、導流 Shorts 選題 |

### 領導者的三道關卡（Claude Code 一定要做，不能交給 Antigravity）
1. **方向關（每天，Analyst 交件後）**：看 directive 與 KPI 是否合理，有問題就改 directive 或退回，再派 Scout。
2. **事實關（每天，Scout 交件後）**：抽查選題單每個構想的關鍵 facts 網址、片段秒數是否親眼確認，特別是「誰說的」「官宣還是報導」。不過就退回 Scout，過了才派 Editor。
3. **成品關（每支）**：照 `04_REVIEWER.md` 審；必要時派 shorts-director 子代理獨立複審（原聲字幕對齊、版面、事實）。PASS 後派 Growth Ops 補轉換區塊，再寫上架包。

### 派工規則
- 一次最多同時 2 個 Antigravity（`agy_run.py` 背景執行）＋領導者自己。同一份 plan 一次只能有一個角色在改。
- 每個角色交件後，領導者要讀它在終端輸出的三行（完成、檔案、要決定的事），並看交件檔，不能只信自評。
- Antigravity 回報的工具需求，由領導者決定要不要改工具（tools/ 只有領導者改，或明確派工才能改）。

## 每日時程（台灣時間）

```
08:00  Analyst（agy）   → directive.json＋daily 報告＋growth_tracker KPI
       ▲ 領導者方向關
08:30  Scout-KR（agy）  → data/briefs/<日期>_kr-lol.json（含 series／next_hook／poll_question）
       ▲ 領導者事實關
09:30  Editor（agy）    → output/<日期>/gaming/NN_*/（每支剪完就交審）
即時   Reviewer（領導者）→ docs/reviews/<日期>_kr-lol.md（PASS／退回；最多 2 輪）
PASS後 Growth Ops（agy）→ 轉換區塊：置頂投票、相關影片、社群投票（寫進 data/growth/ 與上架包）
18:00  領導者            → output/<日期>/kr-lol_上架包.md（含 Growth 的轉換區塊）→ 使用者上架
隔天   Analyst           讀昨天上架片的表現與 A/B 登記簿 → 更新規則 → 新的 directive
```

### 每週時程
- **週一**：Longform 提長片方案書（題目、大綱、素材、事實、導流 Shorts 2–3 支），領導者核准後開始做；Analyst 的 directive 要把導流 Shorts 排進當週配額。
- **週五晚／週六**：長片交審 → 領導者審（16 分制＋長片標準）→ 上架包標「週五 19:00 或週六 14:00 上」。
- **週日**：
  - Analyst 週報：KPI 對照週目標、A/B 實驗結果、系列平均觀看。
  - Growth Ops 週報：投票數、置頂留言成效、播放清單建議、提醒使用者匯出 Studio 4 項數據。
  - 領導者決定哪些實驗結果寫進規範。

- 時效性新聞（官宣、比賽結果）可以插隊：Scout 發現就直接交單，領導者事實關過了立刻派 Editor，2 小時內上線。
- 自動排程（Windows 工作排程器或 Antigravity workflow）要使用者同意才設定，agent 不自己註冊。

## 交接檔案（合約）

每個 agent 只讀上一棒的檔案，只寫自己的檔案。

| 檔案 | 寫入者 | 讀取者 | 內容 |
|---|---|---|---|
| `data/pipeline_kr/<日期>/directive.json` | Analyst | Scout、Editor、Growth | 主題權重、系列配額 `series_slots`、`related_long_video`、`community_poll_topic`、A/B 指派、片長與標題建議、避開題材 |
| `data/growth/kpi_log.jsonl`、`kpi_<日期>.md` | Analyst（`tools/growth_tracker.py`） | 全部 | 訂閱數、Subs/10K、週目標進度、單支增量與留言率 |
| `data/growth/series.json` | 領導者核准 | 全部 | 三大系列：名稱、封面色標、片長、播放清單、CTA 範例 |
| `data/growth/experiments.json` | Growth（指派、記錄）；Analyst（算結果）；領導者（定案） | 全部 | A/B 實驗 E1–E3 定義、分組規則、每支片的組別紀錄 |
| `data/briefs/<日期>_kr-lol.json` | Scout | Editor、Reviewer、Growth | 事實（網址＋等級）、片段（網址＋秒數＋畫面＋原話）、`series`、`next_hook`、`poll_question`、`length_class` |
| `data/plans/<日期>_kr-lol.json` | Editor | Reviewer | make_short plan |
| `output/<日期>/gaming/NN_*/` | Editor | Reviewer、Growth | short.mp4、cover.jpg、check.jpg、上傳資訊.txt |
| `docs/review_queue.md` | Editor 加列、Reviewer 改狀態 | 全部 | 狀態：待審／PASS／退回／擋下 |
| `docs/reviews/<日期>_kr-lol.md` | Reviewer（領導者） | Editor、Analyst | 分數、修改單 |
| `data/growth/conversion_<日期>.md` | Growth | 領導者（寫進上架包） | 每支 PASS 片的置頂投票留言、相關影片、說明欄 CTA 兩行、A/B 組別；當日社群投票 |
| `data/growth/related_map.json` | Growth | 領導者、使用者 | 每支已上架 Short → 要綁的自家長片（含舊爆款回補清單） |
| `data/growth/longform/<週>_方案書.md` | Longform | 領導者 | 長片題目、大綱、事實、素材、導流 Shorts |
| `output/<日期>/kr-lol_上架包.md` | 領導者 | 使用者 | 標題、說明、標籤、**轉換區塊**、版權風險、上架時間 |
| `data/pipeline_kr/<日期>/status.json` | 每個角色收工時更新自己那一欄 | 全部 | `{"analyst": "done", "scout": "...", "editor": "3/5", "reviewer": "...", "growth": "...", "longform": "..."}` |

## 要使用者決定的事（agent 只能提建議，不能自己做）
- 頻道包裝：首頁分頁、簡介、橫幅、關鍵字、Handle、播放清單重整（Growth 只寫文案與規格）。
- 非 LoL 舊片要不要改「不公開」：計畫建議主頻道 30 天維持 LoL 純度。但寵物、搞笑、ASMR 等部門的片放哪個頻道，要使用者決定；決定前 agent 不再排非 LoL 題材進主頻道上架包。
- 是否每週做 1 支長片：預設照計畫做，使用者喊停就停。
- 刪片：一律不建議（改不公開即可）。

> 🔒 Shorts 封面（使用者 2026-12-01「以後SHORTS的Preview也要認真做 不要隨便截圖」）：每支 plan 都寫 `cover`（先 peek 親眼挑最有張力的一格：表情、舉盃、關鍵物件；`t`＋大字 `text` 每行 ≤7 字＋`tag`），make_short 自動用 tools/cover.py 做設計封面 cover.jpg（preview.jpg 同圖）；臉太大用 `lift`、廣角用 `fit`、原片有字幕用 `cover_subs`。審片一定要看 cover.jpg，閉眼、模糊、貼圖、字壓臉都退回重挑。

## 共用硬規則（摘要；完整版在 claude-sync.md）

- **事實**：每條都要附網址與等級（official＝隊伍或選手官方／report＝具名媒體／rumor＝傳聞）。傳聞要講「傳聞」，沒官宣不能寫官宣。
- **版權**：
  - 每段都要標出處。
  - 不使用規避偵測的手法：鏡像、變調、縮小加框、改速改音高。
  - 不移除或遮蓋浮水印。
  - 風險等級寫在上架包：官方轉播是高，個人實況主是中。
- **禁區**：政治；未成年人當主角；路人出糗；選手私生活與戀愛傳聞；賭博與博弈網站畫面。
- **使用者偏好**：
  - 不加進度條；字幕與配音同步；配音 zh-TW-YunJheNeural（12-04 使用者選定台灣男聲；Shorts +10%、長片 +0%）（2026-12-05 起暫時改用台灣女聲 `zh-TW-HsiaoChenNeural`，語速一樣是 Shorts `+10%`、長片 `+0%`：YunJhe 從 12-04 晚起伺服器端沒有聲音。使用者指示每天早上由領導者測 YunJhe，恢復就換回。agent 不要自己換聲音）；配樂要聽得到；英雄名念英雄聯盟官方台灣中文名（11-29，見 docs/template.md）。
  - 一句旁白講完整、跨多個鏡頭；白閃全片 2–3 次。
  - Shorts 不加片尾；響度約 -14 LUFS。
- **人名念法**：`assets/tts_pronunciation.json`。新選手念錯就加進去，例如 kkOma 念「扣馬」、Mata 念「媽塔」。
- **進度**：每個里程碑更新 `docs/停手收據.md`。一次最多同時跑 2 個 agent。
