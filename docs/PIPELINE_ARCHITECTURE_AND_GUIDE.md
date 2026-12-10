# Multi-Agent Autonomous Video Production System — 架構診斷、整合規格與操作手冊

---

## 一、第一階段診斷：現有系統分析與無損升級策略

### 1. 現有系統架構診斷（`d:\Projects\lol-shorts-agent`）
| 檢查維度 | 升級前現況（實測查核） | 診斷結論與整合策略 |
|---|---|---|
| **Agent Framework** | 雙宿主環境：Antigravity Agent Runtime（支援 `invoke_subagent`、`run_workflow`、`.agents/` 技能與 MCP）＋舊版 `CLAUDE.md` 與 `docs/agents/*.md` 文字規範 | **保留相容、雙軌註冊**：新增獨立可執行的 Python 多 Agent 協調核心（`pipeline/`），同時註冊 `.agents/` Skill、MCP Server 與 `workflows/` |
| **任務接收與拆解** | 主對話人工閱讀 `CLAUDE.md` 手動拆解並呼叫 CLI 腳本 | 新增 `MasterOrchestrator`（`pipeline/master_orchestrator.py`）自動解析需求並建立 11 階段 DAG |
| **工具選擇與註冊** | 16 支獨立 CLI 腳本（`tools/make_short.py`、`gap_check.py`、`audio_check.py`、`sheet.py`、`listen.py`、`peek.py` 等），無統一 JSON Schema 或 MCP 註冊 | 新增 `pipeline/video_adapter_tools.py`（6 大標準工具＋Input/Output Schema 驗證）與 `pipeline/mcp_server.py`（MCP JSON-RPC 2.0 STDIO Server） |
| **剪輯規劃格式** | `make_short.py` 自訂秒數制 `plan.json`（混雜 TTS／yt-dlp／ASS 樣式，非標準毫秒制 EDL） | 建立正式 `schemas/edl-1.0.schema.json`（`video-production-edl/1.0`，全毫秒整數時間碼），並提供 `legacy_plan_to_edl()` 雙向相容橋接器 |
| **狀態與 Checkpoint** | 僅有 Markdown 筆記（`docs/STATE.md`、`docs/停手收據.md`）與片段 `.mkv` 快取，無資料庫狀態機與斷點恢復 | 新增 `pipeline/state_store.py`（SQLite WAL 狀態機、`jobs`／`checkpoints`／`event_logs` 三表、SHA-256 產物校驗與 `video_adapter_recover`） |
| **非同步與平行能力** | 單程序循序執行 | `MediaAnalystAgent` 採用 `ThreadPoolExecutor` 平行分析多支素材；SQLite WAL + `busy_timeout=15000` 支援多任務同時併發渲染 |
| **FFmpeg / FFprobe 現況** | `.venv` 內含 `imageio-ffmpeg`（FFmpeg 7.1 執行檔）與 `PyAV 18.1.0`（直接連結 `libavformat 62.12`／`libavcodec 62.28`），但系統 `PATH` **未安裝獨立 `ffprobe.exe`** | `probe_media()` 實作雙層真實探測：優先偵測 `ffprobe` 執行檔，若無則透過 `PyAV (libavformat)` + `ffmpeg` 讀取真實容器與串流資訊，並在報表中誠實標註 `probe_engine` |
| **品質驗收（QC）** | `gap_check.py`、`audio_check.py`、`sheet.py` 需人工串接，且無自動退回重修迴圈 | 新增 `pipeline/qc_engine.py` 嚴格分離 **Technical QC** 與 **Editorial QC**，不合格時產出結構化 `revision_directives` 觸發 `PHASE_10_REVISION`（最多 3 輪） |

### 2. 沿用與新增模組對照
- **完整保留不破壞**：`tools/make_short.py`、`tools/card.py`、`tools/gap_check.py`、`tools/audio_check.py`、`tools/listen.py`、`tools/peek.py`、`tools/sheet.py`、`tools/say_check.py`、`tools/housekeeper.py`、`config.json`。
- **全新整合核心**：
  - `schemas/edl-1.0.schema.json`、`schemas/edl.example.json`、`schemas/sample_project_request.json`
  - `pipeline/errors.py`（8 大標準錯誤碼與恢復策略）
  - `pipeline/state_store.py`（SQLite WAL 狀態機、依賴檢查、Checkpoint SHA-256 驗證）
  - `pipeline/ffmpeg_adapter.py`（安全無 Shell Injection 之 FFmpeg/PyAV 引擎、解析度/FPS/靜音軌正規化、BGM 混音、SRT 燒錄、原子暫存改名）
  - `pipeline/edl_validator.py`（Draft 2020-12 Schema + 實體媒體時間碼與安全邊界驗證器）
  - `pipeline/qc_engine.py`（分離式 Technical QC 與 Editorial QC）
  - `pipeline/video_adapter_tools.py` + `pipeline/mcp_server.py`（6 大註冊工具 CLI 與 MCP Server）
  - `pipeline/agents.py` + `prompts/*.md`（7 大專業 Agent 實作與正式 Prompt 規格）
  - `pipeline/workflow_runner.py` + `pipeline/master_orchestrator.py` + `workflows/video_production_workflow.py`（11 階段自動工作流與總控中心）
  - `tests/test_video_pipeline.py`（17 項真實媒體自動化測試）

---

## 二、系統整合架構圖（Mermaid）

```mermaid
flowchart TD
    User["使用者需求 / JSON Project Request"] --> MO["Master Orchestrator\n(pipeline/master_orchestrator.py)"]
    MO --> WR["11-Phase Workflow Runner\n(pipeline/workflow_runner.py)"]
    WR <--> DB[("SQLite WAL State & Checkpoints\n(data/pipeline_state.db)")]

    subgraph Agents["7 大專業分工 Agent (pipeline/agents.py)"]
        A1["1. ProducerAgent\n(PHASE 01 Intake)"]
        A2["2. MediaAnalystAgent\n(PHASE 03 Parallel Analysis)"]
        A3["3. CreativeDirectorAgent\n(PHASE 04 Hook & Arc)"]
        A4["4. EditingPlannerAgent\n(PHASE 05 EDL & PHASE 10 Revision)"]
        A5["5. ToolOperatorAgent\n(PHASE 06 Dry-Run & PHASE 07 Render)"]
        A6["6. QualityControllerAgent\n(PHASE 08 Tech QC & PHASE 09 Editorial QC)"]
        A7["7. DeliveryAgent\n(PHASE 11 Versioned Manifest)"]
    end

    WR --> A1 --> A2 --> A3 --> A4 --> A5 --> A6
    A6 -- "QC Failed & rev < 3\n(revision_directives)" --> A4
    A6 -- "Tech + Editorial PASS" --> A7

    subgraph ToolLayer["Tool Orchestration Layer (video_adapter_tools.py + mcp_server.py)"]
        T1["video_adapter_probe"]
        T2["video_adapter_validate"]
        T3["video_adapter_render"]
        T4["video_adapter_qc"]
        T5["video_adapter_status"]
        T6["video_adapter_recover"]
    end

    A2 --> T1
    A4 --> T2
    A5 --> T3
    A6 --> T4
    MO --> T5 & T6
```

---

## 三、7 大專業 Agent 職責與介面規格

| Agent | 對應階段 | 輸入 | 輸出產物 | 完成與防呆條件 |
|---|---|---|---|---|
| **ProducerAgent** | `PHASE_01_PROJECT_INTAKE` | 原始請求 JSON | `01_project_brief.json` | 驗證 `project_id`、`job_id`、比例與目標毫秒數；缺漏拋出 `INPUT_ERROR` |
| **MediaAnalystAgent** | `PHASE_03_MEDIA_ANALYSIS` | `02_asset_manifest.json` | `03_media_analysis.json` | 多執行緒平行呼叫 `video_adapter_probe`、SHA-256 去重、亮度分鏡與音量峰值偵測；未實測項目一律標記 `"unavailable"`／`"unverified"` |
| **CreativeDirectorAgent** | `PHASE_04_CREATIVE_PLANNING` | Brief + Media Analysis | `04_creative_plan.json` | 規劃前 3 秒開場 Hook、敘事節奏上限 `max_shot_ms`、情緒曲線與混音比例 |
| **EditingPlannerAgent** | `PHASE_05_EDIT_PLANNING`、`PHASE_10_REVISION` | Creative Plan + Assets（或 `revision_directives`） | `05_edl_rN.json` | 產出全毫秒制 `video-production-edl/1.0` 並強制通過 `video_adapter_validate` |
| **ToolOperatorAgent** | `PHASE_06_DRY_RUN`、`PHASE_07_EDIT_EXECUTION` | 已驗證 EDL | `06_dry_run_rN.json`、`final.mp4`、`final.srt` | 僅能透過 `video_adapter_render` 執行，實際核驗檔案存在與雜湊後才回報成功 |
| **QualityControllerAgent** | `PHASE_08_TECHNICAL_QC`、`PHASE_09_EDITORIAL_QC` | `final.mp4` + EDL | `08_technical_qc_rN.json`、`09_editorial_qc_rN.json`、`*_qc_sheet.jpg` | 技術 QC 與內容 QC 獨立執行；不合格時附帶可執行之 `revision_directives` |
| **DeliveryAgent** | `PHASE_11_DELIVERY` | 雙重 PASS 報告 + 成片 | `delivery/vN/delivery_manifest.json`、`PRODUCTION_REPORT.md`、`thumbnail.jpg` | 任一 QC 未過立即拋出 `DELIVERY_ERROR` 阻擋交付 |

---

## 四、安裝與操作指南

### 1. 環境需求
- 作業系統：Windows / Linux / macOS
- Python 環境：`d:\Projects\lol-shorts-agent\.venv\Scripts\python.exe`（Python 3.11+，已內建 `imageio-ffmpeg`、`av (PyAV)`、`faster-whisper`、`edge-tts`、`yt-dlp`；不需額外安裝外部套件即可離線執行全套生產線）。

### 2. 常用 CLI 操作命令

```powershell
cd d:\Projects\lol-shorts-agent

# 1. 查看已註冊的 6 大工具與 JSON 輸入 Schema
.\.venv\Scripts\python.exe -m pipeline.video_adapter_tools list

# 2. 單獨探測任意影片／音訊素材資訊
.\.venv\Scripts\python.exe -m pipeline.video_adapter_tools video_adapter_probe --json "{\"path\": \"data/cache/jensen_2026/msnow_reinstate.mp4\"}"

# 3. 驗證 EDL 1.0 檔案合法性
.\.venv\Scripts\python.exe -m pipeline.video_adapter_tools video_adapter_validate --json "{\"edl\": \"schemas/edl.example.json\"}"

# 4. 啟動 Master Orchestrator 執行完整 11 階段自動生產線
.\.venv\Scripts\python.exe -m pipeline.master_orchestrator run schemas/sample_project_request.json

# 5. 查詢任務即時狀態與歷史紀錄
.\.venv\Scripts\python.exe -m pipeline.master_orchestrator status job_e2e_jensen_mvp

# 6. 從 SQLite Checkpoint 自動斷點續跑（僅執行未完成階段）
.\.venv\Scripts\python.exe -m pipeline.master_orchestrator recover job_e2e_jensen_mvp

# 7. 執行完整 17 項自動化測試套件
.\.venv\Scripts\python.exe tests/test_video_pipeline.py
```

### 3. MCP Server 掛載設定
已在 `.agents/mcp_config.json` 配置 `video-production-adapter` STDIO 伺服器，支援標準 MCP `initialize`、`tools/list` 與 `tools/call`。

---

## 五、系統限制與誠實揭露事項（System Limitations）

1. **獨立 `ffprobe` 執行檔**：目前本機環境未安裝獨立 `ffprobe.exe` 二進位檔；`video_adapter_probe` 與 `Technical QC` 已實作自動偵測——若主機安裝 `ffprobe` 則優先呼叫 `ffprobe`，否則使用同源 C 函式庫 `PyAV (libavformat/libavcodec)` 搭配 `ffmpeg` 進行真實串流探測與解碼驗證，並在報告中如實標記 `"probe_engine": "pyav_libavformat+ffmpeg"`。
2. **離線環境下之語音轉文字（ASR）與視覺語意辨識**：`MediaAnalystAgent` 預設不強制聯網下載大型模型；若素材無外掛 `.srt` 且未開啟本機快取 Whisper（`enable_asr=true`），`transcript_status` 會誠實標記為 `"unavailable"`，`visual_subjects` 標記為 `"unverified"`，絕不捏造對白或人物身份。
3. **AI 配音（`edge-tts`）與外部素材下載（`yt-dlp`）**：現有 `tools/make_short.py` 產生全新語音或抓 YouTube 影片時需外網連線權限；本自動化管線對所有已入庫本機素材（MP4／MP3／PNG／SRT）可 100% 離線沙盒獨立運作。
