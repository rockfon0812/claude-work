# 與 Claude Code 同步的共同規則（使用者 2026-11-25 指定，所有 agent 必守）

本專案同時由 Antigravity 與 Claude Code 操作。完整規則在 `CLAUDE.md`、`docs/orders.md`；本檔是兩邊都必須遵守的硬規則摘要。

## 分工（使用者 11-25 指定審片；11-27 改為 Claude Code 負責素材蒐集）
- **Claude Code**：
  1. **素材蒐集**：用 Claude in Chrome MCP 唯讀瀏覽 X、Inven 等網站，查證事實，寫選題單 `data/briefs/<日期>_<領域>.json`。
  2. 寫完選題單後，用 `C:\Users\user\.gemini\bin\agy.exe -p "<指令>" --settings d:\Projects\lol-shorts-agent\.agents\agy_editor_settings.json` 在專案目錄背景派工給 Antigravity 開剪（使用者 2026-11-27 已授權 Claude Code 安排 Antigravity 工作；若 `--settings` 仍遭非預期工具攔截，限本專案剪輯工作可視需要加 `--dangerously-skip-permissions`，但仍嚴禁上架、刪片、碰帳號或 `.env`／`secrets/`）。
  3. **審片**：16 分評分表＋事實查核，審過才在上架包標「PASS 可上架」。
- **Antigravity**：照選題單剪輯、自查，產出成品與上架包草稿，再交 Claude Code 審片。Antigravity 的 `chrome_devtools` MCP 連不上使用者的 Chrome（11-27 確認），所以**素材用選題單裡的網址**，不要自己去開 X 或 Inven。
- **使用者**：自己下載、自己上架。任何 agent 都**不上架、不刪片、不改頻道設定、不改營利、不回留言**。
- 成品做完，在 `docs/review_queue.md` 加一列（成品路徑、plan 路徑、自查結果），狀態寫「待審」。未經 Claude 審核的上架包標題下第一行要寫「未審核」。

## 事實（最重要；11-24 黃仁勳片因此被擋）
- plan 每個 item 的 `facts` 每一條都要有**網址**與等級：`official`（當事方官方）／`report`（具名媒體）／`rumor`（傳聞）。沒網址的事實不能進旁白、標題、字卡。
- 傳聞要講「傳聞」，報導要講「據 X 報導」，不可講成定案；尚未官宣就不能寫官宣。
- 真實人物的私生活、犯罪、間諜、外遇等指控：只能寫「某具名媒體報導／指控」，不放進標題，不加油添醋。
- 股價、指數、金額要對到具名來源與日期；查不到就不寫數字。
- 不寫最高級、不放大角色、不替當事人表態。

## 內容禁區
- 政治（含 Toyz 直播中的柯文哲段）；毒品、坐牢不美化不嘲諷；Toyz「超哥」段（髒話）不用。
- K-pop：不強調身材或性感角度、不碰戀愛／私生活傳聞、不用私生飯畫面、不用 K-pop 歌曲音軌。
- GTA：無血腥裸露、不用外洩畫面，劇透標「雷」。

## 版權
- 不移除或遮蓋原作者浮水印；不使用規避偵測手法（鏡像、變調、縮小加框、改速改音高）。
- 每段標出處；原創價值靠旁白、解說、重組、數據卡。

## 使用者固定偏好
- 不加進度條；字幕與配音同步；有旁白時配樂要聽得到。
- 字幕一律白字黑框、不加黑底（使用者 2026-11-27）；字體用 plan 的 `sub_font`（kai／wenkai／huninn／iansui／rounded／pixel），樣張 `assets/fonts/字體樣張.jpg`。
- 配音 `zh-TW-YunJheNeural`（2026-12-04 使用者試聽後選定，長片和 Shorts 都用；Shorts 語速 `+10%`、長片 `+0%`。11-28 曾因伺服器端壞掉改用 Yunxi，12-04 實測已恢復；如果又壞，先停下回報領導者，不要自己換回 Yunxi）。 （2026-12-05 起暫時改用台灣女聲 `zh-TW-HsiaoChenNeural`，語速一樣是 Shorts `+10%`、長片 `+0%`：YunJhe 從 12-04 晚起伺服器端沒有聲音。使用者指示每天早上由領導者測 YunJhe，恢復就換回。agent 不要自己換聲音）
- 英雄名一律寫、念英雄聯盟官方台灣中文名（https://www.leagueoflegends.com/zh-tw/champions/；使用者 11-29）。Wooje 念「烏ˇJ」。
- Shorts 數據卡用直式 1080x1920、title 留空、layout fill；舊畫面要標年份（11-28 審片）。
- 長片片尾用 8 秒 `assets/outro/bear_outro_16x9.mp4`，不用 endscreen 底圖（使用者 11-29）。
- 旁白一句講完整、跨多個鏡頭、斷句自然；同一句底下硬切；白閃全片 2–3 次。
- Shorts 不加片尾（保護循環）；長片才加片尾。
- 回報用繁體中文、結論先行。

## 安全與隱私
- 不儲存或輸出密碼、token；不代使用者登入；使用者 email 不送外部服務。
- 使用者 Chrome 只做唯讀（搜尋、讀數字、複製網址），不按讚不留言。
- 不繞過封鎖（不用 VPN、不改 DNS、不關憑證驗證）。
- hook-lab 只用 YouTube 網址。

## 進度紀錄
- 每個里程碑更新 `docs/停手收據.md` 與 `docs/STATE.md`（40 行內）。

- （2026-11-29 Claude Code 審片）Shorts 直式卡加 `"inline": true`（標籤與內容同一行、大字置中，內容 ≤12 字）；impact 等會推近卡片的版面加 `"scale": 0.9`、不寫底部出處。16:9 原片不要用 `layout: fit`（太小），保留浮水印也用 `zoom` 約 1.3。重算後要自己從 short.mp4 重新抽格，舊 sheet.jpg 不會更新。
- 🔒 使用者 11-29 指定念法（寫入 assets/tts_pronunciation.json `_locked_by_user`，以後都不改、任何代理不得覆寫）：Kiin=King（ㄎㄧㄥˋ）、Canyon=英文 canyon、Zeka=賊卡、Gumayusi=姑媽U喜、Career=英文 career、Wooje=武J、還沒=還梅（ㄇㄟˊ）。
- 🔒 Shorts 封面（使用者 2026-12-01「以後SHORTS的Preview也要認真做 不要隨便截圖」）：每支 plan 都寫 `cover`（先 peek 親眼挑最有張力的一格：表情、舉盃、關鍵物件；`t`＋大字 `text` 每行 ≤7 字＋`tag`），make_short 自動用 tools/cover.py 做設計封面 cover.jpg（preview.jpg 同圖）；臉太大用 `lift`、廣角用 `fit`、原片有字幕用 `cover_subs`。審片一定要看 cover.jpg，閉眼、模糊、貼圖、字壓臉都退回重挑。
- 🔊 **原聲段要對聲音切，不能照燒錄翻譯字幕的時間切**（2026-12-01 複審抓到 Keria 直播片字幕比講話晚 8–20 秒）：直播／轉載片燒的英文翻譯字幕常延遲好幾秒。切點用原片韓文自動字幕（`transcript.py <網址> --lang ko`）定位，英文字幕只當翻譯參考；自查必跑 `listen.py --file short.mp4` 確認每段原聲講的就是字幕那句。

## 2026-12-02 起：指揮鏈與訂閱加速（使用者：「工作交給 Antigravity 去做，Claude Code 是它的領導者」）

### 指揮鏈
- Antigravity 是執行團隊，分飾 5 個角色：Analyst、Scout、Editor、Growth Ops（`05_GROWTH.md`）、Longform（`06_LONGFORM.md`）。
- Claude Code 是領導者：
  - 用 `tools/agy_run.py <角色>` 派工。
  - 做方向關、事實關、成品關（Reviewer 由領導者做）。
  - 核准規則與工具變更。
- 每次只做被派的那個角色，不改別的角色的檔。
- 工具 `tools/` 只有領導者改，或明確派工才能改。需要新功能就在交件時寫「工具需求」。
- 交件時終端最後輸出三行：完成了什麼、檔案路徑、需要領導者決定的事。

### 北極星與轉換元素
- 🎯 北極星是 **Subs/10K**，計畫在 `docs/growth/訂閱加速計畫_2026-12.md`。
- 每支 Shorts 都要有轉換元素：
  - 系列色標：`cover.tag`／`tag_color` 照 `data/growth/series.json`。
  - E1 指派的片內鉤子：A 組 ≤14 字，講訂閱能得到什麼或指路長片；不乞討、不壓臉、最後一句仍接回開頭循環。
  - 說明欄兩行：「延伸看：…」＋訂閱一句。
- A/B 實驗照 `data/growth/experiments.json` 指派並記錄。
- 系列名稱、色標、實驗設計要改，先問領導者。

### 片長、數量與上架
- t1_live 片長 A 組 25–35 秒，不要為了湊秒數硬塞。轉會、科普 46–56 秒。
- 用到賽事轉播或音樂的 Shorts 一律 ≤58 秒。
- 每天上架最多 2 支 Shorts，間隔 ≥6 小時，時效插隊除外。
- 同一批 3 支要輪替 look、配樂、開頭句型與敘事結構，避免 YouTube 重複內容政策。

### 直播素材
- 原聲切點以聲音定位，燒錄翻譯字幕常晚 8–20 秒。
- 用 `tools/stream_stack.py` 做上下分割直式畫面。
- 說話者不確定就不寫名字。

### 不碰
- 非 LoL 題材（財經、K-pop、GTA、寵物）在使用者決定前，不排進 kr_lol 上架包。
- 頻道包裝、播放清單、刪片、不公開一律由使用者自己操作，agent 只寫建議文案。
