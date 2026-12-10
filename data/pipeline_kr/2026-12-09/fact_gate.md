# 12-09 批事實關（領導者 Claude Code，2026-12-08 12:25）

結論：**剪 kr01、kr02 兩支。kr03 暫停，不剪。** Editor 先讀本檔，再讀 `data/briefs/2026-12-09_kr-lol.json`。

## kr01 Oner 找原唱教唱歌（wr9h36dv3Mo）：PASS，下面 3 點照改
1. **不要寫「范鎮」**：那是自己音譯的中文名，沒有出處。說話者標籤寫「（原唱）」，要寫名字就用「Bumjin」；標題、旁白也一樣。
2. **c4 的「반박에 들어갔」翻成「差了半拍」**，不要寫「慢半拍」。原文沒有說是快還是慢；topic、投票選項 C 裡的「慢半拍」也一起改。
3. **c2 播歌的部分**：182.5–189.8 秒背景在放〈인사〉翻唱，音量還開到最大，這是音樂 Content ID 的風險。原片放歌的聲音最多留 3 秒，建議從約 187 秒開始剪；也可以只取 Oner 摀耳的畫面，下一句馬上接原唱的提問。不准用變調、改速之類的手法處理。

## kr02 Oner×Peyz 單排撞敵隊（YHHzLYWUFTA）：PASS，下面 3 點照做
1. c2、c3 是鏡頭外的 Oner 在說話（左側圓形頭像），畫面上只有 Peyz 的框。**照選題單的 speaker_rule_note 做：放大遊戲畫面，或不標說話者**，絕對不准在 Peyz 臉上標（Oner）。
2. 字幕不要放「ㅋㅋㅋ」，改成「哈哈」或直接刪掉；也不准加原話沒有的字。
3. 片中出現「34 比 14」或 KDA 的話，要照 510 秒的計分板親眼核對，對不上就不放。
- 備註：c2 的 402–411 秒、c4 的 491–496 秒，和 W50-2 長片的 V14、V16 是同一段。這是 Shorts 幫長片導流的正常重疊，不用改。

## kr03 前 T1 教練 Tom 爆料（mNDHQgAo6nc）：暫停，不剪
- 來源是三手轉述：Tom 的韓文實況 → Reddit 網友英譯 → Caedrel 照著念。directive 要求「須確認官方或本人原片」，這次沒有找到 Tom 的原實況。
- 內容有對不上的地方：
  - Tom 的頭銜，選題單裡同時寫「代理總教練」和「冠軍教練」。
  - Peyz 到 2027 年才加入 T1，「Tom 在正式比賽中對 Peyz 喊不要閃現」是在什麼背景下說的，沒有查清楚。
- 膽結石開刀是個人健康的事，照禁區規則也要小心處理。
- 要恢復這支，Scout 需要補上：Tom 本人實況的網址和秒數、Tom 現在的正式頭銜（附網址）、Peyz 那句話的背景。補齊之前不進 Editor。

## 共通
- 照 `agy_order.md` 和選題單的 editor_new_rules_1208 做：臉要和說話者一致；字幕不能比原話多；交件前跑 listen.py --file 自查。
- 12-08 起短片不做領導者成品關，自查結果寫進交件說明。

## 12-09 更正與取消（領導者）
- 更正：Peyz 不是「2027 年才加入 T1」。T1 於 2025-11-19 官宣 Peyz 加入 2026 賽季，合約到 2028，前一季在 JDG（report）：https://www.invenglobal.com/articles/19914/t1-signs-former-geng-ad-carry-peyz-as-kerias-new-bot-lane-partner
- kr01 取消：同內容已上架 PHqMW_ZCdZI。kr02 取消：與 XBVSBXjeGzo 同來源同段（YHHzLYWUFTA 384–430／490–497 秒）。使用者 12-09「內容不要與之前上傳內容重複」。

## 12-09 加開事實關（領導者，09:20）— 選題單 data/briefs/2026-12-09_kr-lol_extra.json
- 來源核對（yt-dlp metadata）：nWI3nocEdDg＝T1 官方 12-08、44.0 萬播、488 秒；GBE3qEF2OTM＝Hanwha Life Esports 官方 12-07、59.9 萬播、701 秒；2Sks8K9oEAM＝Kiin official 12-07、22.4 萬播、320 秒。皆官方／本人頻道。
- 重複比對：三支來源都不在 used.json／plans；x01 與 XBVSBXjeGzo 同人物不同事件（燉雞外送 vs 買車／撞車）→ 可。
- **PASS：x01（kr04）、x03（kr05）、x04（kr06）**。x02 是 x01 下集，留到 12-10 以後。
- 事實限制：
  - HLE 拿下 MSI 2026（2026-07-12 大田，3–2 BLG，report）：https://dotesports.com/league-of-legends/news/hanwha-life-esports-win-msi-2026 ；Korea Herald https://www.koreaherald.com/article/10806995 。
  - Gumayusi 2026 球季起就在 HLE（MSI 2026 冠軍成員），**不能寫成「剛加入 HLE」**；可寫「前 T1 下路」。集合日是 2027 新陣容（Zeka、Kiin 等），Kiin 加入見 Strafe。
  - Gumayusi 說的「LCK、First Stand 已經有了」年份沒查，不做字卡。「遲到賄賂」黃字說話者不明，不可歸給 Gumayusi。「한정선」只照字幕譯「限量品」。
  - 合約：Oner、Peyz 到 2028，Zeus、Faker、Keria 到 2029（Strafe 11-25，report）：https://www.strafe.com/news/read/t1-officially-announces-zeus-return-for-2027-lck-season/ —— 不要寫「五人都到 2029」。
  - x04 Umti 字卡寫「2027 T1 教練」（11-25 官宣，演講在 11-23）。
  - 畫面臉和說話者對不上的段（x03 173／182／185 秒；x01 38 秒、開頭求拒絕者）一律不標名字。
  - T1／HLE 官方剪輯版可能全片或蒙太奇段有配樂：nWI3nocEdDg 避開 150–200、224–310、332–400、423–467 秒；HLE 片要剪輯自己用 audio 檢查判斷，原聲段盡量短、以對話為主。
