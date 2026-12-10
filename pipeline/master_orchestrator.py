"""Master Orchestrator — Top-Level Multi-Agent Video Production Control Center (Phase 4).

Responsibilities:
1. Receive user video production requests (`submit_project`).
2. Parse project scope & validate orchestration plan.
3. Decompose into the 11-phase DAG and determine parallel vs sequential agent stages.
4. Dispatch work exclusively to specialized agents (`ProducerAgent`, `MediaAnalystAgent`,
   `CreativeDirectorAgent`, `EditingPlannerAgent`, `ToolOperatorAgent`,
   `QualityControllerAgent`, `DeliveryAgent`) — never runs FFmpeg directly.
5. Enforce human confirmation guard on irreversible destructive actions.
6. Query job status (`get_status`) and perform checkpoint crash recovery (`recover_job`).
7. Verify all 14 MVP acceptance conditions before reporting final completion.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

from pipeline.errors import ErrorCode, PipelineError, classify_exception
from pipeline.ffmpeg_adapter import ROOT_DIR, resolve_in_workspace
from pipeline.state_store import StateStore
from pipeline.video_adapter_tools import DEFAULT_DB_PATH, TOOL_SPECS, invoke_tool
from pipeline.workflow_runner import WorkflowRunner


class MasterOrchestrator:
    def __init__(
        self,
        *,
        workspace_root: Path = ROOT_DIR,
        db_path: Path = DEFAULT_DB_PATH,
    ) -> None:
        self.workspace_root = Path(workspace_root).resolve()
        self.state_store = StateStore(resolve_in_workspace(db_path, self.workspace_root))
        self.runner = WorkflowRunner(
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )

    def build_execution_dag(self, request: dict[str, Any]) -> dict[str, Any]:
        """Decompose user request into explicit agent assignments and parallel/sequential topology."""
        asset_count = len(request.get("assets") or [])
        return {
            "project_id": request.get("project_id"),
            "job_id": request.get("job_id"),
            "registered_tools": sorted(TOOL_SPECS.keys()),
            "stages": [
                {"phase": "PHASE_01_PROJECT_INTAKE", "agent": "ProducerAgent", "mode": "sequential", "depends_on": []},
                {"phase": "PHASE_02_ASSET_INGESTION", "agent": "AssetIngestor", "mode": "sequential", "depends_on": ["PHASE_01_PROJECT_INTAKE"]},
                {
                    "phase": "PHASE_03_MEDIA_ANALYSIS",
                    "agent": "MediaAnalystAgent",
                    "mode": f"parallel(workers={min(4, max(1, asset_count))})",
                    "depends_on": ["PHASE_02_ASSET_INGESTION"],
                },
                {"phase": "PHASE_04_CREATIVE_PLANNING", "agent": "CreativeDirectorAgent", "mode": "sequential", "depends_on": ["PHASE_03_MEDIA_ANALYSIS"]},
                {"phase": "PHASE_05_EDIT_PLANNING", "agent": "EditingPlannerAgent", "mode": "sequential", "depends_on": ["PHASE_04_CREATIVE_PLANNING"]},
                {"phase": "PHASE_06_DRY_RUN", "agent": "ToolOperatorAgent", "mode": "sequential", "depends_on": ["PHASE_05_EDIT_PLANNING"]},
                {"phase": "PHASE_07_EDIT_EXECUTION", "agent": "ToolOperatorAgent", "mode": "sequential", "depends_on": ["PHASE_06_DRY_RUN"]},
                {"phase": "PHASE_08_TECHNICAL_QC", "agent": "QualityControllerAgent", "mode": "sequential", "depends_on": ["PHASE_07_EDIT_EXECUTION"]},
                {"phase": "PHASE_09_EDITORIAL_QC", "agent": "QualityControllerAgent", "mode": "sequential", "depends_on": ["PHASE_08_TECHNICAL_QC"]},
                {"phase": "PHASE_10_REVISION", "agent": "EditingPlannerAgent", "mode": "conditional_loop(max=3)", "depends_on": ["PHASE_08_TECHNICAL_QC", "PHASE_09_EDITORIAL_QC"]},
                {"phase": "PHASE_11_DELIVERY", "agent": "DeliveryAgent", "mode": "sequential", "depends_on": ["PHASE_09_EDITORIAL_QC"]},
            ],
        }

    def submit_project(
        self,
        request: dict[str, Any],
        *,
        interrupt_after_phase: str | None = None,
        interrupt_render_after_ms: int | None = None,
    ) -> dict[str, Any]:
        dag = self.build_execution_dag(request)
        try:
            result = self.runner.run_project(
                request,
                interrupt_after_phase=interrupt_after_phase,
                interrupt_render_after_ms=interrupt_render_after_ms,
            )
            return {
                "ok": True,
                "orchestration_dag": dag,
                "result": result,
            }
        except Exception as exc:
            pe = classify_exception(exc, default_phase="MASTER_ORCHESTRATOR")
            return {
                "ok": False,
                "orchestration_dag": dag,
                "error": pe.to_dict(),
            }

    def get_status(self, job_id: str) -> dict[str, Any]:
        return invoke_tool(
            "video_adapter_status",
            {"job_id": job_id},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )

    def recover_job(self, job_id: str, execute: bool = True) -> dict[str, Any]:
        return invoke_tool(
            "video_adapter_recover",
            {"job_id": job_id, "execute": execute},
            workspace_root=self.workspace_root,
            state_store=self.state_store,
        )

    def purge_job_outputs(self, job_id: str, *, human_confirmed: bool = False) -> dict[str, Any]:
        """Irreversible deletion guard (Phase 8 Security Requirement)."""
        if not human_confirmed:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"Irreversible operation blocked: purging job '{job_id}' outputs requires human_confirmed=True.",
                phase="SECURITY_CONFIRMATION",
            )
        target = resolve_in_workspace(f"data/pipeline_runs/{job_id}", self.workspace_root)
        if target.exists():
            shutil.rmtree(target)
        return {"purged": True, "job_id": job_id, "path": str(target)}


def main() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="Master Orchestrator CLI — Multi-Agent Video Production System")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_run = sub.add_parser("run", help="Submit and execute a video production request JSON")
    p_run.add_argument("request_file", help="Path to project request JSON file")
    p_run.add_argument("--interrupt-after", help="Optional phase name to pause after")

    p_stat = sub.add_parser("status", help="Query job status")
    p_stat.add_argument("job_id")

    p_rec = sub.add_parser("recover", help="Inspect checkpoints and resume an interrupted/failed job")
    p_rec.add_argument("job_id")
    p_rec.add_argument("--inspect-only", action="store_true")

    sub.add_parser("tools", help="List registered video adapter tools")

    args = ap.parse_args()
    orch = MasterOrchestrator()

    if args.cmd == "tools":
        print(json.dumps(sorted(TOOL_SPECS.keys()), ensure_ascii=False, indent=2))
        return

    if args.cmd == "run":
        req_path = resolve_in_workspace(args.request_file, ROOT_DIR)
        req = json.loads(req_path.read_text(encoding="utf-8-sig"))
        out = orch.submit_project(req, interrupt_after_phase=args.interrupt_after)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        sys.exit(0 if out["ok"] else 1)

    if args.cmd == "status":
        out = orch.get_status(args.job_id)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        sys.exit(0 if out["ok"] else 1)

    if args.cmd == "recover":
        out = orch.recover_job(args.job_id, execute=not args.inspect_only)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
