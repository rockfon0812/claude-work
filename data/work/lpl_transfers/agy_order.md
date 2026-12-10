# Antigravity 剪輯指令：LPL 轉會大整理 上下集（2026-11-30，Claude Code 派工）

使用者 11-30：「製作lpl轉會大整理short 可以分上下級」。12-01 上架。

## 讀這些
- 選題單：`data/briefs/2026-11-30_lpl-transfers.json`（lp1 上集、lp2 下集；facts 都有網址與等級；script_draft 是旁白草稿，可調語氣但**不可加 facts 以外的事實**）
- 規則：`.agents/rules/claude-sync.md`（最下面幾條是 11-29 新增：直式卡 `inline: true`、不要 `layout: fit`、重算後自己重新抽格）、`docs/template.md`

## 要交
- 一個 plan：`data/plans/2026-11-30_lpl-transfers.json`，兩個項目（上集、下集），輸出到 `output/2026-11-30/gaming/`。
- 大標建議：上集「LPL大清洗｜上集」、下集「LPL自由市場｜下集」（可改，但要看得出上下集）。
- 每集 **45–58 秒、絕不超過 58 秒**；**全片原片靜音**（官方轉播有 Content ID 風險）；配音 zh-CN-YunxiNeural；配樂 CC BY（Kevin MacLeod）；無進度條、無片尾；loudness -14。
- look 兩集要不同，也別和 11-29 那批（impact／meme／elegant）重複太多：建議 news、classic。
- 每集至少 1 張直式卡（`tools/card.py`，`size 1080x1920`、`inline: true`、title 留空，內容 ≤12 字；impact 類會推近的版面加 `scale 0.9`）。
- 素材：`clips_candidates` 都還**沒 peek**，一定要先 `peek.py` 親眼看過再選，`note` 寫看到什麼；長 VOD 先用 `hotspots.py` 找段落。舊畫面要標年份或賽事（例：「2026 世界賽決賽」「2026 LPL 第一賽段」）。不要用對方頻道的內嵌大字幕畫面；有內嵌字幕就換段或調 zoom。
- 念法：詞典已加 Xiaohu 小虎、JunJia 俊嘉、HongQ 宏Q、JiaQi 佳琪、GALA、ZUIAN、WBG／iG／AL。**🔒 鎖定念法不得改**（見 claude-sync.md 最後一條）。
- 上集結尾預告下集（「下集告訴你」），下集開頭接上集。
- 自查：`say_check.py`、gap／silence、抽格（從 short.mp4 重新抽），完成後在 `docs/review_queue.md` 登記兩列「待審」，更新 `data/work/lpl_transfers/status.md`。

## 不要
- 不要上架、不要碰帳號。不要用 11-27 自做的 `01_LPL轉會大地震`（已作廢）。
- 不要把報導寫成官宣：Viper、Creme、JiaQi、Tarzan 的去向都只能說「據報導／傳出」；Viper 合約到期日只能說「據合約資料」。
