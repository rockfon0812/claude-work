# Antigravity 重剪指令 v2：LPL 上下集改成「直播原話」版（2026-11-30，Claude Code）

使用者 11-30：「LPL收視率會較低 因此這上下集要蒐集勁爆且特別的訊息 例如選手直播所說與互動等等」。
v1（`01_LPL大清洗_上集`、`02_LPL自由市場_下集`）作廢；plan 備份 `data/plans/2026-11-30_lpl-transfers_v1.json`。

## 讀
- 選題單（已改 v2）：`data/briefs/2026-11-30_lpl-transfers.json` —— 看 `v2_note`、各集新的 `topic`／`script_draft`／`facts`（S 開頭是本次新增）／`clips_candidates`。
- 規則照舊：`.agents/rules/claude-sync.md`、`docs/template.md`。

## 怎麼剪
- 直接改 `data/plans/2026-11-30_lpl-transfers.json` 兩個項目（標題建議：上集「AL老闆直播爆氣｜上集」、下集「Viper之爭｜下集」）。
- **原聲片段**（script_draft 標【原聲】）：該段 `mute: false`、不放旁白，自己寫繁中字幕（`subs`，照 facts 裡的原話，可刪口語贅字但不能改意思）；原片有內嵌字幕就不要再疊同樣的字（用 `cover_subs` 蓋或只留我們的）。旁白段照舊靜音原片。
- 原聲段以外的畫面可沿用 v1 已 peek 的片段（clips_candidates 裡標「v1 已 peek」）。新素材一定先 `peek.py`；`yykZIlkAjC8` 223–235s 說話的人要親眼確認是 ON 才能用。
- ON 粉絲留言那格（NgVcuThm97E 約 48–52s）：要把右側留言欄放大到字看得清楚，旁白／字幕寫明是「粉絲留言」。
- 每集 45–58 秒、**絕不超過 58 秒**；前 3 秒就是原聲重擊；Yunxi 配音；CC BY 配樂（原聲段配樂壓低）；loudness -14；無進度條、無片尾。
- 事實等級：AL 老闆、Viper 的話是本人原聲（可直接引用）；KRX 是「韓媒報導」；BLG 接觸其他下路是「網傳」；Viper 合約日是「據合約資料」。不要寫成官宣。
- 自查後在 `docs/review_queue.md` 登記兩列「待審」（v2），舊 v1 兩列改「作廢（v2 取代）」；更新 `data/work/lpl_transfers/status.md`。

## 不要
- 不上架、不碰帳號；🔒 鎖定念法不得改。
