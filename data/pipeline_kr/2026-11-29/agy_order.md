# 剪輯指令：11-30 上架的 kr-lol Shorts（Claude Code 派給 Antigravity，2026-11-29）

選題單：`data/briefs/2026-11-29_kr-lol.json`。**這次剪 kr01、kr03、kr04，共 3 支。kr02（Viper）還沒官宣，不要剪。**
照 `prompts/kr_lol/03_EDITOR.md` 和 `.agents/rules/claude-sync.md` 的規則做（11-28／29 剛更新過，請重讀）。

## 先剪急件
1. **kr01 HLE 2027 五人到齊**（急件，11-30 20:00 前上）。
   - Zeka 那句要寫「據報導合約到 2027」：官方只寫到 2026 賽季，見 F7b。
   - Gumayusi 的官宣片是 2025 年的舊片，畫面要標「2025」。
2. **kr03 T1 含水猜英雄**（≤30 秒）。
   - 英雄名念官方中文：Fiddlesticks＝費德提克。
   - 有已經離隊的 Doran 入鏡，要標「2026 世界賽期間」。
   - 原片內嵌的字幕和 T1 浮水印不能遮。
3. **kr04 紅牛盃倒數 5 天：G2 名單只公布兩人**。
   - 第一格用 card.py 自己做直式名單卡，見 first_frame_note。不要用 G2 的官方圖。
   - 不要猜那三個沒寫名字的位置是誰。

## 共用規格
- 配音 zh-CN-YunxiNeural；英雄名用官方台灣中文名。
- 字幕白字黑框、不加黑底；不要進度條，不加片尾。
- 數據卡直式 1080x1920、title 留空、layout fill。
- 響度 -14 LUFS；4 支的 look 不要重複（選題單有建議）。
- 素材每段先抽格對秒；有配樂的段落就靜音或換段。含版權音樂的片要 ≤60 秒。

## 交付
- plan：`data/plans/2026-11-29_kr-lol.json`；成品照工具預設放在 output/2026-11-29/。
- 每剪完 1 支，就在 docs/review_queue.md 加一列「待審」，不要自己標 PASS。
- status.json 的 editor 欄改成「N/3」。

## 硬規則
只用本機工具；不上傳、不碰帳號；不寫 docs/STATE.md。
