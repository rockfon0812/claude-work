# 領導者指令：Growth Ops 開工（12-02，一次性＋今日轉換區塊）

照 `prompts/kr_lol/05_GROWTH.md` 做，今天的範圍：

1. **回補 related_map**：
   - 讀 `data/analytics/channel_report_2026-12-02.json`，列出所有破萬的 LoL Shorts，各自配對最對口的自家長片（7 支長片都在報告裡）。
   - 寫 `data/growth/related_map.json`，狀態「待使用者綁定」。
   - 例：Zeus 首播 eByMUW_xDtg → Zeus 長片 Vsz2fNrdR58；奢侈稅 Short bRqJIm3AeZ0 → 奢侈稅長片 f6IOyW-OdvM。
2. **轉換區塊** `data/growth/conversion_2026-12-02.md`，替上架包 `output/2026-12-02/kr-lol_上架包.md` 裡還沒上架的片各寫一節：置頂留言、相關影片、A/B 組別、回留言範例。
   - kr02 Diable：`output/2026-12-02/gaming/02_五殺過Viper_傳接他BLG位子/`
   - Keria B v3：`05_Keria又被鬼貼臉_B/`
   - g01 v3：`03_T1玩傳話畫畫_越畫越歪打起來/`。注意 v1 已上架（S_LgITUc2A4），轉換區塊寫給已上架的 v1 用，也就是補置頂留言與相關影片。
   - 這三支剪的時候還沒有 E1 規則，片內都沒有鉤子，E1 一律記「B（規則前）」。E3 照 experiments.json 的日期奇偶指派。
   - 另寫 12-03、12-04 各 1 則社群投票：12-03 主題 KRX／Viper 12/4 發表前預測，12-04 主題紅牛盃 T1 能贏幾場。
   - 事實照各片選題單與上傳資訊，不能超出。
3. **頻道包裝** `data/growth/packaging_2026-12.md`：
   - 照計畫第七節，產出可直接複製的簡介、關鍵字、首頁 4 區塊配置、4 個系列清單名稱與要放哪些片（列 ID）。
   - 橫幅設計稿 `data/growth/banner_draft.png`：2560×1440，中央 1546×423 安全區兩行字「熊博士｜LCK・T1 每日精華」「每天實況轉會 Shorts・每週一支深度長片」。用泰迪熊 IP 素材（`assets/bear/` 有圖可用），不要用別人的選手照片當主視覺。
   - 非 LoL 片清單：片名、ID、觀看、建議（不公開／保留／移副頻道）。**只建議，由使用者決定**。
4. 建立 `data/growth/experiments.json` 的 log 紀錄（照第 2 點）。`status.json` 加 growth 欄。

不改上架包本身（領導者會抄）、不改成品與 plan、不改工具。
