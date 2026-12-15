# 目前狀態（主對話每次收工改寫，40 行以內）

更新：2026-12-15（Claude Code 領導者）

## 🔴 12-13 底層邏輯 v2：長片主力
- 規格 `docs/production_logic_v2.md`：每週 4–5 支 16:9 長片（A 事件整理 5–8 分鐘／B 爭議復盤 6–9／C 研究筆記 8–12），Shorts 從長片 ✂ 模組切。範本 `data/templates/longform_event_v2.json`、縮圖 `tools/thumb.py`、長片評分表 v2 §6。對標峽谷韓流。
- v2 第一支長片「Zeus 回歸後 T1 新五人的第一週」（Antigravity 製作）：三支 PASS（長片 14／S1 15／S2 14），上架包 output/2026-12-13/t1week_上架包.md，待使用者人耳驗收與上傳。教訓：多人遊戲認人看發言頭像（docs/lessons.md）。
- 12-15 使用者：畫面學峽谷韓流、刪晃動 → 新 look editorial＋tools/mograph.py（v2 §3.5）；make_short 停用 zoomin／zoomout；T1 週報長片已改成新風格重剪，兩支 Shorts 去晃動重剪。使用者裝了 yt-* 技能包（本機、英文為主，分數只參考）。

## 指揮方式（12-08 起）
- **12-13 恢復派工給 Antigravity**（使用者：確認好工作再外派）：領導者先定選題／查證／指令單，Antigravity 只照單做。Analyst／Growth／事實關／上架包由領導者自己做；Scout 派 shorts-scout，Editor／Longform 派 shorts-editor，審片派 shorts-director，一次最多 2 個子代理。
- 配音：zh-TW-HsiaoChenNeural（Shorts +10%、長片 +0%），YunJhe 仍壞。🔒 鎖定念法不改。

## 12-09 新規（使用者）
- **最終目標是 YPP 營利**：每支片都要過「重複使用的內容」審核 → Shorts 照 docs/template.md「營利優先：解說三明治」（前提旁白＋原聲笑點＋≥2 資訊字卡＋結尾觀點，加值 ≥25%，plan 寫 original_value）。2027-02-01 起新門檻 8,000 小時／2,000 萬。
- **不可重複已上架內容**：scout 交 dup_check；editor 開剪前、reviewer 審片都比對頻道 all_videos、used.json、plans 來源＋秒數。
- **題材聚焦 T1 選手**（現役五人＋教練團）；他隊題材只當備用；每天幾支照使用者說的。
- 素材優先直播錄影（longform_craft 4c）；T1 選手 SOOP VOD 多為訂閱限定，拿不到就用官方剪輯版並先私人上傳。

## 待使用者
- **12-12 Tom 兩支**（Claude 重做 Muse v2）：output/2026-12-12/gaming/01_換下Oner_不是他打不好、01_Faker大賽變強_Tom說原因；上架包 output/2026-12-12/tom_上架包.md；人耳確認 Oner 喔呢、Tom、Painter、Gen.G、LoL 念法。Muse v1/v2 不要上。
- 12-10／12-11 待耳檢：大阪見面會、三猴拆炸彈 v4。
- **12-09 上架**：kr04 Peyz 訂燉雞（PASS，output/2026-12-09/kr-lol_上架包.md），先人耳再私人上傳。kr01（已上架 PHqMW_ZCdZI）、kr02（與 XBVSBXjeGzo 同段）不要上。
- **長片 繪畫教室 v6.1**：PASS，看 data/work/2026-12-06_chameleon/v6_verify/user_check.jpg＋耳機驗收後私人上傳。
- YouTube 上自己改：短片 #3 標題／說明「窗簾」；KI6fmOoNqno 標題「五人鎖到 2029」可能有誤（Oner、Peyz 到 2028）。
- 申請 YPP 前：萌寵合集／ASMR／非 LoL 舊片設私人、頻道名去掉「每日精華」改解說定位（使用者自己在 Studio 做）。

## 備用題材
- x02（燉雞下集：外送到了 Peyz 卡排位，nWI3nocEdDg 314–474 秒）→ 12-10 以後；字卡要寫絕對年月。
- kr03 Tom 擱置；W50-2 長片暫停（等使用者說要續）。

## 開工讀
- docs/停手收據.md 最上面幾筆；每日流程 prompts/kr_lol/00_PIPELINE.md（執行者暫時換成 Claude 子代理）。

## 12-10 收工
- 新片「2027三件新裝備」：output/2026-12-10/gaming/01_2027三件新裝備_雙生暗影回來了/（統籌 14/16；v2 已改 zoom 1.6、開頭句、卡片「最多」；封面用使用者自製；使用者說不用再審）。封面日期是外媒預估，說明欄已註明。
- Keria 長片 v3＋4 支 Shorts、Muse 介紹短片：待使用者人耳後自己上架。
- Muse 技能包：docs/muse_skillpack.md（使用者要拿去給 Muse AI）。Muse API 要付款→不用；第三方 MCP 不接。
