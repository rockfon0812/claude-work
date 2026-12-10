# xhs（小紅書搬運：萌寵）— 狀態與經驗（收工時改寫，60 行以內）

更新：2026-11-17 晚（極簡二創 3 支交件）

## 狀態
- **新格式「極簡二創」（使用者 11-17 傍晚定案，取代第 2 集合集）**：一支爆款做一支 Shorts；原片幾乎不剪（≤58 秒、長度照原片）；
  只加三樣：開場字卡大標（8 字內）、2–3 句動物內心 OS（say 放在時間相接的片段，不跳剪）、出處「小紅書 @作者（搬運）」。
  不加轉場／音效／推拉（auto_sfx false、transition cut、fx "none"）；原聲是賣點 orig_volume 0.7–1.0；配樂可不放。
- 交件（待統籌審）：plan `data/plans/2026-11-17_xhs-pets.json` 第 2–4 項；選題單 `data/briefs/2026-11-17_xhs-pets-02.json`。
  - 02_親一下_叫一次（12 秒，rednote @橘白小芝芝，classic，HsiaoChen，無配樂）
  - 03_牠有話要說（13 秒，B 站 @小猪音音呀，elegant，HsiaoYu，無配樂）
  - 04_蓬鬆度歸零（16 秒，B 站 @小花花的每一天_，classic，HsiaoChen，原聲靜音＋Happy Bee）
- 第 1 集合集（01_為了一口吃的）統籌 15/16 PASS。

## rednote（小紅書）怎麼抓
- xiaohongshu.com 台灣 DNS 擋；agent-reach 小紅書站內搜尋失敗、xhslink 還原 rednote 是 404（主對話 11-17 實測）→ 不再試。
- 能用的：主對話用使用者 Chrome 搜出清單（tsv：id、xsec_token、讚藏分享）。下載網址
  `https://www.rednote.com/explore/<id>?xsec_token=<token>&xsec_source=pc_search`，yt-dlp 不登入可抓；token 幾小時會失效，先下載。
  加 `-S res:1280`（有一支 .mov 925 MB）。讚數以 tsv 為準。上傳資訊／manifest 裡的網址要去掉 xsec_token。
- **熱門前 30 名只有 1 支完全合格**：AI 生成、原作者配音劇場、新聞號、韓劇剪輯、合輯花字佔大半。先刷掉：作者名含事務所／搞笑、
  畫面有「網友：」字卡、貓狗穿衣服做人類活動（AI）、全程對白字幕。

## B 站怎麼找／怎麼抓
- 搜尋：`agent-reach bilibili search "<詞>" --limit 20`（沒有排序、沒有上架日；同平台間隔 ≥10 秒）。熱門：`agent-reach bilibili hot`
  只有 50 支、萌寵很少；公開 API `x/web-interface/popular?ps=50&pn=N` 可翻 10 頁、用 tname 篩喵星人／汪星人（有 pubdate）。
- 上架日與讚：`yt-dlp -J`（upload_date、view_count、like_count）→ 每日播放＝播放÷天數、讚率＝讚÷播放。
  view API（x/web-interface/view）回 412；動物圈 ranking/v2 回一年多前的舊榜，別用。
- 下載：`upos-sz-mirrorcosov.bilivideo.com` 常回 HTTP 567；用 `-f "bv*[url*=akamaized]+ba[url*=akamaized]"` 重試可過（節點每次解析不同）。
  make_short 直接寫 B 站網址，11-17 兩支都一次成功。
- 季節詞（初雪、暖氣、被窩）搜得到量，但不少是 AI（貓子柒「今天去看雪」）。

## 做法經驗（極簡二創）
- 版面：直式原片滿版。classic／elegant 大標全程在 y≈180–280；impact／pop 開場大標在 y 422、逐詞字幕固定 y 0.66（常壓到臉）；
  classic 字幕在下緣（離底 440）。原片頂端有原作者花字時用 classic，大標剛好在花字上方（比熊那支貼邊但沒蓋到）。
- 想把字卡放在任意高度：impact＋`title_seconds: 0.001` 可關掉內建大標、改用 callout（有 y）——但淡出時容易壓到動物，慎用。
- OS 放在原片自然停頓或動作點（audio_check 的死寂段剛好）；有叫聲的段落不放 OS。原聲在 OS 出現時不會自動壓低（只有配樂會），只能調整體 orig_volume。
- 出處只能放在畫面下方置中（y=H-400、30px），工具沒有「角落」選項。
- 語音：YunJhe 11-17 晚連續「No audio was received」（短句、長句都失敗），改用 HsiaoChen。
- 交件前每支跑 sheet（0.5 秒）、gap_check、listen --file、audio_check；sheet 抓到 OS 時機比畫面早（毛還沒濕就說「我的毛呢」）。

## 使用者回饋
- 11-17：「重點是會短期爆紅的 shorts 搬運」；「小紅書直接搬運，角落註明搬運就好」→ 定案為極簡二創（仍要字卡＋OS）。
