"""Tool Orchestration Layer — 6 Registered Video Adapter Tools (Phase 5).

Tools exposed with strict Input Schema, Output Schema, Error Envelope & Idempotency:
1. `video_adapter_probe`
2. `video_adapter_validate`
3. `video_adapter_render`
4. `video_adapter_qc`
5. `video_adapter_status`
6. `video_adapter_recover`
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
from pathlib import Path
from typing import Any, Callable

from pipeline.edl_validator import _validate_json_schema_node, validate_edl
from pipeline.errors import ErrorCode, PipelineError, classify_exception
from pipeline.ffmpeg_adapter import ROOT_DIR, build_and_render_edl, probe_media, resolve_in_workspace
from pipeline.qc_engine import run_editorial_qc, run_technical_qc
from pipeline.state_store import PHASES_ORDERED, StateStore

DEFAULT_DB_PATH = ROOT_DIR / "data" / "pipeline_state.db"


def _load_edl_arg(edl_or_path: dict[str, Any] | str, workspace_root: Path) -> dict[str, Any]:
    if isinstance(edl_or_path, dict):
        return edl_or_path
    if isinstance(edl_or_path, str):
        p = resolve_in_workspace(edl_or_path, workspace_root)
        if not p.exists():
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"EDL file not found: {p}",
                phase="TOOL_INPUT",
            )
        return json.loads(p.read_text(encoding="utf-8-sig"))
    raise PipelineError(
        code=ErrorCode.INPUT_ERROR,
        message="EDL input must be an EDL JSON object or workspace file path.",
        phase="TOOL_INPUT",
    )


# ---------------------------------------------------------------------------
# Tool Implementations
# ---------------------------------------------------------------------------

def video_adapter_probe(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
) -> dict[str, Any]:
    info = probe_media(
        params["path"],
        workspace_root=workspace_root,
        verify_decode=bool(params.get("verify_decode", False)),
    )
    if state_store and params.get("job_id"):
        state_store.log_event(
            params["job_id"],
            "ASSET_PROBE",
            f"Probed {info['path']} ({info['media_type']}, {info['duration_ms']}ms)",
            tool_name="video_adapter_probe",
        )
    return {"media": info}


def video_adapter_validate(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
) -> dict[str, Any]:
    edl = _load_edl_arg(params["edl"], workspace_root)
    report = validate_edl(
        edl,
        workspace_root=workspace_root,
        probe_assets=bool(params.get("probe_assets", True)),
    )
    edl["validation"] = {
        "validated": report["valid"],
        "validator_version": report["validator_version"],
        "validated_at": report["validated_at"],
        "checksum": report["checksum"],
        "errors": report["errors"],
        "warnings": report["warnings"],
    }
    if state_store and edl.get("project", {}).get("job_id"):
        jid = edl["project"]["job_id"]
        if state_store.get_job(jid):
            state_store.log_event(
                jid,
                "PHASE_05_EDIT_PLANNING",
                f"EDL validation valid={report['valid']} errors={len(report['errors'])} warnings={len(report['warnings'])}",
                level="INFO" if report["valid"] else "ERROR",
                tool_name="video_adapter_validate",
                error_code=None if report["valid"] else ErrorCode.VALIDATION_ERROR.value,
                details={"errors": report["errors"], "warnings": report["warnings"]},
            )
    return {"validation_report": report, "validated_edl": edl}


def video_adapter_render(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
    interrupt_event: threading.Event | None = None,
) -> dict[str, Any]:
    edl = _load_edl_arg(params["edl"], workspace_root)
    val_report = validate_edl(edl, workspace_root=workspace_root, probe_assets=True)
    if not val_report["valid"]:
        raise PipelineError(
            code=ErrorCode.VALIDATION_ERROR,
            message="Refusing to render invalid EDL: " + "; ".join(val_report["errors"][:5]),
            phase="PHASE_07_EDIT_EXECUTION",
            recoverable=True,
            details={"errors": val_report["errors"], "warnings": val_report["warnings"]},
        )

    dry_run = bool(params.get("dry_run", False))
    timeout_sec = float(params.get("timeout_sec", 600.0))
    interrupt_after_ms = params.get("interrupt_after_ms")

    # Idempotency optimization: skip duplicate render if identical validated EDL already rendered intact
    job_id = edl["project"]["job_id"]
    if not dry_run and not params.get("force_rerender", False) and state_store and state_store.get_job(job_id):
        cp = state_store.get_latest_checkpoint(job_id, "PHASE_07_EDIT_EXECUTION", status="COMPLETED")
        if cp and state_store.is_checkpoint_artifact_valid(cp):
            prev_checksum = cp["payload"].get("edl_checksum")
            if prev_checksum == val_report["checksum"]:
                return {
                    "render_result": {
                        **cp["payload"]["render_result"],
                        "reused_from_checkpoint": True,
                    }
                }

    res = build_and_render_edl(
        edl,
        workspace_root=workspace_root,
        timeout_sec=timeout_sec,
        dry_run=dry_run,
        interrupt_event=interrupt_event,
        interrupt_after_ms=int(interrupt_after_ms) if interrupt_after_ms is not None else None,
    )
    if state_store and state_store.get_job(job_id):
        state_store.log_event(
            job_id,
            "PHASE_06_DRY_RUN" if dry_run else "PHASE_07_EDIT_EXECUTION",
            f"Render {'dry-run' if dry_run else 'execution'} succeeded for {job_id}",
            tool_name="video_adapter_render",
        )
    return {"render_result": res, "edl_checksum": val_report["checksum"]}


def video_adapter_qc(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
) -> dict[str, Any]:
    output_path = params["output_path"]
    edl = _load_edl_arg(params["edl"], workspace_root) if params.get("edl") is not None else None
    mode = params.get("mode", "both")

    tech_report: dict[str, Any] | None = None
    edit_report: dict[str, Any] | None = None

    if mode in ("technical", "both"):
        tech_report = run_technical_qc(output_path, edl, workspace_root=workspace_root)
    if mode in ("editorial", "both"):
        if edl is None:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message="Editorial QC requires 'edl' parameter.",
                phase="PHASE_09_EDITORIAL_QC",
            )
        edit_report = run_editorial_qc(
            output_path,
            edl,
            technical_qc_report=tech_report,
            workspace_root=workspace_root,
        )

    overall_passed = True
    if tech_report is not None and not tech_report["passed"]:
        overall_passed = False
    if edit_report is not None and not edit_report["passed"]:
        overall_passed = False

    return {
        "passed": overall_passed,
        "mode": mode,
        "technical_qc": tech_report,
        "editorial_qc": edit_report,
    }


def video_adapter_status(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
) -> dict[str, Any]:
    store = state_store or StateStore(
        resolve_in_workspace(params.get("db_path", DEFAULT_DB_PATH), workspace_root)
    )
    job_id = params["job_id"]
    job = store.get_job(job_id)
    if not job:
        raise PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Unknown job_id: '{job_id}'",
            phase="STATUS_QUERY",
        )
    checkpoints = store.get_all_checkpoints(job_id)
    logs = store.get_logs(job_id, limit=25)
    return {
        "job_id": job["job_id"],
        "project_id": job["project_id"],
        "status": job["status"],
        "current_phase": job["current_phase"],
        "last_successful_phase": job["last_successful_phase"],
        "progress_pct": job["progress_pct"],
        "revision_count": job["revision_count"],
        "max_revisions": job["max_revisions"],
        "output_path": job["output_path"],
        "failure_reason": {
            "error_code": job["error_code"],
            "error_message": job["error_message"],
        }
        if job["error_code"]
        else None,
        "checkpoint_count": len(checkpoints),
        "completed_phases": [c["phase"] for c in checkpoints if c["status"] == "COMPLETED"],
        "recent_logs": logs,
    }


def video_adapter_recover(
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
) -> dict[str, Any]:
    store = state_store or StateStore(
        resolve_in_workspace(params.get("db_path", DEFAULT_DB_PATH), workspace_root)
    )
    job_id = params["job_id"]
    job = store.get_job(job_id)
    if not job:
        raise PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Cannot recover unknown job_id: '{job_id}'",
            phase="RECOVERY",
        )

    valid_completed: list[str] = []
    invalidated_phases: list[str] = []
    recovered_artifacts: dict[str, Any] = {}
    resume_phase: str | None = None

    # Walk ordered pipeline phases; stop at first incomplete or invalidated artifact
    main_flow = [p for p in PHASES_ORDERED if p != "PHASE_10_REVISION"]
    for phase in main_flow:
        cp = store.get_latest_checkpoint(job_id, phase, status="COMPLETED")
        if cp and store.is_checkpoint_artifact_valid(cp):
            valid_completed.append(phase)
            recovered_artifacts[phase] = {
                "artifact_path": cp["artifact_path"],
                "artifact_sha256": cp["artifact_sha256"],
                "payload": cp["payload"],
            }
        else:
            if cp is not None:
                invalidated_phases.append(phase)
            resume_phase = phase
            break

    already_complete = (resume_phase is None) and (job["status"] == "COMPLETED")
    execute_resume = bool(params.get("execute", False))
    execution_summary: dict[str, Any] | None = None

    if execute_resume and not already_complete:
        from pipeline.workflow_runner import WorkflowRunner

        runner = WorkflowRunner(workspace_root=workspace_root, state_store=store)
        execution_summary = runner.resume_job(job_id, start_from_phase=resume_phase)

    return {
        "job_id": job_id,
        "previous_status": job["status"],
        "last_valid_phase": valid_completed[-1] if valid_completed else None,
        "valid_completed_phases": valid_completed,
        "invalidated_phases": invalidated_phases,
        "resume_from_phase": resume_phase,
        "already_complete": already_complete,
        "recovered_artifacts": recovered_artifacts,
        "resumed_execution": execution_summary,
    }


# ---------------------------------------------------------------------------
# Formal Tool Schemas & Registry
# ---------------------------------------------------------------------------

TOOL_SPECS: dict[str, dict[str, Any]] = {
    "video_adapter_probe": {
        "description": "Probe media file metadata (duration, resolution, FPS, video/audio codecs, streams) into structured JSON.",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["path"],
            "properties": {
                "path": {"type": "string", "minLength": 1},
                "verify_decode": {"type": "boolean"},
                "job_id": {"type": "string"},
            },
        },
        "handler": video_adapter_probe,
    },
    "video_adapter_validate": {
        "description": "Validate EDL 1.0 JSON against schema, asset existence, millisecond timecodes, timeline order, and output specs.",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["edl"],
            "properties": {
                "edl": {},
                "probe_assets": {"type": "boolean"},
            },
        },
        "handler": video_adapter_validate,
    },
    "video_adapter_render": {
        "description": "Render a validated video-production-edl/1.0 JSON via safe FFmpeg subprocess execution (concat, audio mix, BGM, fades, SRT subtitles, atomic MP4 output).",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["edl"],
            "properties": {
                "edl": {},
                "dry_run": {"type": "boolean"},
                "timeout_sec": {"type": "number", "exclusiveMinimum": 0},
                "force_rerender": {"type": "boolean"},
                "interrupt_after_ms": {"type": "integer", "minimum": 1},
            },
        },
        "handler": video_adapter_render,
    },
    "video_adapter_qc": {
        "description": "Run separated Technical QC (FFprobe/PyAV stream & PCM verification) and/or Editorial QC (pacing, hook, frame luma, SRT readability, audio balance).",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["output_path"],
            "properties": {
                "output_path": {"type": "string", "minLength": 1},
                "edl": {},
                "mode": {"type": "string", "enum": ["technical", "editorial", "both"]},
            },
        },
        "handler": video_adapter_qc,
    },
    "video_adapter_status": {
        "description": "Query SQLite job state, current/last successful phase, progress %, failure reason, and output artifacts.",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["job_id"],
            "properties": {
                "job_id": {"type": "string", "minLength": 1},
                "db_path": {"type": "string"},
            },
        },
        "handler": video_adapter_status,
    },
    "video_adapter_recover": {
        "description": "Inspect SQLite checkpoints, verify SHA-256 artifact integrity, determine exact resume phase, and optionally resume execution without repeating completed phases.",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["job_id"],
            "properties": {
                "job_id": {"type": "string", "minLength": 1},
                "execute": {"type": "boolean"},
                "db_path": {"type": "string"},
            },
        },
        "handler": video_adapter_recover,
    },
}


def invoke_tool(
    tool_name: str,
    params: dict[str, Any],
    *,
    workspace_root: Path = ROOT_DIR,
    state_store: StateStore | None = None,
    interrupt_event: threading.Event | None = None,
) -> dict[str, Any]:
    """Registered tool invocation gateway. Never allows hallucinated tool names or unvalidated inputs."""
    if tool_name not in TOOL_SPECS:
        err = PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Unregistered tool '{tool_name}'. Allowed tools: {sorted(TOOL_SPECS.keys())}",
            phase="TOOL_DISPATCH",
        )
        return {"ok": False, "tool": tool_name, "error": err.to_dict(), "data": None}

    spec = TOOL_SPECS[tool_name]
    schema_errors: list[str] = []
    _validate_json_schema_node(params, spec["input_schema"], "$", schema_errors)
    if schema_errors:
        err = PipelineError(
            code=ErrorCode.INPUT_ERROR,
            message=f"Invalid parameters for '{tool_name}': {'; '.join(schema_errors)}",
            phase="TOOL_DISPATCH",
            details={"schema_errors": schema_errors},
        )
        return {"ok": False, "tool": tool_name, "error": err.to_dict(), "data": None}

    handler: Callable[..., dict[str, Any]] = spec["handler"]
    try:
        kwargs: dict[str, Any] = {"workspace_root": workspace_root, "state_store": state_store}
        if tool_name == "video_adapter_render":
            kwargs["interrupt_event"] = interrupt_event
        result = handler(params, **kwargs)
        return {"ok": True, "tool": tool_name, "error": None, "data": result}
    except Exception as exc:
        pe = classify_exception(exc, default_phase=f"TOOL:{tool_name}")
        return {"ok": False, "tool": tool_name, "error": pe.to_dict(), "data": None}


def main() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="Video Adapter Tool Orchestration CLI")
    ap.add_argument("tool", choices=[*sorted(TOOL_SPECS.keys()), "list"])
    ap.add_argument("--json", default="{}", help="JSON payload string")
    ap.add_argument("--json-file", help="Path to JSON payload file")
    args = ap.parse_args()

    if args.tool == "list":
        catalog = {
            k: {"description": v["description"], "input_schema": v["input_schema"]}
            for k, v in TOOL_SPECS.items()
        }
        print(json.dumps(catalog, ensure_ascii=False, indent=2))
        return

    payload = (
        json.loads(Path(args.json_file).read_text(encoding="utf-8-sig"))
        if args.json_file
        else json.loads(args.json)
    )
    out = invoke_tool(args.tool, payload)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
