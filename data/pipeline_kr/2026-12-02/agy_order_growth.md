# Antigravity 任務：流量分析＋加速漲訂閱計畫（使用者 2026-12-02：「安排antigravity進行 流量agent分析 前往頻道並研究 制定接下來更快速吸收訂閱數計畫」）

你是「流量分析 Analyst」。目標：找出這個頻道**觀看怎麼轉成訂閱**、哪裡漏掉，並制定接下來 30 天**更快漲訂閱**的具體計畫。全程繁體中文，結論先行、白話。

## 頻道
- 熊博士 `UCzOBTTTM4AdVt3Qvih3AijQ`，https://www.youtube.com/channel/UCzOBTTTM4AdVt3Qvih3AijQ
- 12-01 公開數據：訂閱 51、61 支（長片 7、Shorts 54）。主力題材：韓國 LCK／T1 選手直播趣事、轉會官宣、LPL 轉會。

## 先讀（已有的分析，不要重做一樣的東西，要在上面更新）
- `prompts/kr_lol/01_ANALYST.md`（分析流程與規則）、`prompts/kr_lol/00_PIPELINE.md`
- `docs/500_subs_playbook.md`、`docs/shorts_growth.md`、`docs/playbook.md`、`docs/lessons.md`
- `data/analytics/channel_insights_latest.md`、`learned_rules.json`、`daily/*.md`、`snapshots/*.json`（11-29、12-01、12-01_1746 可算成長）
- `data/analytics/competitor_craft_study_2026-11-22.md`、`competitor_craft_rules.json`、`longform_diagnosis_2026-11-23.md`
- `data/learning/performance.jsonl`、`produced.jsonl`、`feedback.jsonl`、`docs/上架紀錄.md`

## 要做
1. **重新抓最新數據**：`.venv\Scripts\python.exe tools\channel_analyst.py UCzOBTTTM4AdVt3Qvih3AijQ`，另存快照 `data/analytics/snapshots/2026-12-02.json`（格式同既有快照），算各片的成長（和 12-01_1746、12-01、11-29 比）。
2. **前往頻道研究**（公開頁面即可，可用瀏覽器或 yt-dlp）：頻道首頁、Shorts 分頁、播放清單、頻道簡介、橫幅、精選影片、各片標題／封面／說明欄／置頂留言、留言區觀眾在問什麼。記下目前頻道「讓人想訂閱」的元素缺了什麼（例如：沒有播放清單／系列、沒有訂閱 CTA、頻道定位不清、封面不一致）。
3. **對標**：找 3–5 個同類型（台灣／華語 LoL 電競 Shorts、LCK／T1 題材）訂閱成長快的頻道，用公開數據比較：發片頻率、片長、題材、標題句型、系列化、長短片搭配、社群貼文。只用真的抓到的數字，抓不到就寫「無法取得」。
4. **找出轉換漏斗的瓶頸**：觀看高但沒帶來訂閱的原因假設（例如：題材跟頻道定位不一致、沒有系列讓人想看下一支、Shorts 無法導流長片、留言互動少），每個假設要附數據或觀察依據，並標明「已驗證／待驗證」。
5. **制定 30 天加速漲訂閱計畫**，寫進 `docs/growth/訂閱加速計畫_2026-12.md`（資料夾不存在就建立）：
   - 開頭一句話結論＋本月目標（訂閱數目標要有推算依據）。
   - 3–5 個最優先的行動（每個：做什麼、為什麼、誰做——Claude Code 選題／Antigravity 剪輯／使用者上架、成本、預期效果、怎麼衡量）。
   - 內容策略：題材權重、系列化（固定欄目名稱、播放清單）、發片頻率與時段、長短片搭配、標題與封面規則、置頂留言／訂閱 CTA 寫法。
   - 頻道包裝建議（簡介、橫幅、精選影片、播放清單結構）——**只寫建議，由使用者自己去改**。
   - 每週 KPI 與檢查方式（用公開數據可量的指標，例如每週新增訂閱、每千次觀看帶來的訂閱估計、各系列平均觀看）。
   - 2–3 個 A/B 實驗設計（變因、對照、判斷標準、樣本數）。
   - 風險與不要做的事（版權、標題誇大、事實錯誤、重複內容政策）。
6. **給每日流程的建議**：寫一份 `docs/growth/給每日流程的建議_2026-12.md`，列出要改 `prompts/kr_lol/01_ANALYST.md`／`02_SCOUT_KR.md`／`03_EDITOR.md` 或 directive 的哪些地方（只寫建議與理由，**不要直接改那些 prompt 檔**，由 Claude Code 審過再套用）。
7. 報告 `data/analytics/daily/2026-12-02.md` 末尾追加一節「## 訂閱成長分析（Antigravity 12-02）」摘要（3–5 行＋計畫檔連結）。

## 規則
- **不登入、不進 YouTube Studio、不上傳、不刪片、不改頻道設定、不回留言、不發社群貼文、不碰任何帳號**。沒有 Studio 數據就寫「本日無 Studio 數據」，並列出「需要使用者從 Studio 匯出哪些數據才能驗證」。
- 只用真的抓到的數字，不推算成事實、不捏造；推估要標「推估」並寫方法。
- 不改任何 plan、成品、上架包、prompt 檔、工具程式。
- 交件後在 `data/pipeline_kr/2026-12-02/status.json` 加一欄 `"growth": "done ..."`（保留原有欄位）。
- 最後在終端輸出：結論一句、本月訂閱目標、前 3 個行動、計畫檔路徑。
