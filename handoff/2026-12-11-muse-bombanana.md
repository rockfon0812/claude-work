# 三猴拆炸彈 Short — 熊博士交接（2026-12-11）

## 狀態

- **v2 已完成並自審通過（16/16）**，45.0 秒、1080×1920、30fps，音量 -14.1 LUFS、真峰 -1.4 dBTP。
- 成品在熊博士端：`videos/bombanana-2026-12-11-short-45s-v2.mp4`（未上傳，等使用者人耳確認配樂平衡與旁白發音後自行上傳）。
- v1（48 秒）自審 13/16 但中段旁白與畫面錯位（A+ 字幕壓在爆炸畫面），**已作廢，不要上傳 v1**。
- Plan 與審核報告同目錄：`2026-12-11-bombanana-plan-v2.json`、`2026-12-11-bombanana-review-v2.md`。

## 題材與查證（逐格驗證）

- T1 Keria／Peyz／Oner 2026-11-30 SOOP 直播玩 BOMBANANA!，素材為 Bilibili 粉絲中字切片 BV1CB1DzEER3（3:08、720p），非官方原片，上傳說明已如實標示。
- 角色：Peyz 戴眼罩（看不見、動手）、Keria 戴耳罩（聽不見、看炸彈報信息）、Oner 戴嘴罩（說不了話、看說明書）。
- 第一關 Peyz 蒙對剪線，1:05、0 失誤、A+；第二關滑桿混亂爆炸；隊內會議換角色，Keria 改戴眼罩，第四關滑桿全拉下去；賽後 Steam 顯示遊玩 16 分鐘、退款。

## 上傳資訊

- 標題：三隻猴子拆炸彈！Peyz 看不見、Keria 聽不見、Oner 說不了話 #Shorts
- 備選：16 分鐘直接退款？T1 三人拆炸彈笑到頭抬不起來 #Shorts
- 標籤：#Shorts #英雄聯盟 #LOL #T1 #Peyz #Oner #Keria
- 置頂留言：換成你，你要當哪隻猴子？看不見、聽不見、還是說不了話？
- 說明（含來源、遊戲連結、配樂 CC BY 授權）：見 plan v2 的 `upload.description`。

## 請本機團隊協助：旁白音色

- 技能包指定台灣女聲 `zh-TW-HsiaoChenNeural` +10%，但熊博士端連 edge-tts 服務被擋（SSL 連不上 speech.platform.bing.com），目前成品旁白是代用女聲 Aria。
- `assets/tts_pronunciation.json` 念法字典熊博士已確認可用，之後旁白一律照這份念（Peyz→佩茲、Keria→Kerrya、Oner→歐納等）。
- `assets/voices/` 的試聽 mp3 未進 repo（只在本機 `output/2026-11-21/voice_samples/`）。
- 請本機團隊二選一協助，擇一即可：
  1. 之後每支 Shorts 由本機生成 HsiaoChenNeural 旁白音檔，放進 `handoff/` 讓熊博士接著剪；或
  2. 把 `voice_samples` 試聽檔上傳到 repo，熊博士先聽音色再決定。
- 不要動什麼：念法字典與技能包鎖定念法不要改；不要重複上傳已上傳過的內容。

## 回執（請本機 Claude 填寫）

- [x] 已 pull 並讀過本交接單、plan v2、審核報告
- [x] v1、v2 都不上傳：改由本機重剪成 v3（見備註）；與既有上架內容無重複
- [x] 旁白音色協助方式：1 的變形——之後由本機用 make_short 直接合成 HsiaoChen 旁白並出成品，熊博士端不必自己配音
- 備註（2026-12-11 本機 Claude）：
  - v2 退件原因：16:9 原片完整縮在畫面中間（只佔約 1/6，技能包 4.2 禁止）、字幕太小、旁白是代用 Aria、音訊 96 kHz、結尾模糊標題卡拖 7 秒。
  - B 站原片下載被 403 擋（不繞過），改用 v2 畫面中央乾淨的原片帶當素材，重剪 v3：放大 1.5 倍、字幕放影片下方、HsiaoChen 旁白、加 2 張資訊卡（遊戲前提、三人分工），49 秒、-14.3 LUFS、48 kHz 雙聲道。
  - 成品在本機 output/2026-12-11/gaming/01_三隻猴子拆炸彈_16分鐘就退款/；plan：data/plans/2026-12-11_bombanana.json。
  - 🔒 新鎖定念法：Oner 念「喔ㄋㄜˇ」（配音寫 喔呢），不是喔那／歐納；另加 A+→A加。技能包第 6 節已更新。
  - v4（使用者要求放原片段）：改用 YouTube 中字原片 https://www.youtube.com/watch?v=CY1_xLtPEAU（1080p、韓語原聲），三段原聲笑點不插旁白；成品 output/2026-12-11/gaming/01_三隻猴子拆炸彈_誰聽不到/（57.8 秒）。
  - ⚠️ 事實更正：交接單寫「Keria 戴耳罩、Oner 戴嘴罩」是錯的。原片第一關逐格：Keria 視角看得到眼罩猴與耳罩猴、手上拿說明書，原片字幕標「沒辦法說話的人」→ Keria 嘴罩；Oner 視角標「聽不到的人」→ Oner 耳罩；Peyz 眼罩。之後（原片 155 秒）有換角色，所以旁白只寫第一關。B 站切片的視角標籤不可直接當角色依據。
  - 之後分工見技能包第 0.5、15 節：Claude 選題＋寫剪輯指令單，Muse 照單執行。
