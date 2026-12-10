---
name: video-production-pipeline
description: >-
  Autonomous 11-Phase Multi-Agent Video Production Pipeline powered by standardized
  video-production-edl/1.0 JSON, Python + FFmpeg/PyAV tool adapters, SQLite checkpoint
  recovery, separated Technical/Editorial QC, and 7 specialized agents.
---

# Autonomous Multi-Agent Video Production Pipeline

## Overview
Use `pipeline/master_orchestrator.py` and `pipeline/video_adapter_tools.py` whenever executing automated, checkpointed, schema-validated multi-agent video production in `d:\Projects\lol-shorts-agent`.

## Registered Tools (`pipeline/video_adapter_tools.py` & MCP `pipeline/mcp_server.py`)
1. `video_adapter_probe` — Inspect video/audio/image metadata (`duration_ms`, `width`, `height`, `fps`, codecs, streams).
2. `video_adapter_validate` — Validate `video-production-edl/1.0` JSON against `schemas/edl-1.0.schema.json` and physical media.
3. `video_adapter_render` — Safe `subprocess` FFmpeg renderer (multi-clip concat, resolution/FPS normalization, silent-audio synthesis, BGM mixing, fades, SRT burn-in, atomic temp-to-final rename).
4. `video_adapter_qc` — Separated `technical` QC and `editorial` QC with structured `revision_directives`.
5. `video_adapter_status` — Query SQLite job progress, checkpoints, and error state.
6. `video_adapter_recover` — Verify checkpoint SHA-256 artifacts and resume interrupted jobs without repeating completed phases.

## Quick Commands
```powershell
# List registered tools & input schemas
.venv\Scripts\python.exe -m pipeline.video_adapter_tools list

# Run full 11-phase multi-agent production job
.venv\Scripts\python.exe -m pipeline.master_orchestrator run schemas/sample_project_request.json

# Query status or recover interrupted job
.venv\Scripts\python.exe -m pipeline.master_orchestrator status <job_id>
.venv\Scripts\python.exe -m pipeline.master_orchestrator recover <job_id>
```
