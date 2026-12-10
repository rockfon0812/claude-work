# asmr（ASMR 火紅長片剪短）— 領域經驗（40 行以內）

更新：2026-11-17 下午（第二批吃播；選題單 `data/briefs/2026-11-17_asmr-mukbang.json`；第一批 `2026-11-16_asmr.json`）

## 規則（使用者 2026-11-16 確認；11-17「多專找吃播」）
- 全程純原聲：`mode: highlight`、`bgm: "none"`、`auto_sfx: false`、硬切。字只用 6 字內事實字卡（食物名、創作者字幕翻譯、我們量的音量）。
- 不做：性暗示（舔、吸手指、嘴唇包住食物往外拉、紅唇嘟唇特寫）、未成年、大胃王／催吐／辣度挑戰、動物活體（軟殼蟹前處理那類）。
- 原創性：每支要有「口感分類＋對比敘事＋事實字卡（或我們量的數據）」，三支結構不同，不可同模板換素材（docs/shorts_growth.md）。

## 哪一類最紅
- 第一批（11-10～16）：挑豆子直播 5,748 萬＞磁力板≈史萊姆＞動力沙＞吃播（大頻道、爆款比低）。
- 吃播長片（11-17）：本週爆款比高的是挑戰／直播（BUBBA CHOP 37 倍、hard living girl 14 倍），不是純原聲；純 ASMR 吃播本月最強是甜點：Stella ASMR RRJJGdZCGE0 27 天 742 萬（294 萬訂閱，2.5 倍）。中型頻道本週沒有吃播爆款。
- 吃播 Shorts 長紅：彩色軟糖／果凍、糖果、主題色甜點（closer food 1,248 萬、Dangbee 607 萬、FA ASMR 519 萬，多是 2021–23 老片）；近期 Oichiii 咬糖花瓣 911 萬、Christopher Gonzalez 咬冰 50 萬。第一格都是已經咬下。
- 두쫀쿠（杜拜Q餅＝開心果醬 Q＋卡達伊夫脆）2025 底韓國爆紅，本月仍在吃播標題出現。

## 關鍵字
- 有效（find_videos `--query`）：week「ASMR mukbang」「먹방 ASMR」「ASMR eating sounds」；month「ASMR candy eating sounds」「dubai chocolate ASMR eating」「찹쌀떡 먹방 ASMR」「두쫀쿠 먹방」「젤리 ASMR 노토킹」。
- 無效：「咀嚼音 ASMR」「吃播 ASMR」（中文幾乎沒有）、「earth jelly ASMR」（洗出 Craft ASMR 挖果凍硬幣，不是吃）、「kohakuto ASMR」「ASMR ice eating」（冰淇淋或直式 Shorts）、「탕후루 ASMR」（搬運合輯）。
- 抓不到本週 Shorts 排行：yt-dlp 搜尋的 Shorts 篩選、/hashtag/…/shorts 都回 0 筆；只能 ytsearch（混老片）＋reference.py。

## 好來源（已驗畫面＋整支聲音）
- DDM ASMR 땅규 `qq8PcYcErKs`（炸雞，90.5 萬；底噪 -46／中位數 -39 dB，無說話無配樂；固定機位正臉）。
- KIMI ASMR 키미 `8y25_dsZZAI`（彩虹糖果，27.3 萬；英文字幕是創作者寫的品項說明＝事實來源；底噪 -35／-25 dB 最吵；有交叉淡化；汪汪隊糖果罐入鏡）。
- Haeeon Eats해언 `K51Apzgapho`（水果麻糬切面，73.6 萬；**說明欄禁止未經許可使用**；0–37、500 秒後有配樂）。
- Stella ASMR `RRJJGdZCGE0`（甜點，長片用；紅唇特寫、品牌多；0–10 秒疑似配樂）。第一批：Sahil、Mitch Miole、MIYU、Cracksy。
- 不用：GONGSAM（配樂）、Nuriku（燒入字幕）、먹보부부（剪活蟹）。

## 驗聲音的方法（聽不到，用這套）
1. `-f ba` 下載整支音軌（10–20 MB，幾秒）→ `listen.py --file` 整支判斷說話（12–17 分鐘約 3–5 分鐘）。
2. 每 2 秒頻譜中位數找 100–3000 Hz 突出 10 dB 的音調峰：配樂會有（GONGSAM 21/29 區塊），咀嚼沒有（DDM 0/366）。零星單塊多半是包裝吱聲。
3. 50 毫秒 RMS：第 10 百分位＝底噪、中位數＝一般音量；底噪＋6 dB 以下 ≥0.1 秒＝咀嚼空檔，切點放空檔中間。腳本範本在選題單 verification.method 描述。
- **網路問題（11-17）**：本機 IPv6 連 YouTube 會卡死（yt-dlp 停在 Downloading webpage）；加 `--force-ipv4` 或用只回 IPv4 的 sitecustomize 才能跑。已回報主對話。
