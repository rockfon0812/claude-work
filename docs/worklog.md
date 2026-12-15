## 2026-12-15（Claude Code）
- 使用者：學峽谷韓流畫面、刪晃動。拆解它 0xiKLUQTJlM 的畫面語言→新工具 tools/mograph.py（動態字卡 8 種元素）、make_short 新 look editorial（白底字幕、無標題帶、fade 換場）、停用 zoompan（抖動元兇）。T1 週報 32 段字卡重做。
- 使用者裝 youtube-agent-skill（~/.claude/skills/yt-*）：審過純 stdlib、不連網；yt-package 對中文字寬不準。

## 2026-12-13（Claude Code）
- T1 週報：Antigravity 交件→領導者初審修 6 處→director 退回（11/12/9）→修正 #1→複審 14/15/14 有條件→領導者改 4 處並核對→三支 PASS，待人耳。
- 使用者：「確認好工作外派給ANTIGRAVITY」→ 選題「T1 新五人第一週」（大阪首秀 u9fXMASzlEY＋船長 Faker 410fFnd4ZaY），事實 F1–F7 附網址，指令單 handoff/2026-12-13-agy-longform-t1week.md，背景跑 agy_run.py longform；06_LONGFORM.md 加 v2 指標。
- 分析對標頻道峽谷韓流（docs/research/2026-12-13_峽谷韓流分析.md）：2 週 10 支長片、522 訂閱、每萬觀看約 25 訂閱（我們約 1）。
- 使用者：「進行底層邏輯重編 將長片做為主力」→ docs/production_logic_v2.md；改 CLAUDE.md、三部門角色檔、template／longform_style／技能包／orders 加 v2 指標。
- 新工具 tools/thumb.py（16:9 縮圖：人物右、大字左、金底關鍵詞、紅色系列章）；長片範本 data/templates/longform_event_v2.json。

## 2026-12-12（Claude Code）
- Muse 從 GitHub 交來 Tom 兩支 Shorts v2（handoff/2026-12-12-*）→ 審查退回、本機重做：Tom 自白 56 秒、Tom 直播談 Faker 46 秒（output/2026-12-12/gaming/，上架包 output/2026-12-12/tom_上架包.md）。
- Muse 問題：Oner 念「歐納」（違反🔒喔呢）、Aria 代用聲、畫面描述不實（Gumayusi 名牌其實是 FLANDRE）、片段跨鏡頭；Faker 那支幾乎整支用整理片作者自製卡（重複使用內容風險）。
- 事實：Sheep Esports 原文逐條核對 OK；102 天用 PTT 轉載 Sports Seoul 核對；Tom 原聲 110–122s 本機辨識韓文確認。
- 技能包 §16.2 加這次教訓（整理片只取本人畫面、先場景偵測不跨鏡頭）；交接單回執已填。

## 2026-12-11
- Muse 版 T1 大阪見面會被使用者退件（背景＋內容）；Claude 重做 `output/2026-12-10/gaming/01_T1全員到齊_明天大阪見粉絲/`（53 秒，Zeus 入團式＋回歸開台＋4 卡）。Muse 原檔移到 `output/2026-12-10/_muse原版/`。
- 技能包 docs/muse_skillpack.md 加 0.5 分工（Claude 選題＋指令單、Muse 只執行）、4.8 畫面對題、15 指令單格式、16 退件範例；card.py 新增 rows_area。
- 12-10 大掃除刪 29.85 GB（docs/housekeeper_log.md）。

## 2026-12-10（Claude Code）
- Keria 長片 v3 PASS＋切 4 支 Shorts＋設計封面；Muse 介紹短片 PASS 14/16。
- 版本更新短片「2027三件新裝備」：Riot 開發新訊畫面＋6 張數據卡，56 秒，統籌 14/16，v2 依審片修正；封面用使用者的。
- 事實：官方頁確認道具／符文／鐵牌IV；數值是 PBE（GameRiv、Hotspawn），1/7 是外媒預估。
- 寫 docs/muse_skillpack.md 給 Muse AI；genimg 預設 Muse（402 需付款，自動退本機 FLUX）。

# 工作日誌（新的寫在最上面，每筆 8 行以內）


## 2026-12-09（Claude Code 領導者）
- 查 YPP 條款：照現況很可能被判重複使用內容 → 使用者同意「解說三明治」，寫進 template／03／04／director；記憶：最終目標營利。
- 長片繪畫教室 v6→v6.1：director 15/16，Q5 框補貓臉，領導者抽格 PASS；make_short 片段快取加本機檔 mtime。
- 今日產線全用 Claude 子代理：kr01、kr02 查出與已上架重複→取消，新增不重複規則；使用者改為只做 T1 選手、只剪 1 支。
- kr04 Peyz 訂燉雞：director 13/16 退回（秀煥無來源、新下路過時、冷開場）→ v2 PASS，上架包已寫。

## 2026-12-04（Claude Code 領導者）
- 長片能力升級：寫了 longform_craft.md、腳本關、每週拆解對標長片；W49 長片砍掉缺席背景，改成 6:08。
- 營利門檻計畫；growth_tracker 加了營利進度；配音改成 YunJhe（伺服器限流 → tts 重試和逾時）。
- 12-05 批：kr01 15、kr02 13（各兩輪）；KRX 官宣插隊片 15（Yunxi 特例）。
- 鎖定念法新增 Lucid、Duro、KRX；循環片結尾規則。

## 2026-12-01（Claude Code）Shorts 設計封面寫入底層＋LPL 下集改 Viper 回韓國
- 使用者：「以後SHORTS的Preview也要認真做 不要隨便截圖」→ 新增 tools/cover.py，make_short 直式片自動產生 cover.jpg（＝preview.jpg）；plan 新欄位 `cover`（t／text／tag／focus／lift／fit／cover_subs）。
- 第一次試做自動挑格挑到閉眼、模糊 → 規則：一定要 peek 親眼挑格；臉太大用 lift（接縫淡出）。
- 規則寫進 CLAUDE.md 成品標準第 8 條＋工具表、template.md、claude-sync.md、00_PIPELINE.md、shorts-editor／director 角色檔、記憶 feedback-shorts-cover。
- LPL 下集依最新報導改「Viper回韓國」（本人按讚、KRX 12/4 預告），上集結尾改預告；兩集封面已做。

## 2026-11-29 晚（Claude Code）11-30 Shorts 四棒流程
- Analyst → Scout（Chrome 補 Zeka 官方續約、Viper 未官宣）→ Antigravity 剪 kr01/kr03/kr04 → Claude Code 審，三支 PASS 15/16。
- 修：card.py `inline` 直式大字卡；kr03 fit→zoom、字幕放大、雨刷不點名。上架包 output/2026-11-29/kr-lol_上架包.md。
- 教訓：Antigravity 的 sheet.jpg 不會隨 make_short 重算更新，複查要自己從 short.mp4 抽格。




## 2026-11-28（Claude Code）Zeus 紀錄片完整工作鏈
- scout 研究 → Chrome 補官方來源（發現 Zeus 不出賽紅牛盃）→ director 方案書 → editor 腳本 → director 審 15/16 → Antigravity 算圖 → Claude Code 審成片 14/16。
- 同時：S2、紅牛盃名單 Shorts（Antigravity 剪，Claude Code 修年份錯誤、直式卡、音量），都 PASS 15/16。
- 教訓：Shorts 卡片要直式且 title 留空；舊畫面要標年份；長片靜態卡別超過一半。

## 2026-11-27 深夜（Claude Code）開場秀封鎖對策
- 用 Chrome 只讀 Studio：Know My Name 在 1:02–1:34 被聲明，Shorts 超過 60 秒所以全球封鎖。
- 拆上下集（plan `data/plans/2026-11-27_worlds-ceremony_split.json`），兩集都算好、檢查過。

## 2026-11-27 晚（Claude Code）開場秀 v4
- 使用者：第一部太碎，阿璃、阿卡莉要完整保留，加一點 True Damage 和結尾。
- 派 Antigravity（agy -p --settings）剪 v4，指令 data/briefs/2026-11-27_worlds-ceremony_v4_order.md。
- 審片 PASS 15/16；改一句沒出處的字幕並重算；make_short 直式讀 plan max_seconds。
- 教訓：演唱會／表演類，使用者要整段 solo，不要同曲跳剪。

## 2026-11-27（Antigravity：`kr_lol` 四棒自動化流程首輪全通，2 支 urgent 雙 PASS）
- 開工清理釋放 1.74 GB；第 1 棒 Analyst 更新 66 支頻道快照（訂閱 24、總觀看 198,689、中位數 371.5）並產出 `directive.json` 與分析日報。
- 第 2 棒 Scout-KR 抓取官方 HLE/T1/Gen.G/Red Bull 素材並查證原文報導網址，產出 5 個全新不重複選題 `2026-11-27_kr-lol.json`。
- 第 3 棒 Editor 剪出 2 支 urgent（`classic`＋`news` 風格與配樂輪替、零閃頻、補齊 `G2/KC/KOI/Sharvel` 詞典）；第 4 棒獨立 Reviewer 第 1 輪嚴格抓出卡頂 `credit` 壓字／網址錯置／外露英字退回（12/16），經第 2 輪全數修正後複審雙 **PASS（15/16、14/16）**。
- 已產出 `output/2026-11-27/kr-lol_上架包.md`、更新 `docs/reviews/2026-11-27_kr-lol.md`、`docs/review_queue.md`、`docs/lessons.md` 並寫入 `learn.py score`。

## 2026-11-25（Claude Code：同步 Antigravity、自動製作 2 支）
- 使用者：「將你的工作能力與指令同步於 Antigravity，你需要幫我審核影片，我會自己上架」→ 新增 `AGENTS.md`、`.agents/rules/claude-sync.md`、`docs/review_queue.md`；CLAUDE.md 上架規則改為使用者自己上。
- 黃仁勳：早上一度誤判「復職查無來源」（搜尋落後），之後查到輝達官方新聞稿已更正，11-24 片改回待審。
- 做了〈黃仁勳復職第 2 天〉、〈T1 送走三位教練〉，審片 15/16、14/16。card.py 新增直式版面（大標與字幕讓位）。

## 2026-11-22（日）　`shorts-analyst` 實測破 1.5 萬爆款基因、可愛動動熊熊片尾與旗艦 LCK 長短片套組完成
- 建置專屬頻道數據演算與成長學習 Agent `shorts-analyst`（`tools/channel_analyst.py`、`docs/agents/analyst.md`），今日重掃「熊博士」42 支影片（總觀看衝至 30,606），確認昨日 2 支 LoL Shorts 爆紅（15,368 與 3,500 觀看，LoL 賽道勝率 9.78x、46–62s 勝率 36.33x）。
- 以主頁紅蝴蝶結熊熊原圖打造「熊博士」可愛動動彈跳片尾（`assets/outro/bear_outro_16x9.mp4` 含單一「下一部影片」框、`bear_outro_9x16.mp4`）。
- 完整套用爆款公式產出 2026-11-22 旗艦套組（全 PASS 15/16）：①16:9 長片《2027 LCK 五大豪門戰力總體檢》（3:29，已無縫接入 8 秒熊熊動動片尾＋高點擊封面 `thumbnail_lck2027_big5.jpg`）②2 支導流 Shorts《薪資帽逼瘋 LCK 豪門》《誰是 2027 最強上野》（52s/51s，0 空洞），交付 `output/2026-11-22/lck-flagship_上架包.md`。

## 2026-11-21（六）深夜　寵物長片純白噪音無黑底升級＋3 支未開發 LoL Shorts 完成
- 依使用者回饋將寵物長片 P2 升級為「無人聲、無字幕、無黑底、無黑場轉場」純沉浸版，搭配暖陽柔焦主題卡與柔和白噪音（永久留存 `assets/bgm/calm/soft_white_noise.mp3`）。
- 檢視 11-18～11-21 既有 LoL 影片後，開發 3 支全新未重複題材 LoL Shorts（延續 `@T1666-EsportsFanClub` 風格）：①HLE 輔助換 Career 與 Gumayusi 新搭檔（56s）②2022 DRX 三人重聚農心 NS（50s）③GEN 提拔二軍 MVP Cloud 對比 T1 鎖死到 2029（52s）。
- 聯絡表審核修正 3 處壓字與原片黑卡後重剪，3 支全數 PASS 15/16（0 空洞），交付 `docs/reviews/2026-11-21_lol-new2.md` 與 `output/2026-11-21/lol-new2_上架包.md`。

## 2026-11-21（六）晚間　永久配音素材庫建置、K-pop K1 與寵物紓壓 P2 兩支溫柔女聲長片完成
- 依使用者指示刪除 Speed 與 Toyz 兩支長片片尾，並分別換配 `zh-CN-YunxiNeural` 與 `zh-CN-YunxiaNeural`（皆 0 空洞）；同步建立 14 款實測可用中文 AI 配音素材庫 `assets/voices/`。
- 新搜尋 K-pop 與寵物紓壓高流量素材，雙軌製作溫柔女聲（`zh-TW-HsiaoYuNeural`）無片尾 16:9 長片與高點擊封面：
  1. K1《2026 MAMA 大阪兩日總整理》（3:40，全程避原曲無 Content ID 風險）＋紫金獎盃封面 `thumbnail_K1_mama_2026.jpg`，PASS 15/16＋上架包 `kpop-mama-long_上架包.md`。
  2. P2《4K 治癒貓狗慢生活》（4:02，4 源 4K 軟萌貓狗＋柔美輕音樂）＋暖陽萌寵封面 `thumbnail_P2_pets_healing.jpg`，PASS 15/16＋上架包 `pets-healing-long_上架包.md`。

## 2026-11-21（六）傍晚　高流量 YT 直播精華 16:9 長片 A/B 雙軌＋高點擊率封面完成
- 實測搜尋 2026-11 最高流量 YT 直播存檔並提案 4 方案，使用者指定 A、B 雙軌全做。
- 方案 A（IShowSpeed《GTA 6》三場馬拉松 1.2 億觀看）：完成 5 張 16:9 數據卡、4 分 15 秒長片（`01_1_2億人看瘋_Speed連肝GTA6精華/long.mp4`，0 空洞）與高對比封面 `thumbnail_A_speed_gta6.jpg`，審核 PASS 15/16（9.4）＋上架包 `speed-gta6-long_上架包.md`。
- 方案 B（Toyz 復出首播 220 萬觀看＋十年起落）：完成 5 張 16:9 數據卡、4 分 40 秒長片（`01_Toyz_回來了_220萬人等他開台/long.mp4`，0 空洞、0 死寂、全裁聊天室）與紀錄片風封面 `thumbnail_B_toyz_long.jpg`，審核 PASS 15/16（9.4）＋上架包 `toyz-long_上架包.md`。
- 封面工作流驗證成功：`image-generator` 生成無字高對比 16:9 底圖＋`ffmpeg` 疊加繁中粗體主標與標籤，完全杜絕 AI 中文字亂碼。

## 2026-11-21（六）　恢復統籌審核＋上架包、T1 粉絲俱樂部風格、3 支新 Shorts 完成
- 使用者指示：恢復統籌審核＋上架包；舊片不用再調，直接剪新片；LoL 短片參考 `@T1666-EsportsFanClub`（T1粉絲資訊交流俱樂部）風格與製片邏輯（已寫入 orders.md、gaming.md）。
- 素材部門查證 11-21 最新動態：DK 官宣簽下 Doran＋Kanavi（送走 18 歲 Siwoo）、NS 官宣 Deft/Pyosik/Andil、Siwoo 傳去 GEN、Delight 傳去 DK；Take-Two 公布 GTA6 首日 37.9 億美元破《終局之戰》終身票房；MAMA 大阪首日得獎名單。
- 剪出 3 支新片（`output/2026-11-21/gaming/`）：①出大事了！四大上路竟只有一隊官宣（48.2s）②GTA6 首日 37.9 億破終局之戰（45.2s）③T1 粉絲快報：Doran 去 DK 等 Zeus 官宣（46.6s）。
- 統籌審核：修正數據卡跳字高度（改 y 0.68–0.72）與 meme 卡片高度後重剪，3 支全數 PASS 15/16（9.4 分，gap 0），產出審片紀錄 `docs/reviews/2026-11-21_new.md` 與上架包 `output/2026-11-21/new_上架包.md`。

## 2026-11-19～20　LCK 長片完成、新市場、多產批次
- 11-19：HLE 送走 Zeus／Kanavi，長片第 3 輪＋2 支導流 Shorts 統籌 PASS；頻道片尾 `tools/endscreen.py`；片段快取（長片自動、Shorts --reuse）。
- 新市場：GTA6（11-19 上市）、韓團選題單。11-20 使用者給 50% 用量「不審、越多越好」→ GTA6 8 支、韓團 3 支、LCK 4 支，長片改到截至 11/20。
- 交接在 docs/停手收據.md 最上面。

## 2026-11-18（三）　第一支 16:9 長片、Toyz 素材
- 規劃爆款長片〈Zeus 回 T1？LCK 開市整理〉；make_short 加 16:9／圖檔片段／換曲／每段出處與章節／focus_y／volume，新增 card.py；修「同次合成掉聲音」bug（改先混音）。
- 素材部門查證：Zeus 回 T1＝傳聞；主對話用 Chrome 唯讀補官方原文網址。剪輯部門 v3→v5（使用者：用 Yunyang、句子完整、轉場流暢），整支 5:00。
- 統籌審 7.5 分退回（16 條修改單，11-20 22:00 前上架）。使用者新增 Toyz 直播素材 → 選題單完成，Shorts 剛開工時使用者喊暫停。
- 交接在 docs/停手收據.md 最上面。

## 2026-11-17（三）傍晚　agent-reach 實測、ASMR 重算、萌寵第 1 集 PASS
- 使用者裝 agent-reach 要抓小紅書（主題不變）→ 使用者按裝 OpenCLI 擴充後渠道可用，但 xiaohongshu.com 被台灣 DNS 擋、站內搜尋失敗；
  公開搜尋的 xhslink 轉 rednote 全 404 → 不繞過。B 站渠道可用（播放數＋yt-dlp 1080p）→ 萌寵第 2 集改 B 站，派 shorts-xhs。
- 統籌：萌寵第 1 集改一輪後 PASS 15/16，上架包 `output/2026-11-17/pets_上架包.md`（建議 11-21 20:00）。
- ASMR 01／02／03 用新接法重算：斷音 18→4、6→2（02）、6→0（03）；剩的是原片自帶。剪輯部門續做吃播 S1/S3。
- make_short.py 加 `sub_size`、`title_anim`；produced.jsonl 的本機網址改回 YouTube。

## 2026-11-17（三）下午　Shorts 成長教材、接點斷音修正
- 使用者：總監學習讓 Shorts 觀看與訂閱上升，並教導所有部門 → 研究官方（Sherman 2023、2025-03 觀看計算、重複使用／不真實內容政策、2026-09 Shorts 系列）與第三方數據，
  寫成 `docs/shorts_growth.md`（分證據等級）；四個角色檔加「Shorts 成長」一節；template.md、CLAUDE.md、orders.md 已連結。
- 關鍵結論：公開觀看含重播不可當成效、要使用者給 Studio「選擇觀看比例」；第一格＝高潮；原創性（同模板換素材有風險）；相關影片連結＋置頂留言。
- 統籌審完 ASMR＋humor：5 PASS、H3 退回；上架包兩份。發現接點 20–35 毫秒數位靜音 → 片段中間檔改 mkv＋PCM、長度對齊整格；新 `tools/gap_check.py`。

## 2026-11-17（三）中午　rednote.com、停手收據、續跑
- 使用者：額度快用完時要寫「停手收據」→ `docs/停手收據.md`（每個里程碑更新；CLAUDE.md、記憶已記）。
- 使用者：小紅書改用 rednote.com → 主對話寫 yt-dlp 外掛 `tools/yt_dlp_plugins/extractor/rednote.py`（裝進 .venv），實測下載成功；首頁／搜尋需登入，靠 WebSearch allowed_domains 找筆記。
- 使用者：ASMR 多找吃播；小紅書找觀看數高的（rednote 用按讚／收藏排序）→ orders.md、shorts-xhs 角色檔已改。
- 統籌、小紅書部門 01:10 左右撞 5 小時上限（04:50 恢復），11:40 續跑。統籌已出 asmr_上架包、humor H3 退回。
- 排隊：ASMR 吃播選題、humor H3 重剪、轉會第二支（開市後）。

## 2026-11-17（三）凌晨　ASMR 三支完成、小紅書搬運部門
- 21:00 左右兩位剪輯撞 5 小時上限，23:50 續跑。ASMR 三支完成（自評 15／14／15，純原聲、切點落在聲音空檔），方案書含長片分鏡。
- 修工具：下載改長寬 ≤1920（直式原片原本被抓成 480x854）；新欄位 `denoise`（afftdn）、`loudness`（LUFS 目標）。ASMR 01、02 重算，02 加降噪＋-18 LUFS。
- 使用者新增「小紅書搬運」部門（可愛動物／寵物），確認：合集二創、動物內心 OS。角色檔 `~/.claude/agents/shorts-xhs.md`（本次對話叫不到新類型，用 general-purpose 讀角色檔）；
  CLAUDE.md 分工表、orders.md 已加。派出：可行性測試（小紅書不登入能不能抓）＋選題＋剪 1–2 支合集。
- 進行中：humor 三支（剪輯）、小紅書搬運；待：統籌一起審 ASMR＋humor。

## 2026-11-16（二）深夜　標準模板、新增 asmr／humor 領域
- 使用者：「最新這片（轉會預告）非常滿意，以後模板按照這個做微調」→ `docs/template.md`＋範本 plan `data/templates/standard_lck-transfers_2026-11-16.json`；learn.py feedback good。
- 使用者新增兩個領域並確認：asmr（火紅 ASMR 長片剪短，全程純原聲）、humor（詼諧長片剪短，原音為主少旁白）；素材中文為主、外語可。
- 改：config.json 加兩個類別；CLAUDE.md、orders.md、template.md 寫入模板與例外；記憶更新。
- 派出：素材部門兩路並行（`data/briefs/2026-11-16_asmr.json`、`_humor.json`）；回來後交剪輯照模板做，再交統籌審。

## 2026-11-16（二）晚　決賽批次審完、轉會專案開工（Opus）
- 使用者切到 Opus，要求照系統指令架構、以專家深度思考產出高水準短片。轉會專案確認：語氣熱血激昂、今晚先做預告。
- 統籌審完決賽 5 支：全部 PASS（02 15 分、01／04 14、03／05 13）；03、04、05 由統籌改 plan 重剪；上架包 `output/2026-11-16/worlds-final_上架包.md`。
- 統籌發現 bug：narrated 最後一句旁白後配樂消失（sidechaincompress 跟著 key 結束）→ 主對話修好（旁白軌 apad 到整支長度）。
- 新工具 `tools/audio_check.py`（每 0.25 秒音量、死寂段、片尾音量）；`listen.py --file` 改用絕對路徑。
- 素材交出轉會選題單（15 條消息、project 區塊、長片大綱 11:45）。
- 剪輯交轉會預告（52 秒、pop、男聲）＋方案書；統籌審：Shorts 13→15（等級標錯、跳字與字幕同字、ShowMaker 引述沒交代場合）、
  長片 12→14（Zeus 出場太晚、教練解禁事實錯、等級標太高），都由統籌修正後 PASS；上架包 `output/2026-11-16/lck-transfers_上架包.md`。
- 主對話加跳字顏色（官方綠／報導黃／傳聞紅）、語音合成重試。

## 2026-11-16（二）傍晚　系統指令：YouTube 剪片製作團隊 SOP
- 使用者貼上三部門 SOP，要求放進系統指令。原文存在 `docs/sop_youtube_team.md`。
- CLAUDE.md 加了「系統指令」一節，主要內容：
  - 總監與三部門的對應；雙軌（長片只寫腳本，Shorts 實際剪）；啟動要三項資訊。
  - 10 分制、低於 8 分重寫，加上留存與合規兩關；上架包；二創轉化不用規避偵測的手法。
- CLAUDE.md 評分表改為前 3 秒重擊、每 3–5 秒換畫面、結尾能循環；成品長度改為 45–58 秒（新批次起）。
- 三份角色檔也加了對應內容：素材交 project 區塊（trend／materials／transform／tone），剪輯先寫方案書，統籌加 10 分制與上架包。
- orders.md 加了使用者指示。決賽批次照舊長度，下一批（轉會）起適用新規則。

## 2026-11-16（二）　決賽批次開剪、使用者三點意見、轉會題材
- 素材部門交出決賽選題單（6 構想；查證決賽是 BLG 3–1，不是讓二追三）。剪輯部門早上算出第 1、2 支後撞額度中斷（12:40 恢復）。
- 使用者看完前兩支：進度條影響觀感、字幕與旁白對不上、旁白時要有配樂；另說「任何來源片段都可以做剪輯」，並新增題材「LCK 轉會期消息整理」。
- 改工具：進度條預設關閉；`tts()` 取 edge-tts 逐詞時間、`say_events()` 對齊字幕（原本依字數平均分配且含結尾 0.8 秒空白）；
  narrated 配樂 0.30→0.40、壓縮比 10→4（原本比旁白小 22 dB，幾乎無聲）；新欄位 `bgm_volume`；`split_say` 不切 GEN.G；say_check 同步。
- 改規則：CLAUDE.md 來源不設限＋成品固定要求；orders.md 加使用者指示、轉會任務（1b）、剪輯第 6 點。意見已記 `learn.py feedback`。
- 派出：素材部門查 LCK 轉會消息；剪輯部門續跑決賽批次（重算 1、2，再做 3、4）。

## 2026-11-16　三部門改組、追話題、六種風格、語音辨識
- 起因：使用者給頻道網址（@rockfon-kai），指出風格單一；要先做話題最高的（世界賽決賽 BLG 奪冠）；改成素材靈感／剪輯／統籌三個部門並持續學習；要找能讓 Claude Code 更強的外掛。
- 做了：三個部門的角色檔（撤五個類別子代理）、`docs/orders.md` 第一版、scout／editor 狀態檔；`find_videos.py` 追話題；
  `make_short.py` 六種 look＋逐詞字幕＋純色背景＋指定曲目；`listen.py`（faster-whisper）；`reference.py` 改分層抽樣；頻道成效第一次入庫。
- 頻道數據：6 支裡賽事片段 1,200／98，其餘個位數。
- 導演（11-15 晚）完成旅遊 3＋對照 1、知識 3 的審片（14–15 分），手冊第一版。
- 派出：素材部門做世界賽決賽選題單。外掛：查了本機外掛目錄，無法代裝，改為建議清單。

## 2026-11-15　學習系統、滿版與快切
- 起因：使用者要求「建立機器學習能力，精進剪片能力與網路演算法找尋素材能力」。
- 做了：`find_videos.py` 改成多訊號評分（每日觀看、爆款比、字幕軌、章節、熱度、proven 頻道，權重可學）；
  新增 `reference.py`（隨機抽樣蒐集別人的 Shorts）、`learn.py`（feedback／score／track／report，含迴歸與檢驗集 R²）；
  `make_short.py` 自動記錄成品特徵；CLAUDE.md 加「學習迴圈」；導演加「持續學習」職責。
- 也做了（補手冊列的缺口）：滿版直式 fill＋focus、一句旁白跨多片段、片段層跳字／音效、say_check、peek 印秒數、check.jpg 改每段首尾格。
- 修掉：拉遠特效讓 ffmpeg 崩潰（改用 zoompan）、片段下載卡死、fit 版面推近裁字、BOM 讓 JSON 讀不到。
- 中斷：導演與 gaming 在 11-14 晚因 credits 用完中斷，11-15 20:30 續跑。

## 2026-11-14　旁白、多片段、配樂音效、統籌導演
- 起因：使用者看完旅遊 3 支，認為「單純只有原片段過於無聊」；要 AI 旁白、多片段、配樂與特效音、剪輯手法，
  並要一個統籌 agent 審核品質、寫稿朗誦，且要先學習短影音剪輯知識。
- 做了：重寫 make_short.py（見 STATE「現況」）；裝 edge-tts；下載 17 首 CC BY 配樂、合成 5 種音效；
  新增 shorts-director 與 `docs/agents/director.md`；CLAUDE.md 改成兩段式流程＋評分表；五個類別子代理檔加新要求。
- 修掉：免責聲明寫死 Riot、跨午夜輸出資料夾跑掉、peek 互相鎖檔、片段下載卡死（逾時重試）。
- 中斷：gaming、pets 子代理凌晨撞到 5 小時額度上限。旅遊 3 支（舊版）已完成。
- 派出：導演（學習＋重剪旅遊）、knowledge（初剪）。

## 2026-11-13（三）　改方向、每類 3 支成品
- 起因：使用者指定英雄聯盟只做中韓明星選手的比賽與實況；訪談類改成旅遊與寵物；每類先做 3 支成品等級。
- 做了：config 的 gaming 關鍵字改為選手／聯賽名（最短 45 秒）；刪 talk，新增 travel、pets 兩類與子代理；
  CLAUDE.md 加「成品標準」七項；make_short 產生 `check.jpg`（六格自查）、used.json 改為寫入前重讀。
- 分派：gaming＋travel 先跑，之後 pets＋knowledge、entertainment。結果見各 `docs/agents/<類別>.md`。

## 2026-11-13（二）　擴大為四類、四個子代理、字幕
- 起因：使用者確認風格 OK，要求不限英雄聯盟、從 YouTube 高觀看長片剪、不同風格分給不同 agent。
- 做了：新增 find_videos／hotspots／transcript；make_short 支援只下載片段、類別風格、燒入中文字幕；
  peek 支援長片區段；CLAUDE.md 改為分工表；shorts-lol 併入 shorts-gaming，另建 talk／knowledge／entertainment。
- 產出：talk 示範 1 支（英文訪談＋自譯中文字幕）`output/2026-11-13/talk/`。
- 決定：預設排除新聞台、政治選舉、MV、預告（config）；子代理各自維護 `docs/agents/<類別>.md`。
- 待使用者：字幕樣式意見、是否安裝 faster-whisper。

## 2026-11-13　建立專案與第一批影片
- 做了：建立專案、venv、四支工具（research／find_clips／peek／make_short）、CLAUDE.md、子代理 shorts-lol。
- 產出：市場報告 `data/research/2026-11-13.md`；候選 64 個；成品 4 支在 `output/2026-11-13/`
  （Baus 貝爾薇斯、Agurin 野怪被偷、Tyler1 全明星 1v1、Caedrel 看 Keria——最後一支是職業賽畫面，風險高）。
- 決定：只剪輯不上傳；素材優先實況主 Twitch Clip；版面＝模糊背景＋放大 1.45 倍＋上方兩行大標。
- 學到：見 `docs/lessons.md` 2026-11-13 各條。

## 2026-11-22（LoL 深度多元主題企劃：奢侈稅公式＋外網八卦＋T1 爆笑實況）
- 回應製作人回饋，全面跳脫轉會新聞重複內容，產出 1 部長片（16:9，3:37，含 8s 熊博士動動熊熊片尾＋專屬封面圖 `thumbnail_lck_luxury_tax.jpg`）與 3 部不同角度 9:16 短片（48s 奢侈稅速算、51s X／Reddit 外網八卦與反毒奶迷因、29s Faker vs Oner/Zeus 超級兔子人實況爆笑剪輯）。
- 全數通過 `gap_check`、`audio_check` 與 `sheet.jpg` 肉眼檢視（PASS 15/16），產出 `docs/reviews/2026-11-22_lol-deep.md` 與 `output/2026-11-22/lol-deep_上架包.md`。

## 2026-11-23（檔案管理 Agent 上線＋Day 2 短片 16/16 精修＋兩大破圈旗艦長片）
- 新建檔案與空間管理部 `shorts-housekeeper`（`tools/housekeeper.py`、`docs/agents/housekeeper.md`），註冊於 `CLAUDE.md`，每日開工前清理昨日以前暫存大檔（今日首次清理釋放 687.9 MB）。
- 升級 `make_short.py` 中文複合詞原子斷詞詞庫，重出並驗收第二天 3 支短片至 16/16 旗艦規格。
- 透過 `shorts-analyst` 診斷長片低觀看原因（[longform_diagnosis_2026-11-23.md](file:///d:/Projects/lol-shorts-agent/data/analytics/longform_diagnosis_2026-11-23.md)），並產出前兩推薦破圈長片《Faker 5 大絕境逆轉》（4:01）與《史上最強怪物輔助 Keria》（3:39），附高點擊封面、8 秒 YT 留空動動片尾，雙片親耳＋逐秒肉眼全檢 PASS 16/16。
