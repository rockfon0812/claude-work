# Multi-Agent Video Production System — 自動化測試報告

- **執行時間**：`2026-11-24T05:38:03.107114+00:00`
- **測試總數**：`20`｜**通過**：`20`｜**失敗**：`0`

| 測試編號 | 測試項目 | 預期行為 | 實際結果摘要 | 耗時 | 狀態 |
|---|---|---|---|---|---|
| `TEST_01` | 正常單段影片剪輯 | 輸出 2000ms 1080p@30fps MP4 並通過 Technical/Editorial QC | `{"duration_ms": 2027, "qc_passed": true}` | `2000ms` | **PASS** |
| `TEST_02` | 多段影片串接與轉場 | 三段無縫串接為 4500ms MP4 且 QC PASS | `{"clips": 3, "duration_ms": 4557}` | `2125ms` | **PASS** |
| `TEST_03` | 不同解析度素材正規化串接 | 自動 scale+pad 統一輸出 1920x1080 | `{"normalized_resolution": "1920x1080", "warnings_logged": 4}` | `1438ms` | **PASS** |
| `TEST_04` | 不同影格率素材（24fps + 60fps → 30fps） | 正規化為 30.0 fps 並通過 Technical QC | `{"output_fps": 30.0}` | `1375ms` | **PASS** |
| `TEST_05` | 無音訊串流素材（自動補齊靜音軌串接） | 無音軌素材與有音軌素材成功串接並輸出雙聲道 AAC | `{"source_has_audio": false, "output_has_audio": true, "channels": 2}` | `1031ms` | **PASS** |
| `TEST_06` | 背景音樂混合與淡入淡出 | 靜音畫面成功混入 BGM 且平均響度 > -35 dBFS | `{"mean_dbfs": -31.07, "qc_passed": true}` | `1780ms` | **PASS** |
| `TEST_07` | SRT 字幕產出與畫面燒錄 | 產出合法 UTF-8 SRT 並成功燒錄進 MP4 通過雙重 QC | `{"exported_srt_entries": 2, "srt_path": "output\\pipeline_autotests\\t07_srt_burn\\out.srt"}` | `1781ms` | **PASS** |
| `TEST_08` | EDL 時間碼錯誤攔截（負數、超出片長、倒置與重疊） | Validator 回傳 valid=False 並阻擋渲染（VALIDATION_ERROR） | `{"valid": false, "caught_error_count": 6, "render_blocked_code": "VALIDATION_ERROR"}` | `47ms` | **PASS** |
| `TEST_09` | 素材不存在錯誤攔截 | 回傳標準化 ASSET_ERROR 並在驗證階段攔截 | `{"probe_error_code": "ASSET_ERROR", "validator_caught": true}` | `0ms` | **PASS** |
| `TEST_10` | 損壞輸入失敗處理、保護原始素材與目錄越界阻擋 | 攔截損壞素材、禁止覆蓋原片、阻擋路徑越界 | `{"corrupt_caught": "ASSET_ERROR", "source_asset_intact": true, "traversal_blocked": "INPUT_ERRO` | `16ms` | **PASS** |
| `TEST_11` | 渲染過程中斷與暫存檔原子清理 | 回報 RENDER_ERROR、不殘留半成品 MP4、保留 Phase 01-06 Checkpoints | `{"error_code": "RENDER_ERROR", "partial_output_absent": true, "last_successful_phase": "PHASE_0` | `1202ms` | **PASS** |
| `TEST_12` | SQLite Checkpoint 斷點續跑與防重跑驗證 | 精準從 PHASE_07 恢復執行至 PHASE_11 完成，Phase 01–06 零重複執行 | `{"resumed_from": "PHASE_07_EDIT_EXECUTION", "phase_01_attempts": 1, "final_status": "COMPLETED"` | `4531ms` | **PASS** |
| `TEST_13` | 損壞／截斷輸出檔案偵測 | Technical QC 實際解碼驗證失敗並回報 passed=False | `{"qc_passed": false, "detected_errors": ["Corrupted or unreadable media container 't13_corrupte` | `16ms` | **PASS** |
| `TEST_14` | QC 不合格觸發 PHASE_10 自動修正並交付 v2 | Phase 09 攔截 → Phase 10 自動縮短修正字幕 → 重剪通過雙重 QC 交付 v2 | `{"revision_count": 1, "delivered_version": "v2", "editorial_score_after_fix": 10.0}` | `5936ms` | **PASS** |
| `TEST_15` | 多個影片任務同時平行執行（SQLite WAL 併發壓力測試） | 3 個平行任務零鎖死、零暫存衝突，全數完成交付 | `{"concurrent_jobs": 3, "completed_jobs": ["job_t15_concurrent_1", "job_t15_concurrent_2", "job_` | `6484ms` | **PASS** |
| `TEST_16` | 真實 1080p 素材完整 11 階段端到端 MVP 生產驗收 | 7 大 Agent 自動完成素材分析、EDL 生成、FFmpeg 渲染、雙重 QC 與交付包產出 | `{"job_id": "job_e2e_jensen_mvp", "output_mp4": "D:\\Projects\\lol-shorts-agent\\output\\pipelin` | `250ms` | **PASS** |
| `TEST_17` | MCP STDIO Server JSON-RPC 2.0 協定與工具呼叫驗證 | 成功註冊 6 個 video_adapter_* 工具並透過 MCP 呼叫回傳結構化 JSON | `{"mcp_tools_exposed": ["video_adapter_probe", "video_adapter_validate", "video_adapter_render",` | `906ms` | **PASS** |
| `TEST_18` | EDL 1.1 宣告式資訊卡（info_cards）自動繪製與剪入 | 自動繪製 PNG 資訊卡並與影片片段無縫合成通過雙重 QC | `{"card_rendered": true, "card_bytes": 140707, "duration_ms": 3536}` | `2593ms` | **PASS** |
| `TEST_19` | EDL 1.1 AI 配音軌（audio_tts_tracks）、發音詞典與自動壓低原音 | 正確套用發音詞典、旁白段自動壓低原音至 0.06 並自動產出對齊 SRT | `{"pronunciation_ok": true, "auto_srt_entries": 1, "ducked_and_mixed": true}` | `2108ms` | **PASS** |
| `TEST_20` | EDL 1.1 頻道片尾（8s 動動熊熊片尾）無縫自動接合 | 主片 2s + 熊熊片尾 8s 無縫輸出 ~10s 並通過 Technical QC | `{"main_ms": 2000, "total_with_bear_outro_ms": 10000, "technical_qc_passed": true}` | `1969ms` | **PASS** |
