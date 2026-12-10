# director（統籌導演／品質審核與上架部）— 狀態與經驗（收工時改寫，60 行以內）

更新：2026-12-02（Keria 恐怖遊戲重剪 A／B 擇優）

## 狀態
- **12-02 Keria 重剪擇優**（同檔末節「Keria 重剪擇優」）：B（pop＋pixel、倒敘＋流汗計）14/16 勝出，A（classic）13/16 落選（大標壓遊戲區、「話不能說太滿」暗示因果）；B v2 PASS 15/16 → 使用者要遊戲畫面大一點 → **B v3 PASS 15/16（較 v2 好，上架用 v3）**；可選小修 word_y 0.775→0.80（字幕壓視訊框下緣、遮 52s 伸手）。待人耳驗收＋上架包。g01 v2 14/16 退回小修（c03 跳格、c04 兩層字幕）→ **v3 PASS 15/16**（已 score；上架順序 Keria 先、g01 晚一天）。驗對齊法：成品各段音訊與 src.mp4 波形互相關（比 whisper 詞首時間可靠）。
- **12-02 T1 複審**（`docs/reviews/2026-12-02_kr-lol.md` 末節）：kr01 退回 11/16（原聲和字幕差 8–20 秒、封面模糊、說明欄「縮進椅子」無據）；g01 PASS 14/16（說明欄「10 月直播」「名場面」建議小修）。
  教訓：直播／轉載的燒錄翻譯字幕常比聲音晚，**原聲段用 ko 自動字幕＋listen.py 定位切點**，審片必跑 `listen.py --file` 對聲音，不能只對字幕文字。
- **2026-11-28 Zeus 紀錄片腳本 PASS 15/16＝9.4**（`docs/reviews/2026-11-27_zeus-doc.md`）。統籌改 `data/work/zeus_doc/shots.py` 並重跑 `build_plan.py`（9:08.8）：
  第三方畫面 48%→42%（營運長 43→21 秒、記者會全景換理由卡）、c02 卡 26 秒拆兩張、跳字「最後 3 秒」→「猶豫三選一」、「三個月後的世界賽」→「同一年」、補 F38 地點。
  新卡 c02b／c09q／c09s／c10b／c19r（已出圖、併入 cards.json）。待使用者決定聲線（YunJhe 11-28 實測 NoAudioReceived；沒有台灣腔男聲）。
  下一步：Antigravity 先算 0:00–3:37 → 統籌看版面（審片紀錄第 7 節清單）→ 成品複審＋上架包。S2 是否提前上仍待決。
- 2026-11-27 方案書（`data/work/zeus_doc/方案書.md`）：S3 改「三屆世界賽決賽」（elegant）；S1 impact、S2 classic。
- **LCK 轉會 11-19 更新批 3 支 PASS**（依 `data/briefs/2026-11-19_lck-fa_更新.md`，查 X 約 10:30）：
  長片第 3 輪 15/16＝9.4（`docs/reviews/2026-11-18_lck-fa-long.md`「第 3 輪複審」）；Shorts ① 15＝9.4、② 14＝8.8（`docs/reviews/2026-11-19_lck-fa-shorts.md`）。learn.py score 3 支已記（長片見下）。
  統籌改的：長片章節／swap_2 卡標題／cta 卡＋旁白不再用定案句「上野互換」（新卡 `swap_2b.png`、`cta_b.png`）；
  ① 去 0.3 秒鍵盤＋原片韓文字幕；② 開頭句對調（聲畫對錯）、DEFEAT 字卡換 Canyon（U9Vm 27.7–30.4）、旁白縮成「簽約的事，兩隊都還沒公告」、結尾「這樣換，誰換到比較好？」。
  長片 5:22 不刪（KRX 卡等都是資訊）。0:12 穿 T1 隊服的人確認是 Zeus（隊服名 T우제）。
  上架包 `output/2026-11-18/lck-fa-long_上架包.md`（截至 11/19 上午、每條附網址、章節 4:18 改名；含 2 支 Shorts 說明欄／置頂／系列）。
  排程 A：長片 11-19 21:00→① 11-20 18:00→② 11-21 12:00；B：長片最晚 11-20 20:00→① 11-21 12:00→② 11-22 12:00。上架前再查 T1／HLE／GEN X。
- Toyz 3 支 PASS（11-18，上架包 `output/2026-11-18/toyz_上架包.md`）；萌寵合集第一支 PASS（`output/2026-11-17/pets_上架包.md`，11-21 20:00）。
- look 本週已用：classic 3（Toyz 01、長片、①）、impact 2（11-17、②）、pop 2、meme 2、elegant 1 → 下一批 gaming 優先 elegant，impact／pop／meme 本週不再用。
- 轉會導流兩支骨架都是「官方→報導→未公告→分級」：同系列下一支換結構（問答、倒數、對照表）。

## 等主對話處理
- 工具需求（排序）：①fill 版型 `zoom`／`focus_y` 裁不到上緣（BpO1u 左上韓文標題 zoom 1.4、focus_y 0.6 仍在）——要能指定垂直裁切；②make_short 說明欄直接用 plan description，長片 description 有「談成 3 年約」（上架包已改，plan 沒動）；③字幕字級可在 plan 指定；④persistent 大標關閉滑入動畫；⑤長片單段重渲染。
- 11-19 長片第一次重渲染 TTS 連不到 speech.platform.bing.com（暫時網路），重跑就好。
- `data/learning/produced.jsonl` 最後一筆 url 是本機網址（之前留下的），統籌不能改。
- 使用者要親耳聽：長片 1:45「THANK YOU, ZEUS」、4:33 swap_2 riser＋boom、5:12 新 CTA；① 「3年約」「Doran」念法；② 「Siwoo」「Sharvel」念法與開頭 boom。之前：萌寵 0–2 秒 boom、Toyz 01 金句音量。
- Studio 數據還沒有（`data/learning/studio/` 不存在）。

## 下一步
1. 使用者上架後 `learn.py track`；分領域看起量，約 12-01 判斷要不要建議拆頻道。
2. 審 H3 重交版、吃播 ASMR 新批、下一支萌寵合集；新市場（韓團女星、GTA6）選題單來了先查版權與時效。
3. 本週還沒跑 `reference.py all`。

## 審片流程（實測有效）
1. `tools/sheet.py <mp4> --every 1` 看全片；逐張問「跳字底下是不是頭／臉／動作」「有沒有原片韓文字幕或字卡」「念到誰、畫面是不是誰」。疑點 ffmpeg 抽格（ffmpeg 在 `.venv\Lib\site-packages\imageio_ffmpeg\binaries\`；scratchpad `review/grab.sh <檔> <出圖> 寬 秒…`）。
2. 換鏡頭前一定 `peek.py <url> --start --end --every 0.5` 看原片：鏡頭邊界、數據條、字幕何時出現（這次 3 處都是 peek 才看到）。
3. `listen.py --file <絕對路徑> --model medium`（長片用 `--start --end --lang zh` 切段；不指定 lang 的短片段可能回「沒辨識到」）。
4. 聲音：`audio_check.py`、ffmpeg `ebur128`；scratchpad `review/env.py` 看第一句與 boom 誰大。
5. 事實：旁白、卡標題、章節名、CTA 都要對等級——**定案句最常藏在卡片標題和章節名**（這次「上野互換」）。
6. 小修自己改 plan（只動要改的欄位＋`review_note`）→ Shorts `make_short.py <plan> --only N --reuse`、長片整份（有快取）；旁白改長要算畫面秒數（旁白要比畫面短約 0.3 秒，否則工具拒絕）。
7. 改 plan 前重讀；改完 `json.loads` 驗；Python 印中文先 `export PYTHONIOENCODING=utf-8`。

## 經驗（踩過的坑）
- 長片腳本審：用 plan 算第三方秒數與「同一來源連續秒數」（url 末 11 碼分組）；同一張卡推近＋拉遠連用也算拖。改 shots.py 不改 plan，新卡用 card.py 出圖後逐張看。
- 聲畫順序：旁白列舉「A、B」時，畫面也要 A 再 B（② 開頭念 HLE 時放 GEN）。
- T1 官方告別片（pVou）多段帶韓文燒入字幕：要 cover_subs 或避開（82–84 結尾、115–118）；115.2 前 0.3 秒是鍵盤。
- 同一場敗戰鏡頭（6LFB 640–656）在直式只剩帶狀小畫面、又有 GEN 1:3 DEFEAT 大字，Shorts 用 1 次就好。
- 長片複審：manifest 章節秒數＝成品真實時間；章節間隔 ≥10 秒。
- 跳字 y：meme／zoom 放上緣 0.30–0.33；impact 大字幕在下 1/3，疊原片字卡會亂。
- 已上架的片不要建議「兩版並存」；上架包最上面放人工驗收清單＋合併排程。

## 紀錄
- 2026-11-16：決賽批次 5 支、轉會預告雙軌；第一份上架包。
- 2026-11-17：asmr／humor 第一批；萌寵合集第一支 PASS。
- 2026-11-18：長片第 1 輪退回、第 2 輪 PASS 15；Toyz 3 支 PASS。
- 2026-11-19：長片第 3 輪（內容更新）PASS 15、導流 Shorts ① 15、② 14 PASS；上架包更新到 11/19 上午。
- 2026-11-28：Zeus 紀錄片腳本 PASS 15（未算圖）。
