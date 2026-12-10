"""SQLite State Machine, Checkpoint, Idempotency & Audit Log Store (Phases 6–8).

Guarantees:
- Thread-safe and multi-process-safe SQLite WAL persistence (`busy_timeout = 15000`).
- Unique `project_id` + `job_id` + optional `idempotency_key` to prevent duplicate job creation.
- Strict 11-phase dependency enforcement.
- Artifact SHA-256 verification before allowing checkpoint recovery.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pipeline.errors import ErrorCode, PipelineError

PHASES_ORDERED: tuple[str, ...] = (
    "PHASE_01_PROJECT_INTAKE",
    "PHASE_02_ASSET_INGESTION",
    "PHASE_03_MEDIA_ANALYSIS",
    "PHASE_04_CREATIVE_PLANNING",
    "PHASE_05_EDIT_PLANNING",
    "PHASE_06_DRY_RUN",
    "PHASE_07_EDIT_EXECUTION",
    "PHASE_08_TECHNICAL_QC",
    "PHASE_09_EDITORIAL_QC",
    "PHASE_10_REVISION",
    "PHASE_11_DELIVERY",
)

# Prerequisite phase required to be COMPLETED before entering key phase
PHASE_DEPENDENCIES: dict[str, str | None] = {
    "PHASE_01_PROJECT_INTAKE": None,
    "PHASE_02_ASSET_INGESTION": "PHASE_01_PROJECT_INTAKE",
    "PHASE_03_MEDIA_ANALYSIS": "PHASE_02_ASSET_INGESTION",
    "PHASE_04_CREATIVE_PLANNING": "PHASE_03_MEDIA_ANALYSIS",
    "PHASE_05_EDIT_PLANNING": "PHASE_04_CREATIVE_PLANNING",
    "PHASE_06_DRY_RUN": "PHASE_05_EDIT_PLANNING",
    "PHASE_07_EDIT_EXECUTION": "PHASE_06_DRY_RUN",
    "PHASE_08_TECHNICAL_QC": "PHASE_07_EDIT_EXECUTION",
    "PHASE_09_EDITORIAL_QC": "PHASE_08_TECHNICAL_QC",
    "PHASE_10_REVISION": "PHASE_07_EDIT_EXECUTION",
    "PHASE_11_DELIVERY": "PHASE_09_EDITORIAL_QC",
}

PHASE_PROGRESS_PCT: dict[str, float] = {
    "PHASE_01_PROJECT_INTAKE": 8.0,
    "PHASE_02_ASSET_INGESTION": 16.0,
    "PHASE_03_MEDIA_ANALYSIS": 28.0,
    "PHASE_04_CREATIVE_PLANNING": 40.0,
    "PHASE_05_EDIT_PLANNING": 52.0,
    "PHASE_06_DRY_RUN": 60.0,
    "PHASE_07_EDIT_EXECUTION": 78.0,
    "PHASE_08_TECHNICAL_QC": 86.0,
    "PHASE_09_EDITORIAL_QC": 93.0,
    "PHASE_10_REVISION": 70.0,
    "PHASE_11_DELIVERY": 100.0,
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


class StateStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=20.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA busy_timeout=15000;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def _init_db(self) -> None:
        with self._lock, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    project_id TEXT NOT NULL,
                    idempotency_key TEXT UNIQUE,
                    status TEXT NOT NULL,
                    current_phase TEXT,
                    last_successful_phase TEXT,
                    progress_pct REAL NOT NULL DEFAULT 0.0,
                    revision_count INTEGER NOT NULL DEFAULT 0,
                    max_revisions INTEGER NOT NULL DEFAULT 3,
                    output_path TEXT,
                    error_code TEXT,
                    error_message TEXT,
                    request_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS checkpoints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    phase TEXT NOT NULL,
                    status TEXT NOT NULL,
                    artifact_path TEXT,
                    artifact_sha256 TEXT,
                    payload_json TEXT NOT NULL,
                    attempt INTEGER NOT NULL DEFAULT 1,
                    duration_ms INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    UNIQUE(job_id, phase, attempt),
                    FOREIGN KEY(job_id) REFERENCES jobs(job_id)
                );

                CREATE TABLE IF NOT EXISTS event_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    phase TEXT NOT NULL,
                    agent_name TEXT,
                    tool_name TEXT,
                    level TEXT NOT NULL,
                    error_code TEXT,
                    message TEXT NOT NULL,
                    details_json TEXT,
                    created_at TEXT NOT NULL
                );
                """
            )

    def create_or_get_job(
        self,
        project_id: str,
        job_id: str,
        request_payload: dict[str, Any],
        idempotency_key: str | None = None,
        max_revisions: int = 3,
    ) -> dict[str, Any]:
        now = utc_now_iso()
        req_str = json.dumps(request_payload, ensure_ascii=False, sort_keys=True)
        idem = idempotency_key or hashlib.sha256(f"{project_id}:{job_id}:{req_str}".encode("utf-8")).hexdigest()
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM jobs WHERE job_id = ? OR idempotency_key = ?",
                (job_id, idem),
            ).fetchone()
            if row:
                return dict(row)
            conn.execute(
                """
                INSERT INTO jobs (
                    job_id, project_id, idempotency_key, status, current_phase,
                    last_successful_phase, progress_pct, revision_count, max_revisions,
                    request_json, created_at, updated_at
                ) VALUES (?, ?, ?, 'PENDING', NULL, NULL, 0.0, 0, ?, ?, ?, ?)
                """,
                (job_id, project_id, idem, max_revisions, req_str, now, now),
            )
            return dict(conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone())

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._lock, self._connect() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
            return dict(row) if row else None

    def list_jobs(self, project_id: str | None = None) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            if project_id:
                rows = conn.execute(
                    "SELECT * FROM jobs WHERE project_id = ? ORDER BY created_at DESC",
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
            return [dict(r) for r in rows]

    def verify_phase_dependency(self, job_id: str, target_phase: str) -> None:
        req_phase = PHASE_DEPENDENCIES.get(target_phase)
        if not req_phase:
            return
        cp = self.get_latest_checkpoint(job_id, req_phase, status="COMPLETED")
        if not cp:
            raise PipelineError(
                code=ErrorCode.VALIDATION_ERROR,
                message=f"Cannot enter {target_phase}: prerequisite {req_phase} has not completed.",
                phase=target_phase,
                recoverable=False,
                details={"job_id": job_id, "required_phase": req_phase},
            )

    def update_job_state(
        self,
        job_id: str,
        *,
        status: str | None = None,
        current_phase: str | None = None,
        last_successful_phase: str | None = None,
        progress_pct: float | None = None,
        revision_count: int | None = None,
        output_path: str | None = None,
        error_code: str | None = "__KEEP__",
        error_message: str | None = "__KEEP__",
    ) -> None:
        fields: list[str] = ["updated_at = ?"]
        vals: list[Any] = [utc_now_iso()]
        if status is not None:
            fields.append("status = ?")
            vals.append(status)
        if current_phase is not None:
            fields.append("current_phase = ?")
            vals.append(current_phase)
        if last_successful_phase is not None:
            fields.append("last_successful_phase = ?")
            vals.append(last_successful_phase)
        if progress_pct is not None:
            fields.append("progress_pct = ?")
            vals.append(progress_pct)
        if revision_count is not None:
            fields.append("revision_count = ?")
            vals.append(revision_count)
        if output_path is not None:
            fields.append("output_path = ?")
            vals.append(output_path)
        if error_code != "__KEEP__":
            fields.append("error_code = ?")
            vals.append(error_code)
        if error_message != "__KEEP__":
            fields.append("error_message = ?")
            vals.append(error_message)
        vals.append(job_id)
        with self._lock, self._connect() as conn:
            conn.execute(f"UPDATE jobs SET {', '.join(fields)} WHERE job_id = ?", vals)

    def save_checkpoint(
        self,
        job_id: str,
        phase: str,
        status: str,
        payload: dict[str, Any],
        artifact_path: Path | None = None,
        duration_ms: int = 0,
    ) -> dict[str, Any]:
        art_str = str(artifact_path.resolve()) if artifact_path else None
        art_hash = sha256_file(artifact_path) if (artifact_path and artifact_path.exists() and artifact_path.is_file()) else None
        now = utc_now_iso()
        payload_str = json.dumps(payload, ensure_ascii=False)
        with self._lock, self._connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(MAX(attempt), 0) AS max_att FROM checkpoints WHERE job_id = ? AND phase = ?",
                (job_id, phase),
            ).fetchone()
            attempt = int(row["max_att"]) + 1
            conn.execute(
                """
                INSERT INTO checkpoints (
                    job_id, phase, status, artifact_path, artifact_sha256,
                    payload_json, attempt, duration_ms, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (job_id, phase, status, art_str, art_hash, payload_str, attempt, duration_ms, now),
            )
            if status == "COMPLETED":
                pct = PHASE_PROGRESS_PCT.get(phase, 0.0)
                conn.execute(
                    """
                    UPDATE jobs
                    SET last_successful_phase = ?, progress_pct = MAX(progress_pct, ?),
                        error_code = NULL, error_message = NULL, updated_at = ?
                    WHERE job_id = ?
                    """,
                    (phase, pct, now, job_id),
                )
            return {
                "job_id": job_id,
                "phase": phase,
                "status": status,
                "attempt": attempt,
                "artifact_path": art_str,
                "artifact_sha256": art_hash,
                "created_at": now,
            }

    def get_latest_checkpoint(
        self, job_id: str, phase: str, status: str | None = "COMPLETED"
    ) -> dict[str, Any] | None:
        with self._lock, self._connect() as conn:
            if status:
                row = conn.execute(
                    """
                    SELECT * FROM checkpoints
                    WHERE job_id = ? AND phase = ? AND status = ?
                    ORDER BY attempt DESC LIMIT 1
                    """,
                    (job_id, phase, status),
                ).fetchone()
            else:
                row = conn.execute(
                    """
                    SELECT * FROM checkpoints
                    WHERE job_id = ? AND phase = ?
                    ORDER BY attempt DESC LIMIT 1
                    """,
                    (job_id, phase),
                ).fetchone()
            if not row:
                return None
            d = dict(row)
            d["payload"] = json.loads(d["payload_json"])
            return d

    def get_all_checkpoints(self, job_id: str) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM checkpoints WHERE job_id = ? ORDER BY id ASC",
                (job_id,),
            ).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                d["payload"] = json.loads(d["payload_json"])
                out.append(d)
            return out

    def is_checkpoint_artifact_valid(self, checkpoint: dict[str, Any]) -> bool:
        if checkpoint.get("status") != "COMPLETED":
            return False
        art = checkpoint.get("artifact_path")
        expected_hash = checkpoint.get("artifact_sha256")
        if art:
            p = Path(art)
            if not p.exists() or not p.is_file() or p.stat().st_size == 0:
                return False
            if expected_hash and sha256_file(p) != expected_hash:
                return False
        return True

    def log_event(
        self,
        job_id: str,
        phase: str,
        message: str,
        *,
        level: str = "INFO",
        agent_name: str | None = None,
        tool_name: str | None = None,
        error_code: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO event_logs (
                    job_id, phase, agent_name, tool_name, level,
                    error_code, message, details_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    phase,
                    agent_name,
                    tool_name,
                    level,
                    error_code,
                    message,
                    json.dumps(details or {}, ensure_ascii=False),
                    utc_now_iso(),
                ),
            )

    def get_logs(self, job_id: str, limit: int = 100) -> list[dict[str, Any]]:
        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM event_logs WHERE job_id = ? ORDER BY id DESC LIMIT ?",
                (job_id, limit),
            ).fetchall()
            return [dict(r) for r in reversed(rows)]
