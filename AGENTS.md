# AGENTS.md（Antigravity 與其他 agent 的入口）

開工先讀：
1. `.agents/rules/claude-sync.md`：與 Claude Code 共用的硬規則（分工、事實查核、禁區、版權、偏好）。
2. `docs/STATE.md`：目前進度。
3. `CLAUDE.md`：完整工具表、評分表與流程。

技能包：
- `.agents/skills/bear-finance-animation/SKILL.md`：熊博士金融知識動畫（長片＋Shorts），選題、劇本、算圖、自查、上架包的完整流程。
- `.agents/skills/video-production-pipeline/SKILL.md`：EDL 製作線。
- `prompts/kr_lol/`：韓國 LoL 電競 Shorts 自動化流程（00 總覽與交接合約、01 分析學習、02 韓國抓取、03 設計剪輯、04 審核），每個 agent 開工讀自己那份。

分工（11-27 起，使用者已授權 Claude Code 派工）：Claude Code 蒐集素材、寫選題單 → 透過 `agy.exe -p "<指令>" --settings .agents\agy_editor_settings.json`（必要時限本專案剪輯加 `--dangerously-skip-permissions`）安排 Antigravity 剪輯與自查 → Claude Code 審片（`docs/review_queue.md`）→ 使用者自己上架。任何 agent 都不上架、不碰帳號與 `secrets/`／`.env`。
