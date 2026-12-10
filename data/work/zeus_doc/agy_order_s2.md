# 剪輯指令：導流 Shorts S2「T1 團長：簽他到 2029，因為他太強」（Claude Code 派給 Antigravity，2026-11-28）

使用者 11-28 決定：S2 不等長片，先單獨做，**11-29 前上架**。

## 規格（照方案書 `data/work/zeus_doc/方案書.md` 的 S2 欄）
- 45–52 秒，9:16，highlight 模式（原聲為主，加短旁白），look `classic`。
- 第一格：霓虹「2029」，T1 官方宣傳片要**靜音**，配我們自己的 boom 音效和旁白「簽到 2029」。
- 結構：團長原聲 → Zeus「想簽多年約」→ 數據卡（2023、2024 世界冠軍，MSI FMVP）→ 「最擔心見面會尷尬」→ 接回 2029。
- fact：F34、F35（T1 官方 X 寫「2029년까지」，official）、F37；卡片另外用 F09、F13、F24。
- 片段秒數和說話者，以長片腳本對過的為準（`data/work/zeus_doc/腳本.md` 的對秒表；記者會 8Cvj3EjwJbA：右座是團長，中間是 Zeus）。記者會要用 zoom 裁掉下緣的韓文題目框，credit 寫 Kukinews。
- 旁白：zh-CN-YunxiNeural。字幕白字黑框、不加黑底。不要進度條，不加片尾。
- 含版權音樂的話，一定要 ≤60 秒。

## 交付
- plan：`data/plans/2026-11-28_zeus-s2.json`
- 成品：照工具預設放在 output/2026-11-28/
- 自查後在 docs/review_queue.md 登記「待審」。不要自己標 PASS。

## 硬規則
只用本機檔；不上傳、不碰帳號；不寫 docs/STATE.md；**不要改長片的 shots.py 和 plan**（另一個 Antigravity 正在算長片）。
