# 韓國 LoL 電競 Shorts 自動化流程（總覽與交接合約）

專案根目錄：`D:\Projects\lol-shorts-agent`；頻道：熊博士 `UCzOBTTTM4AdVt3Qvih3AijQ`。所有 agent 開工前必讀：
- `.agents/rules/claude-sync.md`：共用硬規則。
- `CLAUDE.md`：工具表與評分表。
- 本檔。

## 四個 agent

| 順序 | Agent | Prompt | 對應既有角色 | 一句話職責 |
|---|---|---|---|---|
| 1 | 分析學習 Analyst | `01_ANALYST.md` | shorts-analyst | 每天看頻道流量、拆爆款，告訴抓取 agent 今天多抓什麼 |
| 2 | 韓國 LoL 抓取 Scout-KR | `02_SCOUT_KR.md` | shorts-scout | 抓韓國 LCK 最新話題與可用素材，交選題單 |
| 3 | 設計剪輯 Editor | `03_EDITOR.md` | shorts-editor | 依選題單剪 9:16 Shorts，配音、字幕、特效 |
| 4 | 審核 Reviewer | `04_REVIEWER.md` | shorts-director | 逐項審畫面、配音、特效、字幕、事實，PASS 才交上架包 |

**執行者（11-27 起）**：
- Claude Code 主對話：Analyst、Scout-KR（用 Claude in Chrome MCP 唯讀瀏覽）與 Reviewer。
- Antigravity：Editor。Scout-KR 交出選題單後，由 Claude Code 用 `C:\Users\user\.gemini\bin\agy.exe -p "<指令>" --settings d:\Projects\lol-shorts-agent\.agents\agy_editor_settings.json`（使用者 11-27 已授權；若仍被非預期工具攔截，限本專案剪輯可加 `--dangerously-skip-permissions`）叫 Antigravity 開剪。
- Antigravity 剪完，在 review_queue 加一列，Claude Code 接著審。

**上架一律由使用者自己做。** 任何 agent 都不上傳、不刪片、不改頻道設定、不回留言、不登入帳號。

## 每日時程（台灣時間）

```
08:00  Analyst   → data/pipeline_kr/<日期>/directive.json      （今天的抓取指令）
08:30  Scout-KR  → data/briefs/<日期>_kr-lol.json              （選題單＋素材清單）
09:30  Editor    → output/<日期>/gaming/NN_*/short.mp4＋plan     （每支剪完就交審，不必等整批）
即時   Reviewer  → docs/reviews/<日期>_kr-lol.md                 （PASS／退回）
       Editor 依修改單重剪 → Reviewer 複審；最多 2 輪，第 2 輪不過就淘汰
18:00  Reviewer  → output/<日期>/kr-lol_上架包.md                （當天 PASS 的片）
隔天   Analyst   讀昨天上架片的表現 → 更新規則 → 新的 directive
```

- 時效性新聞（官宣、比賽結果）可以插隊：Scout-KR 發現就直接交單，不等 08:30。
- 自動排程（Windows 工作排程器或 Antigravity workflow）要使用者同意才設定，agent 不自己註冊。

## 交接檔案（合約）

每個 agent 只讀上一棒的檔案，只寫自己的檔案。

| 檔案 | 寫入者 | 讀取者 | 內容 |
|---|---|---|---|
| `data/pipeline_kr/<日期>/directive.json` | Analyst | Scout-KR、Editor | 今日主題權重、要多抓的人物和題材、片長與標題建議、要避開的題材 |
| `data/analytics/learned_rules.json` | Analyst | 全部 | 長期規則（中位數基準、勝率賽道、標題基因） |
| `data/briefs/<日期>_kr-lol.json` | Scout-KR | Editor、Reviewer | 每個構想的事實（附網址與等級）、素材片段（網址＋秒數＋畫面描述＋原話）、第一格、Shorts 角度 |
| `data/plans/<日期>_kr-lol.json` | Editor | Reviewer | make_short plan，每段有 note、source_text，項目有 facts |
| `output/<日期>/gaming/NN_*/` | Editor | Reviewer | short.mp4、cover.jpg、check.jpg、上傳資訊.txt |
| `docs/review_queue.md` | Editor 加列、Reviewer 改狀態 | 全部 | 狀態：待審／PASS／退回／擋下 |
| `docs/reviews/<日期>_kr-lol.md` | Reviewer | Editor、Analyst | 分數、修改單 |
| `output/<日期>/kr-lol_上架包.md` | Reviewer | 使用者 | 標題、說明、標籤、置頂留言、相關影片 |
| `data/pipeline_kr/<日期>/status.json` | 每個 agent 收工時更新自己那一欄 | 全部 | `{"analyst": "done", "scout": "done 5 構想", "editor": "3/5", "reviewer": "2 PASS 1 退回"}` |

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
  - 不加進度條；字幕與配音同步；配音 zh-CN-YunxiNeural（11-28 使用者選定：熊博士全頻道統一聲）；配樂要聽得到；英雄名念英雄聯盟官方台灣中文名（11-29，見 docs/template.md）。
  - 一句旁白講完整、跨多個鏡頭；白閃全片 2–3 次。
  - Shorts 不加片尾；響度約 -14 LUFS。
- **人名念法**：`assets/tts_pronunciation.json`。新選手念錯就加進去，例如 kkOma 念「扣馬」、Mata 念「媽塔」。
- **進度**：每個里程碑更新 `docs/停手收據.md`。一次最多同時跑 2 個 agent。
