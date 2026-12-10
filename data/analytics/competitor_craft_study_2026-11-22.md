# YouTube 標竿創作者影片技術學習報告（2026-11-22）

- **掃描標竿影片數**：32 支（跨 4 大賽道：中文深度說書長片、爆款 LoL Shorts、中文 LoL 短片、電競規則／轉會深度解析）
- **實測前 30 秒剪輯節奏樣本**：4 支（平均每 **4.98 秒** 切 1 鏡｜每分鐘 **44.2 刀**）

## 一、標竿爆款剪輯節奏實測（ffmpeg 場景偵測）

| 賽道 | 頻道 | 觀看數 | 平均單鏡秒數 | 每分鐘切鏡數 | 前 3 秒切鏡 | 片名 |
|---|---|---:|---:|---:|---:|---|
| 中文深度說書長片 | 呆梦demo官方频道 | 609,587 | 1.77s | 25.4 | 0 | 四冠王Faker十大绝境神操作，李哥拯救T1的开团有多离谱？解说看完都尖叫出 |
| 爆款 LoL Shorts | EpicSkillshot - LoL VOD Library | 1,224,872 | 0.38s | 142.9 | 1 | Faker with some godlike Barrel Roll me |
| 中文 LoL 短片爆款 | 小小大英雄 | 1,189,931 | 3.54s | 8.5 | 1 | FAKER回歸後，四個隊友的表情變化(前後差異)!! |
| LCK 轉會與賽評分析 | lolhighlights | 1,087,985 | 14.23s | 0.0 | 0 | [Worlds] Ex-pro cracks up at T1 pickin |

## 二、高流量標題特徵分布

- `question_hook`：6 支（**18.8%**）
- `exclamation_emotion`：17 支（**53.1%**）
- `number_or_rank`：27 支（**84.4%**）
- `superlative_or_contrast`：5 支（**15.6%**）
- `player_or_team_anchor`：32 支（**100.0%**）

## 三、可直接套用到「熊博士」下一批影片的 4 項剪輯技術升級

1. 前 3 秒必須出現至少 1 次明確視覺切換或動態強調（推近/大字/反差畫面），嚴禁靜態待機。
2. 數據卡停留時間建議控制在 8–12 秒內，或中間穿插 2–4 秒實戰／選手特寫鏡頭打破靜態疲勞（避免單張卡片連停 25 秒以上）。
3. 長片採用「懸念提問開場 → 視覺化圖表/反差畫面 → 選手金句或實戰高光佐證 → 結尾二選一投票」四拍節奏。
4. Shorts 兩極化策略：25–30 秒純笑點／神操作片段（高重播率）＋ 46–55 秒高資訊量反差揭密（高完播＋留言論戰）。

## 四、標竿前 12 秒視覺鉤子截圖（供視覺拆解）

- **中文深度說書長片（呆梦demo官方频道，609,587 觀看）**：`D:\Projects\lol-shorts-agent\data\analytics\competitor_sheets\WOFs2Jn9nV4_hook_sheet.jpg`
- **爆款 LoL Shorts（EpicSkillshot - LoL VOD Library，1,224,872 觀看）**：`D:\Projects\lol-shorts-agent\data\analytics\competitor_sheets\2Jk26leBaEc_hook_sheet.jpg`
- **中文 LoL 短片爆款（小小大英雄，1,189,931 觀看）**：`D:\Projects\lol-shorts-agent\data\analytics\competitor_sheets\LH6lXYwV1L0_hook_sheet.jpg`
- **LCK 轉會與賽評分析（lolhighlights，1,087,985 觀看）**：`D:\Projects\lol-shorts-agent\data\analytics\competitor_sheets\KNy9L4Fogas_hook_sheet.jpg`


## 五、學習 Agent 肉眼拆解 4 支百萬觀看標竿的實戰技術（2026-11-22 視覺分析）

1. **長片「快節奏 B-roll 穿插法」（取經 `呆夢demo` 60.9 萬觀看）**：
   - 實測前 30 秒平均 **1.77 秒切 1 鏡**，開場用 Faker「噓」手勢特寫秒切捧盃全景。
   - **我方升級**：16:9 長片數據卡單張停留時間縮短至 **8–12 秒**，中間穿插 3–5 秒選手特寫或賽事高光，徹底消除靜態卡片疲勞。
2. **短片「前後對比反差結構」（取經 `小小大英雄` 118.9 萬觀看）**：
   - 用一句超直白情境字幕（「沒有 FAKER 輸到脫褲的表情」→ 後半反轉）串起選手臉部特寫，免複雜排版照樣破百萬。
   - **我方升級**：新增高爆款潛力短片模板「**前後反差對比**」（賽前放話 vs 賽後結果、隊友實況嚴肅 vs 瘋狂、轉隊前 vs 轉隊後）。
3. **「選手原聲語音＋繁中對話字幕」模式（取經 `lolhighlights` 108.7 萬觀看）**：
   - 把 T1 隊內語音（如 Oner「我沒玩過蒙多」vs Faker「蒙多有什麼難嗎」）翻成精準繁中白話字幕，把主舞台讓給選手原聲笑點。
   - **我方升級**：實況／隊內語音類短片改採「3 秒 AI 鉤子開場 ＋ 保留原聲對話配精準繁中角色字幕」。
4. **「Shorts 導流長片」策略（結合自家頻道 51,201 總觀看數據）**：
   - 自家 30,353 觀看的爆款 Shorts 與 16:9 長片流量落差極大，必須在 YouTube Studio 將高觀看 LoL Shorts 的「相關影片（Related Video）」直接綁定《LCK 奢侈稅》與《2027 LCK 五大豪門》長片。
