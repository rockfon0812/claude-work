# 剪輯指令：紅牛盃名單 Shorts rb01（Claude Code 派給 Antigravity，2026-11-28）

選題單：`data/briefs/2026-11-28_redbull-roster.json`（rb01）。**最晚 11-29 18:00 要能上架。**

## 規格
- narrated，look `news`，48–54 秒，9:16。旁白用 zh-CN-YunxiNeural（YunJhe 已失效），熱血語氣，照 docs/template.md。
- 開頭重擊：T1 五人名單字卡（用 tools/card.py 自己做，不要直接拿 Red Bull 的公告圖當全畫面），Zeus、Keria 打紅叉，大字「T1 紅牛盃少了兩個人」。
- 字幕白字黑框、不加黑底；不要進度條，不加片尾。

## 事實紀律
- 缺席原因只能照官方原文：Zeus 是「加入 T1 前就排定的個人行程」，Keria 是「比賽日期確定前就排定的行程」，不能猜是什麼行程。
- **F14（2024 紅牛盃 Rekkles 頂替 Keria 上場）只有創作者影片的說明欄當來源**。抽格在畫面上看到 Rekkles 打輔助才可以講，看不到就不要講。

## 素材
- 每段都要先抽格對準秒數；有聲音的段落要確認有沒有配樂（用 tools/listen.py 或看頻譜）。有配樂就靜音或換段落，只用自己的 CC BY 配樂。
- 不要用 `DZDsrh-inWY`、`gfVF1LRvluY`（11-27 的 kr02 已經用過）。
- 長直播 `81lnMlAp_NM` 只抓需要的幾秒，不要下載整部。
- 含版權音樂的話，一定要 ≤60 秒。

## 交付
- plan：`data/plans/2026-11-28_redbull-roster.json`；成品照工具預設放在 output/2026-11-28/。
- 自查後在 docs/review_queue.md 登記「待審」，不要自己標 PASS。

## 硬規則
只動自己的檔案。**另外兩個 Antigravity 正在做 Zeus 長片和 S2，`data/work/zeus_doc/` 和那兩個 plan 都不要碰。** 不上傳、不碰帳號；不寫 docs/STATE.md。
