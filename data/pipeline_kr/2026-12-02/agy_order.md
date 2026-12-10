# Antigravity 剪輯指令：2026-12-02 kr_lol（12-03 上架，2 支）

## 讀
- 選題單 `data/briefs/2026-12-02_kr-lol.json`（kr01、kr02；每個 item 的 editor_notes 一定要看）
- 規則 `.agents/rules/claude-sync.md`（直式卡 inline、不要 layout fit、🔒 鎖定念法、🔒 Shorts 設計封面）、`docs/template.md`

## 交件
- plan：`data/plans/2026-12-02_kr-lol.json`（2 項）；輸出 `output/2026-12-02/gaming/`
- 先剪 kr01（Keria 恐怖遊戲直播，highlight 原聲＋繁中字幕），再剪 kr02（Diable 五殺 Viper→接他位子，narrated）
- 每支 45–58 秒、**絕不超過 58 秒**；Yunxi 配音；CC BY 配樂（原聲段壓低）；loudness -14；無進度條、無片尾
- **每支 plan 都要寫 `cover`**：先 peek 親眼挑最有張力的一格（閉眼、模糊、被字幕擋住都不行），`text` 每行 ≤7 字；成品資料夾要有 cover.jpg
- kr01：每段先 `peek.py --every 1` 讀英文燒錄字幕再翻；Keria 視訊框在右下，反應鏡頭用 zoom＋focus 1.0／focus_y 0.95；原片字幕用 `cover_subs` 霧化
- kr02：只能說「報導／傳出」，不能說官宣；五殺那局 BFX 贏、系列賽 BLG 3:2 贏；英雄名官方台灣中文（吉茵珂絲、伊澤瑞爾）
- 自查：say_check、gap／silence、從 short.mp4 重新抽格；看 cover.jpg；在 `docs/review_queue.md` 登記「待審」；更新 `data/pipeline_kr/2026-12-02/status.json` 的 editor 欄

## 不要
- 不上架、不碰帳號；不改鎖定念法（assets/tts_pronunciation.json `_locked_by_user`）
