# 算圖指令：Zeus 生涯紀錄片長片（Claude Code 派給 Antigravity，2026-11-28）

腳本已由統籌審過，PASS 15/16。**不要改內容**，只負責算圖、自查、修技術問題。

## 使用者 11-28 的決定
- 旁白：zh-CN-YunxiNeural（熊博士全頻道統一的聲音）。shots.py、3 個 anim json 都已改好，plan 也已重新產生（9:23.2）。
- 主標題：「離開 T1，他反而拿到生涯第一座 MSI｜Zeus 回家前的兩年」；縮圖大字「回家了」。

## 步驟
1. 讀 docs/reviews/2026-11-27_zeus-doc.md 第 7 節（算圖後的複審清單）和 data/work/zeus_doc/腳本.md 最後面的算圖順序。
2. 熊博士三段：`tools/anim_bear.py render data/anim/zeus_doc_{intro,bridge,cta}.json --aspect 16:9`（參數以檔頭為準）。算完量實際長度，跟腳本差超過 1 秒，就重跑 `data/work/zeus_doc/build_plan.py`。
3. 先算 0:00–3:37 試看：記者會 zoom 有沒有露出韓文題目框；y=0.19 的跳字有沒有壓到卡片標題；開頭 3 秒大標和第一句字幕有沒有疊在一起。有問題就改 `data/work/zeus_doc/shots.py`，再跑 build_plan.py。**不要直接改 plan。**
4. 全片算圖：`tools/make_short.py data/plans/2026-11-27_zeus-doc-long.json`（長片會自動快取片段）。
5. 自查：總長、LUFS（目標 -14）、靜音空洞、字幕同步，每 30 秒抽 1 格做成接觸表；人名念法（崔祐齊、Canna、Mundo、Zeka、Untara、安雄基）列出秒數，給使用者聽。
6. docs/review_queue.md 登記「長片待審（Claude Code）」。不要自己標 PASS。

## 硬規則
只用本機檔和專案工具；不上傳、不碰帳號；不寫 docs/STATE.md；不用變調、鏡像、改速。
