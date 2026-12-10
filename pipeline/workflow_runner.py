"""11-Phase Automated Video Production Workflow Runner (Phases 6, 7, 8).

Implements:
- PHASE_01_PROJECT_INTAKE
- PHASE_02_ASSET_INGESTION
- PHASE_03_MEDIA_ANALYSIS (parallelized across assets)
- PHASE_04_CREATIVE_PLANNING
- PHASE_05_EDIT_PLANNING (+ EDL 1.0 schema & semantic validation)
- PHASE_06_DRY_RUN
- PHASE_07_EDIT_EXECUTION
- PHASE_08_TECHNICAL_QC
- PHASE_09_EDITORIAL_QC
- PHASE_10_REVISION (bounded auto-repair loop, max_revisions=3)
- PHASE_11_DELIVERY
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable

from pipeline.agents import (
    CreativeDirectorAgent,
    DeliveryAgent,
    EditingPlannerAgent,
    MediaAnalystAgent,
    ProducerAgent,
    QualityControllerAgent,
    ToolOperatorAgent,
)
from pipeline.errors import ErrorCode, PipelineError, RecoveryAction, classify_exception
from pipeline.ffmpeg_adapter import ROOT_DIR, resolve_in_workspace
from pipeline.state_store import PHASE_PROGRESS_PCT, StateStore
from pipeline.video_adapter_tools import DEFAULT_DB_PATH, invoke_tool


class WorkflowRunner:
    def __init__(
        self,
        *,
        workspace_root: Path = ROOT_DIR,
        state_store: StateStore | None = None,
        max_transient_retries: int = 2,
        retry_backoff_sec: float = 0.25,
    ) -> None:
        self.workspace_root = Path(workspace_root).resolve()
        self.state_store = state_store or StateStore(DEFAULT_DB_PATH)
        self.max_transient_retries = max_transient_retries
        self.retry_backoff_sec = retry_backoff_sec

        self.producer = ProducerAgent()
        self.analyst = MediaAnalystAgent(workspace_root=self.workspace_root, state_store=self.state_store)
        self.creative = CreativeDirectorAgent()
        self.planner = EditingPlannerAgent()
        self.operator = ToolOperatorAgent(workspace_root=self.workspace_root, state_store=self.state_store)
        self.qc = QualityControllerAgent(workspace_root=self.workspace_root, state_store=self.state_store)
        self.delivery = DeliveryAgent(workspace_root=self.workspace_root)

    def run_project(
        self,
        request: dict[str, Any],
        *,
        interrupt_after_phase: str | None = None,
        interrupt_render_after_ms: int | None = None,
    ) -> dict[str, Any]:
        project_id = str(request.get("project_id") or "").strip()
        job_id = str(request.get("job_id") or "").strip()
        if not project_id or not job_id:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message="Both 'project_id' and 'job_id' are required.",
                phase="PHASE_01_PROJECT_INTAKE",
            )

        max_revs = int(request.get("max_revisions", 3))
        job = self.state_store.create_or_get_job(
            project_id=project_id,
            job_id=job_id,
            request_payload=request,
            idempotency_key=request.get("idempotency_key"),
            max_revisions=max_revs,
        )
        if job["status"] == "COMPLETED" and not request.get("force_rerun", False):
            cp11 = self.state_store.get_latest_checkpoint(job_id, "PHASE_11_DELIVERY", status="COMPLETED")
            if cp11 and self.state_store.is_checkpoint_artifact_valid(cp11):
                return {
                    "job_id": job_id,
                    "project_id": project_id,
                    "status": "COMPLETED",
                    "reused_completed_job": True,
                    "delivery": cp11["payload"],
                }

        return self._execute_pipeline(
            job_id=job_id,
            request=request,
            start_from_phase=None,
            interrupt_after_phase=interrupt_after_phase,
            interrupt_render_after_ms=interrupt_render_after_ms,
        )

    def resume_job(self, job_id: str, start_from_phase: str | None = None) -> dict[str, Any]:
        job = self.state_store.get_job(job_id)
        if not job:
            raise PipelineError(
                code=ErrorCode.INPUT_ERROR,
                message=f"Job '{job_id}' does not exist in state database.",
                phase="RECOVERY",
            )
        request = json.loads(job["request_json"])
        return self._execute_pipeline(
            job_id=job_id,
            request=request,
            start_from_phase=start_from_phase,
            interrupt_after_phase=None,
            interrupt_render_after_ms=None,
        )

    def _run_phase_with_retry(
        self,
        job_id: str,
        phase: str,
        agent_name: str,
        fn: Callable[[], tuple[dict[str, Any], Path | None]],
        *,
        skip_if_valid_checkpoint: bool = True,
    ) -> dict[str, Any]:
        if skip_if_valid_checkpoint:
            existing = self.state_store.get_latest_checkpoint(job_id, phase, status="COMPLETED")
            if existing and self.state_store.is_checkpoint_artifact_valid(existing):
                self.state_store.log_event(
                    job_id,
                    phase,
                    f"Skipped {phase} (restored valid checkpoint #{existing['attempt']})",
                    agent_name=agent_name,
                )
                return existing["payload"]

        self.state_store.verify_phase_dependency(job_id, phase)
        self.state_store.update_job_state(job_id, status="RUNNING", current_phase=phase)
        self.state_store.log_event(job_id, phase, f"Starting {phase}", agent_name=agent_name)

        attempts = 0
        while True:
            attempts += 1
            t0 = time.monotonic()
            try:
                payload, artifact = fn()
                dur_ms = int((time.monotonic() - t0) * 1000)
                self.state_store.save_checkpoint(
                    job_id=job_id,
                    phase=phase,
                    status="COMPLETED",
                    payload=payload,
                    artifact_path=artifact,
                    duration_ms=dur_ms,
                )
                self.state_store.log_event(
                    job_id,
                    phase,
                    f"Completed {phase} in {dur_ms}ms",
                    agent_name=agent_name,
                )
                return payload
            except Exception as exc:
                pe = classify_exception(exc, default_phase=phase)
                dur_ms = int((time.monotonic() - t0) * 1000)
                self.state_store.save_checkpoint(
                    job_id=job_id,
                    phase=phase,
                    status="FAILED",
                    payload={"error": pe.to_dict()},
                    artifact_path=None,
                    duration_ms=dur_ms,
                )
                self.state_store.log_event(
                    job_id,
                    phase,
                    f"{phase} error (attempt {attempts}): {pe.message}",
                    level="ERROR",
                    agent_name=agent_name,
                    error_code=pe.code.value,
                    details=pe.details,
                )
                if (
                    pe.recoverable
                    and pe.recovery_action == RecoveryAction.RETRY_TRANSIENT
                    and attempts <= self.max_transient_retries
                    and "interrupted" not in pe.message.lower()
                ):
                    time.sleep(self.retry_backoff_sec * attempts)
                    continue
                raise pe

    def _execute_pipeline(
        self,
        *,
        job_id: str,
        request: dict[str, Any],
        start_from_phase: str | None,
        interrupt_after_phase: str | None,
        interrupt_render_after_ms: int | None,
    ) -> dict[str, Any]:
        # Store all internal working artifacts, EDLs, QC JSONs & version logs under data/pipeline_runs/
        # so output/ stays 100% clean with only daily user-facing folders (output/YYYY-MM-DD/...).
        run_dir = resolve_in_workspace(f"data/pipeline_runs/{job_id}", self.workspace_root)
        run_dir.mkdir(parents=True, exist_ok=True)

        try:
            # PHASE 01: PROJECT_INTAKE
            def _p01() -> tuple[dict[str, Any], Path | None]:
                brief = self.producer.run(request)
                p = run_dir / "01_project_brief.json"
                p.write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")
                return brief, p

            brief = self._run_phase_with_retry(job_id, "PHASE_01_PROJECT_INTAKE", self.producer.name, _p01)
            if interrupt_after_phase == "PHASE_01_PROJECT_INTAKE":
                return self._pause_job(job_id, "PHASE_01_PROJECT_INTAKE")

            # PHASE 02: ASSET_INGESTION
            def _p02() -> tuple[dict[str, Any], Path | None]:
                manifest: list[dict[str, Any]] = []
                for idx, raw_a in enumerate(request["assets"], start=1):
                    if isinstance(raw_a, str):
                        aid = f"asset_{idx:02d}"
                        apath = raw_a
                        extra: dict[str, Any] = {}
                    elif isinstance(raw_a, dict):
                        aid = str(raw_a.get("asset_id") or f"asset_{idx:02d}")
                        apath = str(raw_a.get("path") or "")
                        extra = {k: v for k, v in raw_a.items() if k not in ("asset_id", "path")}
                    else:
                        raise PipelineError(
                            code=ErrorCode.INPUT_ERROR,
                            message=f"Invalid asset entry at index {idx - 1}.",
                            phase="PHASE_02_ASSET_INGESTION",
                        )
                    resolved = resolve_in_workspace(apath, self.workspace_root)
                    if not resolved.exists():
                        raise PipelineError(
                            code=ErrorCode.ASSET_ERROR,
                            message=f"Ingested asset '{aid}' does not exist: {apath}",
                            phase="PHASE_02_ASSET_INGESTION",
                            details={"asset_id": aid, "path": apath},
                        )
                    manifest.append({"asset_id": aid, "path": apath, **extra})

                if brief.get("bgm_path"):
                    bgm_rp = resolve_in_workspace(brief["bgm_path"], self.workspace_root)
                    if not bgm_rp.exists():
                        raise PipelineError(
                            code=ErrorCode.ASSET_ERROR,
                            message=f"Requested bgm_path does not exist: {brief['bgm_path']}",
                            phase="PHASE_02_ASSET_INGESTION",
                        )
                    if not any(m["path"] == brief["bgm_path"] for m in manifest):
                        manifest.append({"asset_id": "asset_bgm", "path": brief["bgm_path"], "role": "bgm"})

                out_obj = {"job_id": job_id, "asset_count": len(manifest), "assets": manifest}
                p = run_dir / "02_asset_manifest.json"
                p.write_text(json.dumps(out_obj, ensure_ascii=False, indent=2), encoding="utf-8")
                return out_obj, p

            ingested = self._run_phase_with_retry(job_id, "PHASE_02_ASSET_INGESTION", "AssetIngestor", _p02)
            if interrupt_after_phase == "PHASE_02_ASSET_INGESTION":
                return self._pause_job(job_id, "PHASE_02_ASSET_INGESTION")

            # PHASE 03: MEDIA_ANALYSIS (Parallelized!)
            def _p03() -> tuple[dict[str, Any], Path | None]:
                analysis = self.analyst.analyze_assets(
                    ingested["assets"], enable_asr=bool(brief.get("enable_asr", False))
                )
                p = run_dir / "03_media_analysis.json"
                p.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
                return analysis, p

            media_analysis = self._run_phase_with_retry(
                job_id, "PHASE_03_MEDIA_ANALYSIS", self.analyst.name, _p03
            )
            if interrupt_after_phase == "PHASE_03_MEDIA_ANALYSIS":
                return self._pause_job(job_id, "PHASE_03_MEDIA_ANALYSIS")

            # PHASE 04: CREATIVE_PLANNING
            def _p04() -> tuple[dict[str, Any], Path | None]:
                cplan = self.creative.create_plan(brief, media_analysis)
                p = run_dir / "04_creative_plan.json"
                p.write_text(json.dumps(cplan, ensure_ascii=False, indent=2), encoding="utf-8")
                return cplan, p

            creative_plan = self._run_phase_with_retry(
                job_id, "PHASE_04_CREATIVE_PLANNING", self.creative.name, _p04
            )
            if interrupt_after_phase == "PHASE_04_CREATIVE_PLANNING":
                return self._pause_job(job_id, "PHASE_04_CREATIVE_PLANNING")

            # Revision-capable Execution Loop (Phases 05 -> 09, with Phase 10 auto-repair up to max_revisions)
            job_row = self.state_store.get_job(job_id) or {}
            rev_count = int(job_row.get("revision_count", 0))
            max_revisions = int(job_row.get("max_revisions", 3))
            override_edl: dict[str, Any] | None = request.get("initial_edl")
            force_fresh_cycle = False

            while True:
                # PHASE 05: EDIT_PLANNING + EDL Validation
                def _p05() -> tuple[dict[str, Any], Path | None]:
                    candidate_edl = (
                        override_edl
                        if override_edl is not None
                        else self.planner.build_edl(brief, media_analysis, creative_plan, run_dir)
                    )
                    val_env = invoke_tool(
                        "video_adapter_validate",
                        {"edl": candidate_edl, "probe_assets": True},
                        workspace_root=self.workspace_root,
                        state_store=self.state_store,
                    )
                    if not val_env["ok"]:
                        raise PipelineError(
                            code=ErrorCode.VALIDATION_ERROR,
                            message=val_env["error"]["message"],
                            phase="PHASE_05_EDIT_PLANNING",
                        )
                    vrep = val_env["data"]["validation_report"]
                    validated_edl = val_env["data"]["validated_edl"]
                    if not vrep["valid"]:
                        raise PipelineError(
                            code=ErrorCode.VALIDATION_ERROR,
                            message="EDL failed validation: " + "; ".join(vrep["errors"]),
                            phase="PHASE_05_EDIT_PLANNING",
                            recoverable=False,
                            details=vrep,
                        )
                    p = run_dir / f"05_edl_r{rev_count}.json"
                    p.write_text(json.dumps(validated_edl, ensure_ascii=False, indent=2), encoding="utf-8")
                    return {"edl": validated_edl, "validation_report": vrep}, p

                p05_out = self._run_phase_with_retry(
                    job_id,
                    "PHASE_05_EDIT_PLANNING",
                    self.planner.name,
                    _p05,
                    skip_if_valid_checkpoint=not force_fresh_cycle,
                )
                edl = p05_out["edl"]
                if interrupt_after_phase == "PHASE_05_EDIT_PLANNING":
                    return self._pause_job(job_id, "PHASE_05_EDIT_PLANNING")

                # PHASE 06: DRY_RUN
                def _p06() -> tuple[dict[str, Any], Path | None]:
                    dry = self.operator.dry_run(edl)
                    p = run_dir / f"06_dry_run_r{rev_count}.json"
                    p.write_text(json.dumps(dry, ensure_ascii=False, indent=2), encoding="utf-8")
                    return dry, p

                self._run_phase_with_retry(
                    job_id,
                    "PHASE_06_DRY_RUN",
                    self.operator.name,
                    _p06,
                    skip_if_valid_checkpoint=not force_fresh_cycle,
                )
                if interrupt_after_phase == "PHASE_06_DRY_RUN":
                    return self._pause_job(job_id, "PHASE_06_DRY_RUN")

                # PHASE 07: EDIT_EXECUTION
                def _p07() -> tuple[dict[str, Any], Path | None]:
                    rendered = self.operator.execute_render(
                        edl,
                        force_rerender=force_fresh_cycle,
                        interrupt_after_ms=interrupt_render_after_ms,
                    )
                    out_mp4 = Path(rendered["render_result"]["output_path"])
                    return rendered, out_mp4

                p07_out = self._run_phase_with_retry(
                    job_id,
                    "PHASE_07_EDIT_EXECUTION",
                    self.operator.name,
                    _p07,
                    skip_if_valid_checkpoint=not force_fresh_cycle,
                )
                render_result = p07_out["render_result"]
                self.state_store.update_job_state(job_id, output_path=render_result["output_path"])
                if interrupt_after_phase == "PHASE_07_EDIT_EXECUTION":
                    return self._pause_job(job_id, "PHASE_07_EDIT_EXECUTION")

                # PHASE 08 & PHASE 09: TECHNICAL_QC & EDITORIAL_QC (with Phase 10 Revision Routing)
                try:
                    def _p08() -> tuple[dict[str, Any], Path | None]:
                        tqc = self.qc.run_technical(render_result["output_path"], edl)
                        p = run_dir / f"08_technical_qc_r{rev_count}.json"
                        p.write_text(json.dumps(tqc, ensure_ascii=False, indent=2), encoding="utf-8")
                        return tqc, p

                    tech_qc = self._run_phase_with_retry(
                        job_id,
                        "PHASE_08_TECHNICAL_QC",
                        self.qc.name,
                        _p08,
                        skip_if_valid_checkpoint=not force_fresh_cycle,
                    )
                    if interrupt_after_phase == "PHASE_08_TECHNICAL_QC":
                        return self._pause_job(job_id, "PHASE_08_TECHNICAL_QC")

                    def _p09() -> tuple[dict[str, Any], Path | None]:
                        eqc = self.qc.run_editorial(render_result["output_path"], edl, tech_qc)
                        p = run_dir / f"09_editorial_qc_r{rev_count}.json"
                        p.write_text(json.dumps(eqc, ensure_ascii=False, indent=2), encoding="utf-8")
                        return eqc, p

                    edit_qc = self._run_phase_with_retry(
                        job_id,
                        "PHASE_09_EDITORIAL_QC",
                        self.qc.name,
                        _p09,
                        skip_if_valid_checkpoint=not force_fresh_cycle,
                    )
                    break  # Both Technical QC & Editorial QC PASSED!
                except PipelineError as qc_err:
                    directives = qc_err.details.get("revision_directives") or []
                    if (
                        qc_err.code in (ErrorCode.TECHNICAL_QC_ERROR, ErrorCode.EDITORIAL_QC_ERROR)
                        and qc_err.recoverable
                        and directives
                        and rev_count < max_revisions
                    ):
                        rev_count += 1
                        self.state_store.update_job_state(job_id, revision_count=rev_count)

                        def _p10() -> tuple[dict[str, Any], Path | None]:
                            revised_edl = self.planner.apply_revisions(edl, directives)
                            rev_payload = {
                                "revision_round": rev_count,
                                "trigger_error": qc_err.to_dict(),
                                "applied_directives": directives,
                                "revised_edl": revised_edl,
                            }
                            p = run_dir / f"10_revision_r{rev_count}.json"
                            p.write_text(json.dumps(rev_payload, ensure_ascii=False, indent=2), encoding="utf-8")
                            return rev_payload, p

                        rev_out = self._run_phase_with_retry(
                            job_id,
                            "PHASE_10_REVISION",
                            self.planner.name,
                            _p10,
                            skip_if_valid_checkpoint=False,
                        )
                        override_edl = rev_out["revised_edl"]
                        force_fresh_cycle = True
                        continue
                    raise

            # PHASE 11: DELIVERY
            def _p11() -> tuple[dict[str, Any], Path | None]:
                manifest = self.delivery.package_delivery(
                    brief=brief,
                    edl=edl,
                    render_result=render_result,
                    technical_qc=tech_qc,
                    editorial_qc=edit_qc,
                    revision_count=rev_count,
                    delivery_dir=run_dir / "delivery",
                )
                return manifest, Path(manifest["manifest_path"])

            delivery_manifest = self._run_phase_with_retry(
                job_id,
                "PHASE_11_DELIVERY",
                self.delivery.name,
                _p11,
                skip_if_valid_checkpoint=not force_fresh_cycle,
            )

            self.state_store.update_job_state(
                job_id,
                status="COMPLETED",
                current_phase="PHASE_11_DELIVERY",
                last_successful_phase="PHASE_11_DELIVERY",
                progress_pct=100.0,
                output_path=delivery_manifest["output_mp4"],
                error_code=None,
                error_message=None,
            )
            return {
                "job_id": job_id,
                "project_id": brief["project_id"],
                "status": "COMPLETED",
                "revision_count": rev_count,
                "delivery": delivery_manifest,
            }

        except Exception as exc:
            pe = classify_exception(exc, default_phase="WORKFLOW")
            self.state_store.update_job_state(
                job_id,
                status="FAILED",
                error_code=pe.code.value,
                error_message=pe.message,
            )
            raise pe

    def _pause_job(self, job_id: str, completed_phase: str) -> dict[str, Any]:
        self.state_store.update_job_state(
            job_id,
            status="PAUSED",
            current_phase=completed_phase,
            progress_pct=PHASE_PROGRESS_PCT.get(completed_phase, 0.0),
        )
        self.state_store.log_event(
            job_id, completed_phase, f"Paused after {completed_phase} per interrupt request."
        )
        return {
            "job_id": job_id,
            "status": "PAUSED",
            "last_successful_phase": completed_phase,
        }
