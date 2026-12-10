"""Antigravity Dynamic Multi-Agent Workflow (`run_workflow` compatible).

Orchestrates LLM reasoning agents (Creative Direction & Editorial Visual Review)
alongside deterministic `MasterOrchestrator` / `video_adapter_*` tool execution.

Usage via Antigravity `run_workflow`:
  run_workflow(
      ScriptPath="d:/Projects/lol-shorts-agent/workflows/video_production_workflow.py",
      Args={"request_file": "data/requests/sample_request.json"},
      Cwd="d:/Projects/lol-shorts-agent",
      Description="Multi-Agent Autonomous Video Production Pipeline"
  )
"""

phase("Phase 1-3: Intake & Parallel Media Analysis")
req_file = args.get("request_file", "schemas/sample_project_request.json")
log(f"Starting Multi-Agent Video Production Workflow for: {req_file}")

intake_out = await call_tool(
    "run_command",
    CommandLine=f".venv\\Scripts\\python.exe -m pipeline.master_orchestrator run {req_file} --interrupt-after PHASE_03_MEDIA_ANALYSIS",
    WaitMsBeforeAsync=10000,
    toolSummary="Run Phase 1-3 intake and media analysis",
)
log("Intake & Media Analysis completed.")

phase("Phase 4-11: Creative Direction, EDL Render, Separated QC & Delivery")
job_id = args.get("job_id", "job_e2e_jensen_mvp")
final_out = await call_tool(
    "run_command",
    CommandLine=f".venv\\Scripts\\python.exe -m pipeline.master_orchestrator recover {job_id}",
    WaitMsBeforeAsync=10000,
    toolSummary="Resume Phase 4-11 render, QC, and delivery",
)
log(final_out)
