# 上架包：Zeus 生涯紀錄片（長片，2026-11-28 審）

**PASS 14/16，可上架（Claude Code 審片）**。另有一個可選的改善（見最後），不做也可以上。

## 檔案
`output/2026-11-27/gaming/01_離開_T1_的兩年_Zeus_回家了/long.mp4`（**v3：中文英雄名＋動動熊熊片尾**，9:18，1920x1080，-14.4 LUFS；備份 data/work/zeus_doc/long_v1_en.mp4、long_v2_zh_endscreen.mp4）

## 上架前請你親耳聽（重點）
- **v2 念法**（11-29 依使用者意見：英雄名照官方中文、Wooje 念烏ˇJ）：Wooje 約 0:42；關 1:47／2:07／2:51／6:01；杰西 2:14；犽凝、厄薩斯 2:51；藍寶、古拉格斯 3:12；斯溫 5:56；蒙多醫生 6:01。另外 Canna 0:57、安雄基 4:08 也聽一下。
- 配樂全停的接點：2:04–2:08。
- 原聲音量：MSI 口譯 6:26–6:54、Sheep 訪問 7:21–7:29、記者會 7:56–8:43。

## 標題（使用者 11-28 選定）
離開 T1，他反而拿到生涯第一座 MSI｜Zeus 回家前的兩年

## 縮圖（已做好）
`output/2026-11-27/zeus-doc_縮圖.png`（1280x720，PNG，約 520 KB；在 Studio「上傳縮圖」選這個檔）
- 畫面：2024 世界賽頒獎台 Zeus 的背影（背號 ZEUS，取自 LoL Esports 官方轉播），紅黑調色、閃電打在肩頭，大字「回家了」。
- 重做：`data/work/zeus_doc/thumb/make_thumb.py`（改字或位置後重跑）。

## 說明欄
Zeus（崔祐齊）2026 年 11 月 25 日回到 T1，合約到 2029 年。這支影片從 2021 年 17 歲出道講起：2022 世界賽決賽輸 DRX、2023 世界賽決賽 MVP、2024 二連霸，2024 年 11 月離開 T1 加入 HLE，2026 年拿下 MSI 冠軍與決賽 MVP，再回到 T1。12 月 5 日紅牛盃的 T1 名單沒有他（Red Bull Gaming 官方：加入 T1 前已排定的個人行程）。

0:00 他回來了
0:36 17 歲的完美賽季
1:42 最痛的一夜到二連霸
3:41 帶著兩座冠軍離開
4:57 在 HLE 拿下 MSI
7:08 兩年後的答案
8:39 下一場，還要再等

主要來源：
- T1 官方 X（回歸、合約到 2029）：https://x.com/T1LoL/status/2125533615476150694
- T1 官方 X（2024 離隊）：https://x.com/T1LoL/status/1858878534296760535
- HLE 官方 X（2024 加入）：https://x.com/HLEofficial/status/1859220209690980645
- Red Bull Gaming 官方 X（紅牛盃名單）：https://x.com/redbullgaming/status/2126257247974039763
- 比賽數據：LoL Esports 官方轉播、Leaguepedia

比賽畫面：LoL Esports、LCK Global；記者會：Kukinews（쿠키뉴스）；訪問：Sheep Esports、Caedrel Clips；T1 官方 YouTube。
音樂：Killers、Heroic Age、Crossing the Chasm、Five Armies、Volatile Reaction、Deliberate Thought、Inspired、Carefree — Kevin MacLeod (incompetech.com)，CC BY 4.0 授權 https://creativecommons.org/licenses/by/4.0/
旁白為 AI 語音，熊博士為頻道角色。本片為二次創作，原始畫面版權屬原作者、賽事主辦單位與 Riot Games 所有；如權利人希望下架請留言告知。

## 標籤
Zeus, T1 Zeus, 崔祐齊, Zeus 回歸, Zeus 紀錄片, T1, HLE, Hanwha Life Esports, LCK, MSI 2026, Worlds 2023, Worlds 2024, 英雄聯盟, League of Legends, T1 2027, Faker, 熊博士

## 置頂留言
他穿回 T1 戰袍的第一場，你最想看他對上誰？👇

## 片尾畫面（Studio 設定）
最後 8 秒是動動熊熊片尾（和之前長片一樣），在這 8 秒放：2 支影片（建議 S2「T1 團長：簽他到 2029」和 2027 LCK 陣容那支）＋訂閱按鈕。

## 上架後
- 把 S2 的「相關影片」改連這支長片，置頂留言補上連結。
- 導流 Shorts S1（MSI 翻盤）、S3（三屆世界賽決賽）照方案書做，長片上架後隔天、2–3 天各上一支。

## 上傳時要勾的
「變造或合成內容」：旁白是 AI 語音，依說明勾選。

## 版權
- 比賽片段單段最長約 10 秒；精華影片剪在配樂出現前；有音樂風險的段落全部靜音；配樂只用 CC BY。
- 長片被聲明通常是收益歸權利人，不會像 Shorts 超過 60 秒那樣全球封鎖。上傳後看一下 Studio 的「著作權」欄位，有聲明跟我說是哪一段。

## 可選改善（v2，不做也可上）
數據卡合計約 295 秒，超過全片一半，而且都是黑底靜態卡，連續看會有簡報感，可能影響中段留存。改法：給 card.py 加「背景圖」功能，把相關比賽畫面壓暗、模糊後墊在卡片底下，再重算有卡片的段落（片段有快取，不用全部重跑）。
