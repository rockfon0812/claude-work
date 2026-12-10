# Keria 恐怖遊戲 重剪：剪輯指令（兩組各剪一版，統籌擇優）

## 必讀
1. `data/work/keria_pacify/quality_bar.md`（品質標準：PASS 15/16＋8 條硬條件）
2. `data/work/keria_pacify/clipsheet.json`、`clipsheet.md`（20 個聲音對齊的瞬間：誰講、韓文、繁中、Keria 表情、鬼事件、封面候選、建議故事線與「不能寫的因果」）
3. `data/work/keria_pacify/stack_index.json`（已做好的直式上下分割素材：`data/work/keria_pacify/stack/m01.mp4`…`m20.mp4`、`cover_1393.mp4`、`cover_1518.mp4`、`ghost2_2577.mp4`。**plan 的 url 填這些本機檔路徑，start／end 用檔內秒數**；`speech_in_file` 是台詞在檔內的起訖）
4. `.agents/rules/claude-sync.md`、`docs/template.md`、`tools/make_short.py` 開頭說明
5. 上一版被退回的原因：`docs/reviews/2026-12-02_kr-lol.md` 最後「獨立複審」一節

## 兩組分工（不要互相改對方的檔）
| | A 組（Antigravity） | B 組（shorts-editor 子代理） |
|---|---|---|
| plan | `data/plans/2026-12-02_keria-v3a.json` | `data/plans/2026-12-02_keria-v3b.json` |
| 輸出資料夾 | `output/2026-12-02/gaming/04_<標題>_A/` | `output/2026-12-02/gaming/05_<標題>_B/` |
| 風格 | look `classic`，字體不可用 huninn；有開頭 1 句＋結尾 1 句旁白 | look `impact` 或 `pop`，字體不可用 huninn；旁白最多開頭 1 句，以原聲＋大字幕為主 |

兩版都要：45–58 秒；mode 用 narrated（原聲段 orig_volume 1.0、旁白段靜音或壓低）；字幕＝clipsheet 的 zh（可微調成口語但不加料），時間對準 speech_in_file；不確定的句子（clipsheet 標註）寫（尖叫）或不寫；plan 要有 `cover`（用 stack 素材或原片 data/work/keria_pacify/src.mp4 的 cover_candidates 秒數，Keria 有表情的一格，可配鬼的畫面）；配樂 CC BY 並保留授權行；說明欄不暗示因果、出處寫「2026-11-30 Keria 直播（SOOP）｜YouTube 새벽 오브 轉載」。

## 自查（交件前一定要做）
- `tools/say_check.py <plan>`；渲染後從 short.mp4 重新抽格看（中文路徑先複製到 ASCII 暫存檔）。
- **`tools/listen.py --file short.mp4`**：每個原聲段聽寫結果要和字幕同一句；把對照表寫進 `上傳資訊.txt` 最後的【自查】。
- ebur128 約 -14 LUFS、silencedetect 無死寂段、看 cover.jpg。
- 在 `docs/review_queue.md` 加一列「待審（Keria 重剪 A／B 組）」。

## 不要
- 不上架、不碰帳號；不改 🔒 鎖定念法；不改另一組的 plan／資料夾；不改 kr01 舊版資料夾與 2026-12-02_kr-lol.json。
