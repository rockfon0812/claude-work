# 上架發布包：2026-11-16 LCK 轉會期（預告）

統籌（品質審核與上架部）2026-11-16 晚出。我們不上傳，以下是給使用者自己上架用的文字。
審核分數：Shorts 15/16＝9.4 分（交件版 13/16＝8.1，統籌修正重算後）｜長片方案 14/16＝8.8 分（原稿 7.5，統籌修正後）。留存率、合規兩關都過。紀錄：`docs/reviews/2026-11-16_lck-transfers.md`

---

## 一、上架時限與上架前必查清單（先看這裡）

**時限：Shorts 必須在台灣 11-17（一）07:59 前上架。** 片中說「只剩最後一晚」「明早 8 點開市」，08:00 之後兩句都不成立——過了 08:00 就**不要上這支**，改做開市後的第二支。
建議今晚（11-16）22:00 前上架，讓今晚滑手機的人看到；最晚 11-17 07:30。

**上架前（最晚 11-17 07:00）查一次這四隊的官方 X／Instagram／Facebook，以及 Inven 英雄聯盟新聞列表（inven.co.kr/webzine/news/?site=lol）：**

| 如果看到… | 要改的地方（plan `data/plans/2026-11-16_lck-transfers.json` 的 segments，第幾段從 1 數） |
|---|---|
| **HLE 公告 Zeus 續約** | 第 1、4、5、6、15、16 段都在講 Zeus，鉤子「Zeus 的合約，只剩最後一晚」直接變錯。**這版不要上**，回報主對話改稿（鉤子改成另一位仍未公告的選手）。 |
| HLE 公告 Kanavi 續約 | 第 11 段 `say` 改「HLE打野Kanavi，已經官方續約」；`callout` 改 `{"text": "官方｜續約", "color": "official"}` |
| T1 公告 Doran 續約 | 第 8 段 `say` 改「Doran已經續約，T1五人全部有約」；`callout` 改 `{"text": "官方｜Doran 續約", "color": "official"}` |
| GEN 公告 Kiin 或 Canyon 續約 | 第 9–10 段：例如 Canyon 續約 → 第 10 段 `say` 改「打野Canyon已續約，Kiin還沒公告」；`callout` 改 `{"text": "官方｜續約", "color": "official"}` |
| DK 公告 ShowMaker 續約 | 第 12 段 `say` 改「DK的ShowMaker已經續約，淘汰後他說」 |
| 任何人**官方公告離隊** | 那一段的「到期」改「官方公告離隊」，跳字改 `official` 色；第 15 段「到期不代表會走」仍成立，不用改 |

改完之後的重算步驟（在專案根目錄，約 4–6 分鐘）：
1. `.venv\Scripts\python.exe tools\say_check.py data\plans\2026-11-16_lck-transfers.json --only 1`（每句都要 OK）
2. `.venv\Scripts\python.exe tools\make_short.py data\plans\2026-11-16_lck-transfers.json --only 1`
3. 說明欄（下方）的到期名單同步刪掉已續約的人。
都沒有新公告：直接上傳現在的 `output/2026-11-16/gaming/01_合約最後一晚_明早_8_點開市/short.mp4`。

**上架前請親自看／聽的地方（我們聽不到聲音、也無法 100% 認人）：**
1. 0–3 秒：男聲第一句的力道夠不夠、boom 會不會太大聲。
2. 整支：旁白底下的配樂是否「聽得到但不搶」（量測上沒有任何死寂段，但人聲與配樂無法分開量）。
3. 22–25 秒：畫面上戴圓框眼鏡、穿 T1 外套的是不是 Doran（取自 THIRD 標示「Doran 採訪」的段落，畫面本身沒名牌）。
4. 46 秒：ShowMaker 最後一句「감사하겠습니다」有沒有被切掉尾音。

---

## 二、Shorts（9:16，52 秒）

**標題（二選一）**
1. LCK 合約最後一晚：明早 8 點開市，誰到期？ #Shorts
2. Zeus、Doran、ShowMaker 到期｜明早 8 點 LCK 自由市場開門 #Shorts

**說明欄**
```
2026 年選手合約到期基準是 11 月 16 日 23:59（UTC），LCK 自由市場在台灣時間 11 月 17 日上午 8 點（韓國 9 點）開啟（韓媒 etoday 2026-11-13 報導，引用 Riot 全球規章）。
合約到期的主要一軍選手包括 HLE 的 Zeus、Kanavi，T1 的 Doran，GEN.G 的 Kiin、Canyon，DK 的 ShowMaker（etoday 依 Riot 全球合約資料庫整理）——到期不代表一定離隊，續約公告隨時可能出來。
【報導】韓媒 Inven（2026-11-02）：Zeus 在世界賽前拒絕 HLE 的提前續約提案，HLE 表示仍在協商。
【傳聞】Zeus 回 T1：只有社群討論，T1、HLE、選手方都沒有發表正式立場（뉴스워커 2026-11-11）。
T1 其餘四人這次沒有到期：Faker、Keria 到 2029（T1 過去的官方公告，經多家媒體轉述），Oner、Peyz 到 2028（媒體與社群整理）。
ShowMaker 原話取自 롤민일보 八強賽後採訪，中文字幕為翻譯。
資訊截至台灣時間 2026-11-16 晚間。旁白為 AI 語音。

畫面出處：Sheep Esports（Zeus 採訪）、THIRD[롤 백과사전]、롤민일보（Kiin、ShowMaker 採訪）、LoL Esports 官方轉播（LCK 頻道、Cielo-聯盟精華）
音樂：Crossing the Chasm — Kevin MacLeod (incompetech.com)，CC BY 4.0 授權 https://creativecommons.org/licenses/by/4.0/
本片為二次創作剪輯，原始畫面版權屬原作者、賽事主辦單位與 Riot Games 所有；如權利人希望下架請留言告知。
```
（音樂授權那一行不可刪。上傳時「變造或合成內容」依 AI 旁白的實際情況勾選。）

**標籤**：#Shorts #英雄聯盟 #LOL #LCK #LCK轉會 #自由市場 #Zeus #Doran #ShowMaker #Kiin #Canyon #Kanavi

---

## 三、長片（16:9，約 11 分 45 秒；目前只有腳本，工具還不能出橫式）

> 注意：長片還沒剪。等它做出來時多半已經開市，屆時腳本裡標【開市後更新】的 8 段要先改，下面的標題與說明也要跟著把「最後一晚」改成開市後的說法。以下是照目前「開市前版」腳本寫的。

**標題（三個角度）**
- 好奇心：Zeus、Doran、ShowMaker 合約同時到期：LCK 開市前最後一晚，哪些消息是真的？
- 恐懼損失：你支持的選手明天可能換隊｜LCK 合約到期名單＋每條消息的真假等級
- 反常識：到期不等於離隊：Zeus 回 T1 只是傳聞，LCK 轉會期真正確定的只有這些

**縮圖設計指令**
- 構圖：左右二分。左 55% 放 Zeus 正面中景（Sheep Esports 採訪 22–30 秒的格，HLE 白外套），右 45% 是深色底上的「到期看板」六格縮小版（Zeus、Doran、Kiin、Canyon、Kanavi、ShowMaker 的英文 ID，每格一個桃紅「?」）。
- 人物表情：Zeus 嚴肅、視線微微朝下（採訪中自然的一格，不要挑會被誤讀成哭或憤怒的格；不做任何表情修圖）。
- 對比色：深海軍藍底（#0B1530）對桃紅 #FF2D75 大字＋白色粗描邊；右下角一條小三色標籤「官方 綠｜報導 黃｜傳聞 紅」呼應頻道「分級」定位。
- 大字（≤4 個中文字）：「最後一晚」。開市後的版本改「誰續約？」。
- 禁止：不要把 Zeus 合成穿 T1 外套、不要放 T1 隊徽在他旁邊（等於把傳聞當定案）；不放爆料帳號截圖。

**SEO 說明欄**
```
LCK 自由市場在台灣時間 11 月 17 日上午 8 點開門。Zeus、Doran、Kiin、Canyon、Kanavi、ShowMaker 的合約在這次到期——但到期不等於離隊。
這支影片把 2027 LCK 轉會期開市前的每一條消息分成「官方／報導／傳聞」三個等級：Zeus 拒絕 HLE 提前續約（Inven 報導）、Zeus 回 T1（社群傳聞）、T1 與 GEN.G 的陣容現況、DK 官方承認欠薪並出售中、ShowMaker 八強賽後的原話，以及 BNK、KT、BRION 已經動起來的消息。

章節
0:00 開市前最後一晚：誰的合約到期
0:30 時間表：UTC 23:59 不是台灣時間
1:00 已經鎖定的人：T1、KT
1:30 Zeus 風暴：拒絕提前續約（報導）
3:30 Zeus 回 T1？（傳聞）
4:00 Doran 與 T1 的上路
6:00 亞軍 GEN.G 的上路與打野
7:30 HLE 的上路與打野
8:00 DK 與 ShowMaker
9:30 已經動起來的隊伍：KT、BRION、BNK
10:30 到期 ≠ 離隊
11:00 開市後見

出處：이투데이（etoday）2026-11-13、인벤（Inven）2026-11-02／11-16、뉴스워커 2026-11-11、GameMeca 2026-07-17、Inven Global 2026-10-08、Sheep Esports、NOWnews 2026-11-02、THIRD[롤 백과사전]。
畫面：LoL Esports 官方轉播、Sheep Esports、롤민일보、THIRD、Cielo-聯盟精華。旁白為 AI 語音，數據卡為自製。
音樂：Kevin MacLeod (incompetech.com)，CC BY 4.0 https://creativecommons.org/licenses/by/4.0/（實際曲目依成品填入）
```
（章節時間取自方案書軌道 A 腳本；剪成之後若長度變了，要照成品重填。第一個章節必須是 0:00。）

**標籤**：LCK轉會, 2027 LCK, LCK自由市場, 英雄聯盟, LOL, 電競, Zeus, Doran, Kiin, Canyon, Kanavi, ShowMaker, HLE, T1, GEN.G, DK, 轉會期懶人包

**版權風險（照實）**：LCK 官方轉播與 Cielo 轉播二創（高）；Sheep Esports、롤민일보、THIRD 的採訪與新聞畫面（中高）。旁白解說、分級字卡與自製數據卡提供轉化性，但不保證不被認領。沒有使用鏡像、變調、縮小加框等規避手法。
