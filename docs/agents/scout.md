# scout（素材靈感部門）— 狀態與經驗（收工時改寫，60 行以內）

更新：2026-12-09 晚（長片研究包，Claude Code 子代理）

## 狀態
- **最新交件：選手檔案 No.01 Keria 研究包**
  - `data/work/keria_file/research.md`：時間線、本人原話、轉折點、觀點問題、素材清單。
    **data/work 會被 housekeeper 清掉，要請總監搬走。**
  - `data/briefs/2026-12-09_keria-file.json`：kf00 長片＋kf01–04 四個 Shorts 模組，附 dup_check 與 project 區塊。
  - 等總監裁示三件事：①LoL Esports CASE FILES（-dyK1IYdbMo）是官方人物片，能不能當「官方訪談」引用；②系列名撞到官方的 CASE FILES；③Hall of Legends 畫面要不要放。
- 同日稍早：`2026-12-09_kr-lol_extra.json`（x01–x04）。待事實關的有：KI6fmOoNqno 標題「五人鎖到 2029」錯了，Oner、Peyz 只到 2028；x03 的 한정선 未查證；x04 Umti 的時序。

## 這次學到的（長片研究）
- **讀得到的一手來源**：
  - Inven 韓文版 `inven.co.kr/webzine/news/?news=<id>`：curl 可以直接讀全文，這是韓文原話最好的來源。Inven Global 英文稿常寫明對應的韓文原稿 id。
  - 스포츠서울：WebFetch 可以讀。
  - Daily Esports：原站難搜，DC 갤러리 `gall.dcinside.com/dailyesports/<id>` 有全文轉貼。
- **讀不到的**：Dot Esports、Sheep Esports、Leaguepedia 會回 403／402。Red Bull 回 403，Wayback 回 429。Liquipedia 要用 API：`liquipedia.net/leagueoflegends/api.php?action=parse&page=<名>&prop=wikitext&format=json`（curl 加 --compressed），裡面的 ref 會帶出官方推文和原始報導網址，很好用。
- **官方影片有人工韓文字幕，transcript.py 直接拿原話**：LoL Esports CASE FILES 系列、Riot《Hall of Legends》。
  例：Hall of Legends: Faker（xdfVomq3lAc）1305s，Faker 父親談 Keria 哭。
- **LoL Esports Flickr**（flickr.com/photos/lolesports/albums/<id>）：說明文字有人名、日期、地點，`license:0`＝All Rights Reserved。2022、2023 世界賽決賽的相簿不在上面。
- **官方 VOD 頻道**：
  - 舊賽事完整 VOD：「LoL Esports VODs and Highlights」，例如 2022 決賽 G5 是 TzsCRtzIhDE，3648s 是 KERIA 被擁抱。
  - 2026 全天轉播：「LoL Esports」，例如八強 KC 是 3bjMhxxyc-4。
  - 用 `yt-dlp ytsearch8:"<隊> vs <隊> Game N Worlds YYYY"` 就找得到。
- **長轉播找時間點**：先抓英文自動字幕，grep 選手名、「Nexus」「semifinal」。自動字幕會把 Peyz 寫成 Pays／Pyosik、Keria 寫成 Carrier、Neeko 寫成 Nico，要用這些錯字一起搜。
- Riot Legal Jibber Jabber 禁止「只加一點評論的賽事搬運」。長片一律解說主導，這條要寫進每份選題單的 risk。
- 研究型任務的 find_videos 沒用（只搜 day、week、month）。歷史素材改用 yt-dlp ytsearch。

## 有效／無效
- 有效：Inven Global 標題＋「Keria」、Strafe、One Esports（英文賽後記者會）、Korea Herald／Korea Times（賽果）。
- 無效：WebSearch 用韓文長句找特定原話，大多只回社群文。

## 下次該追
- Keria 長片如果開剪，補兩段：2026 四強輸 BLG 的官方畫面（找官方全天轉播 Semis Day 2）、2023 舉盃的官方 VOD。
- 下一份選手檔案先做同樣的研究包：Liquipedia API → Inven 韓文 → 官方 VOD peek。
- HLE Camp One 第 2 集、T1 STREAM HIGHLIGHTS 新片（休賽期 Shorts 例行題材）。
