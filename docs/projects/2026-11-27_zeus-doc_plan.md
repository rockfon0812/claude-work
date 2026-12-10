# 長片專案：Zeus 生涯紀錄片（2026-11-27 立案）

## 使用者決定
- 題材：**Zeus 生涯紀錄片**（使用者 11-27 深夜選定）。
- 人設：**熊博士熱血解說**，沿用標準模板（男聲 YunJhe 熱血旁白、等級跳字分色），長片另加數據卡和熊博士動畫串場。
- 長度：**7–10 分鐘**，16:9。
- 時效：Zeus 11-25 回 T1。~~12-5 紅牛盃首戰~~ → 11-27 官方公布 Zeus 不出賽紅牛盃，不再綁 12-5，盡快完成（目標 12-3）。

## 故事主線（暫定，事實全部要由第 1 棒查證後才算數）
回家 → 出道 → 封神 → 離開 → 另一邊 → 回家。開頭先放 11-25 回歸記者會，再倒敘生涯，最後回到 12-5 首戰的懸念。

## 工作鏈（一次最多 2 個子代理同時跑）
| 棒 | 負責 | 交付 | 檔案 |
|---|---|---|---|
| 1 | **shorts-scout**（素材靈感部門） | 生涯時間線、事實清單（每條附網址與等級）、素材片段清單（YouTube 網址＋起訖秒數＋畫面描述）、5 個名場面候選 | `data/briefs/2026-11-27_zeus-doc.json`、`data/work/zeus_doc/research.md` |
| 1b | **Claude Code 主對話**（Chrome 只讀） | 補 scout 抓不到的來源（Inven、X、韓網），核對有爭議的數字 | 同上，標「Claude Code 補」 |
| 2 | **shorts-director**（統籌部門） | 方案書：章節結構與每章秒數、每 30 秒的小高潮、3 個標題（好奇心／恐懼損失／反常識）、縮圖（≤4 字）、SEO 章節 | `data/work/zeus_doc/方案書.md` |
| 3 | **shorts-editor**（剪輯部門） | 四欄分鏡腳本（時間軸｜口播逐字稿｜畫面素材與運鏡｜字卡特效音效）＋可算圖的 16:9 plan | `data/work/zeus_doc/腳本.md`、`data/plans/2026-11-27_zeus-doc-long.json` |
| 3審 | **shorts-director** | 審腳本 16 分制，≥13 才進算圖；外加留存、合規兩關 | `docs/reviews/2026-11-27_zeus-doc.md` |
| 4 | **Antigravity**（`agy -p --settings`） | 實際算圖：TTS 旁白、數據卡 `card.py`、熊博士動畫 `anim_bear.py`、片尾 `endscreen.py` | `output/<日期>/…/long.mp4` |
| 5 | **Claude Code ＋ shorts-director** | 審成片（事實、字幕同步、音量、版權） | 同審片紀錄 |
| 6 | **Antigravity** | 從長片拆 3 支導流 Shorts（≤58 秒，說明欄寫「點左下角看長片」） | `data/plans/…_zeus-doc-shorts.json` |
| 7 | **shorts-director** | 上架包：長片＋3 支 Shorts | `output/<日期>/zeus-doc_上架包.md` |
| — | 使用者 | 親眼親耳驗收、上架 | — |

## 版權規則（11-27 開場秀被封鎖的教訓）
- 配樂只用 CC BY 或 YouTube 音效庫（例如 Kevin MacLeod），**不用**比賽轉播、MV 裡的歌。
- 比賽畫面：每段原片控制在短時間內，配上旁白、數據卡、熊博士串場，讓內容有轉化。
- 不用變調、鏡像、改速這類躲 Content ID 的手法。
- 導流 Shorts 含任何被聲明的音樂就壓在 60 秒內。

## 事實紀律
- 冠軍、MVP、年份、轉會日期、合約年限，每條都要有網址；只有報導（不是官方公告）要標「報導」。
- 選手評論不做人身攻擊；轉會原因沒有本人或官方說法，就寫「外界推測」或不寫。

## 進度（每棒完成就更新）
- [x] 1 scout（11-27 交：research.md＋選題單，42 條事實）　[x] 1b Chrome 補（紅牛盃名單：Zeus 不出賽 → 結尾改）　[x] 2 方案書（11-27 交：`data/work/zeus_doc/方案書.md`，9:02；已依主對話 11-27 晚官方 X 更新：Zeus 不出賽紅牛盃、結尾改「還要再等」、不再綁 12-5）　[x] 3 腳本（11-28 交：`data/work/zeus_doc/腳本.md`＋plan `data/plans/2026-11-27_zeus-doc-long.json`，9:08.9、78 段；記者會說話者抽格確認是 Zeus；敲頭鏡頭找不到不用；未算圖）　[x] 3審　[x] 4 算圖　[x] 5 審片（14/16）　[ ] 6 Shorts　[x] 7 上架包
