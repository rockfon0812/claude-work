# 重剪指令：世界賽決賽開場秀 v4（2026-11-27 晚，Claude Code 派給 Antigravity）

## 使用者原話
「第一部太碎了，把 ahri 片段與 akali 片段完整保留，最後再加上一點第二段表演與結尾」

## 要改的地方
v3 第一部（S1 S2 S3）在同一首歌裡跳剪，聽起來很碎。v4 改成：

1. **阿卡莉（Soyeon）完整段**：原片約 72 秒的 AKALI 字卡起，到 76–102 秒 Soyeon 獨唱（MORE 饒舌）唱完為止。中間不剪。
2. **阿璃（Miyeon）完整段**：原片 219 秒的 AHRI 金色字卡起，到 222–243 秒 Miyeon 獨唱 POP/STARS 唱完為止。中間不剪。
3. **一點第二段表演**：True Damage〈Know My Name〉，取一小段就好，約 5–8 秒。建議用 v3 的 S4（620.8–627.72，Soyeon 韓文饒舌）。
4. **結尾**：開場秀的收尾，可以沿用 v3 的 C 段（666.58–697.87：環形螢幕 → 歌手與獎盃 → 選手進場 → 獎盃 → 全景）。要是太長，就從前面砍，保留最後的收尾畫面。

順序照原片時間：阿卡莉 → 阿璃 → True Damage → 結尾。
FIRESTARTER（v3 的 S3）這次拿掉。

## 剪接規則
- 每段的起點和終點，要找樂句或小節線，聲音不能斷在半句。要找拍點可以用 `tools/listen.py` 或你自己的方法；有實際對照才算數。
- 1、2 段內部一刀都不能剪，要原片連續播放。
- 段落之間可以用 `flash` 或 `cut`。換歌的接點要接得順（make_short 已經有 20 ms 淡出）。
- 長度：完整保留兩段後一定會超過 58 秒。**以使用者要求為準，不要為了壓長度去剪 1、2 段。** 目標 75–95 秒（YouTube Shorts 上限 3 分鐘）。超過 95 秒就先縮短結尾。

## 沿用 v3 的設定（不要動）
`look: elegant`、`layout: zoom`、`zoom: 1.6`、`orig_volume: 1.0`、`bgm: none`、`auto_sfx: false`、`progress_bar: false`、`loop: true`、`loudness: -14`、`loudnorm: linear`、`sub_size: 68`。
字幕維持白字黑框、不加黑底。
`facts` 全部保留，不要新增沒有出處的事實。

## 字幕
照新的段落時間重寫，用原片秒數。建議：
- 阿卡莉段：「K/DA 阿卡莉：i-dle SOYEON」→ 獨唱中段「MORE 饒舌 原唱本人」
- 阿璃段：「K/DA 阿璃：i-dle MIYEON」→「POP/STARS 首演 8 年後」
- True Damage 段：「兩團的阿卡莉 都是 Soyeon」
- 結尾：沿用 v3 的 C 段字幕（7 年後回歸／Know My Name／選手登場／BLG 3:1／你最喜歡哪一段？）
F8 寫的順序是 Soyeon MORE 先、Miyeon POP/STARS 後，跟這個順序一致。

## 檔案
- plan：改寫 `data/plans/2026-11-27_worlds-ceremony.json`，`revision` 欄寫 v4 和使用者原話。v3 已備份在 `data/work/worlds_ceremony/plan_v3_backup.json`。
- 輸出：照舊放 `output/2026-11-27/gaming/01_世界賽決賽開場秀_兩團阿卡莉同一人/`。v3 影片已備份在 `data/work/worlds_ceremony/short_v3.mp4`。
- 原片：`data/work/worlds_ceremony/LQtV-iOwijY.mkv`。只能用本機檔，不要上網重抓。

## 自查之後
1. 列出每一段的原片起訖秒數，說明是對到哪一個樂句或小節線。
2. 列出成品裡每個接點的時間（給使用者親耳聽）。
3. 在 `docs/review_queue.md` 登記「待審（v4）」，不要自己標 PASS，由 Claude Code 審。
4. 不上架、不碰帳號。
