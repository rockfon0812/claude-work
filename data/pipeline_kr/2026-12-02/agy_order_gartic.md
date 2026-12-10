# Antigravity 剪輯指令：T1 畫畫遊戲直播精華（使用者 12-01 指定，1 支）

## 讀
- 選題單 `data/briefs/2026-12-02_t1-gartic.json`（g01；editor_notes 一定要看；抽格圖 data/work/gartic_sheet_380-570.jpg、gartic_sheet_570-756.jpg）
- 規則 `.agents/rules/claude-sync.md`、`docs/template.md`

## 交件
- plan：`data/plans/2026-12-02_t1-gartic.json`（獨立檔，不要動 2026-12-02_kr-lol.json）；輸出 `output/2026-12-02/gaming/03_<標題>/`
- highlight 原聲＋繁中字幕；45–58 秒、絕不超過 58 秒；Yunxi 只開頭、結尾各 1 句；CC BY 配樂（原聲段壓低）；loudness -14；無進度條、無片尾
- **plan 要寫 `cover`**：peek 親眼挑格，`text` 每行 ≤7 字；成品要有 cover.jpg
- 每段先 `peek.py --every 1` 讀官方韓英燒錄字幕再翻；原片字幕用 `cover_subs` 霧化
- 自查：say_check、gap／silence、從 short.mp4 重新抽格；看 cover.jpg；在 `docs/review_queue.md` 登記「待審」

## 不要
- 不上架、不碰帳號；不改鎖定念法
