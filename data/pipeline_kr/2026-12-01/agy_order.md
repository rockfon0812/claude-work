# Antigravity 剪輯指令：2026-12-01 kr_lol（12-02 上架，2 支）

## 讀
- 選題單 `data/briefs/2026-12-01_kr-lol.json`（kr01、kr02；每個 item 的 editor_notes 一定要看）
- 規則 `.agents/rules/claude-sync.md`（最下面幾條：直式卡 inline、不要 layout fit、🔒 鎖定念法、🔒 **Shorts 設計封面**）、`docs/template.md`

## 交件
- plan：`data/plans/2026-12-01_kr-lol.json`（2 項）；輸出 `output/2026-12-01/gaming/`
- 先剪 kr01（Zeus 回歸首播，highlight 原聲＋繁中字幕），再剪 kr02（紅牛盃三年戰績，narrated）
- 每支 45–58 秒、**絕不超過 58 秒**；Yunxi 配音；CC BY 配樂（原聲段壓低）；loudness -14；無進度條、無片尾
- **每支 plan 都要寫 `cover`**：先 peek 親眼挑最有張力的一格（閉眼、模糊、被字幕擋住都不行），`text` 每行 ≤7 字；成品資料夾要有 cover.jpg
- kr01：每段先 `peek.py --every 1` 讀完整燒錄字幕再翻；原片底部韓英字幕用 `cover_subs` 霧化
- kr02：戰績只用 facts F1；2023 是 4勝1敗，不能說「每年都輸」；舊畫面標年份
- 自查：say_check、gap／silence、從 short.mp4 重新抽格；看 cover.jpg；在 `docs/review_queue.md` 登記「待審」；更新 `data/pipeline_kr/2026-12-01/status.json` 的 editor 欄

## 不要
- 不上架、不碰帳號；不改鎖定念法
