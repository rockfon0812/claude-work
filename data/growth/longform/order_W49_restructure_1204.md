# 派工單：W49 長片照第十六節重排（領導者，2026-12-04 19:40）

背景：使用者 15:20 裁示砍掉「Zeus、Keria 缺席，Untara、Rekkles 補位」背景，見方案書第十六節。zh-TW-YunJheNeural 目前被語音服務限流，所以**今晚不要做任何語音合成**：不跑 say_check、不跑 make_short、不跑 anim_bear render、不跑任何 edge_tts 測試。

今晚要做（全部不需要聲音）：
1. 照第十六節改寫 `data/growth/longform/2026-W49_腳本.md`，改成約 6 分鐘的新結構，五欄表格和留存地圖都要更新。
   - 刪掉：缺席官方說明卡、Zeus 合約畫面、WELCOME BACK HOME、Untara 和 Rekkles 介紹段、出賽名單卡。
   - 0:15–0:30 只留一句交代和三年走勢卡。
   - Untara、Rekkles 第一次在畫面上出現時用跳字標名字。
   - 開放迴圈表照新結構重寫，不能有「少了兩人」的鉤子。
2. 改 plan（`data/plans/2026-12-06_redbull-w49-rearranged.json` 和 `2026-12-06_redbull-recap-long.json` 的骨架），把要刪的片段拿掉；賽後的段落留【賽後】占位。
3. 熊博士三問動畫的稿子（`data/anim/redbull_long_intro.json`）如果有提到缺席，改掉，但**不要 render**。
4. 3 個標題、3 張縮圖草圖都改成不用「少了 Zeus／Keria」「少了兩人」，大字 ≤4 字，等賽後再定。
5. 方案書加「十七、重排交件」一節，列出改了哪些檔、刪了哪些片段、新的秒數預算。

明天（12-05）早上領導者確認 YunJhe 恢復後，再派你用 YunJhe +0% 重算 0:15–0:30 和三問動畫。
紅線：不寫任何賽果；🔒 鎖定念法不動（12-04 新增 Lucid→Lucy、Duro→督若、KRX 連念）；不上架。
