# handoff/ — 熊博士（Muse）↔ 本機 Claude Code 接力區

## 這個資料夾是幹嘛的

熊博士（Muse，跑在雲端）跟本機 Claude Code（VS Code／CLI，跑在使用者 Windows 電腦）之間**沒有直連**。
這個資料夾就是雙方的共享區：一方把任務、成品資訊、審核結果寫成檔案放進來，另一方讀到後接著做，做完把回執寫回去。

## 檔案命名

- `YYYY-MM-DD-<主題>.md`：一份交接單 = 一個任務。
- 每份交接單固定寫：目標／背景／要做的事／相關檔案／完成標準／不要動什麼。
- 做完的一方在同一份檔案最下方加 `## 回執`，寫：做了什麼、成品在哪、審核分數、還缺什麼。

## 方向

| 方向 | 誰寫 | 誰讀 | 例子 |
|---|---|---|---|
| Muse → 本機 | 熊博士 | 本機 Claude Code（主對話） | 研究、架構、剪輯邏輯、標題字幕、plan JSON、審核報告 |
| 本機 → Muse | 本機 Claude Code | 熊博士 | 執行結果、成品路徑、`docs/STATE.md` 更新、本機才能做的事（跑 `make_short.py`、上傳前的人耳驗收） |

## 規則（跟專案既有規則一致）

- 本機執行、剪輯、測試由本機 Claude Code／Antigravity 負責；熊博士不直接改本機檔案、不控制 Antigravity。
- 每句旁白、每個數字都要有網址與等級（official／report／rumor），沒網址不能進片。
- 旁白配音鎖定 `zh-TW-HsiaoChenNeural`，Shorts +10%；念法鎖定（T1＝踢萬、Peyz＝佩茲等），詳見 `docs/muse_skillpack.md`。
- 審核用技能包第 9 節評分表，總分 ≥13/16 且無 0 分才通過；人耳／人眼驗收由使用者做。
- 使用者自己上架；任何一方都不上傳、不碰帳號與 `secrets/`、`.env`。
- 檔案同步方式：雙方各自 `git pull`／`git push` 這個 repo；不同時改同一份交接單，改之前先 pull。
