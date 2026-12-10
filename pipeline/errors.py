"""Formal Error Taxonomy & Structured Error Envelope (Phase 7).

Error Categories:
1. INPUT_ERROR
2. ASSET_ERROR
3. VALIDATION_ERROR
4. TOOL_EXECUTION_ERROR
5. RENDER_ERROR
6. TECHNICAL_QC_ERROR
7. EDITORIAL_QC_ERROR
8. DELIVERY_ERROR
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ErrorCode(str, Enum):
    INPUT_ERROR = "INPUT_ERROR"
    ASSET_ERROR = "ASSET_ERROR"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    TOOL_EXECUTION_ERROR = "TOOL_EXECUTION_ERROR"
    RENDER_ERROR = "RENDER_ERROR"
    TECHNICAL_QC_ERROR = "TECHNICAL_QC_ERROR"
    EDITORIAL_QC_ERROR = "EDITORIAL_QC_ERROR"
    DELIVERY_ERROR = "DELIVERY_ERROR"


class RecoveryAction(str, Enum):
    RETRY_TRANSIENT = "RETRY_TRANSIENT"
    REVISE_EDL = "REVISE_EDL"
    REANALYZE_ASSETS = "REANALYZE_ASSETS"
    ABORT_UNSUPPORTED = "ABORT_UNSUPPORTED"
    ABORT_FATAL = "ABORT_FATAL"


@dataclass
class PipelineError(Exception):
    code: ErrorCode
    message: str
    phase: str = "UNKNOWN"
    recoverable: bool = False
    recovery_action: RecoveryAction = RecoveryAction.ABORT_FATAL
    details: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return f"[{self.code.value} @ {self.phase}] {self.message}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "error_code": self.code.value,
            "message": self.message,
            "phase": self.phase,
            "recoverable": self.recoverable,
            "recovery_action": self.recovery_action.value,
            "details": self.details,
        }


def classify_exception(exc: Exception, default_phase: str = "UNKNOWN") -> PipelineError:
    if isinstance(exc, PipelineError):
        return exc
    return PipelineError(
        code=ErrorCode.TOOL_EXECUTION_ERROR,
        message=f"{type(exc).__name__}: {exc}",
        phase=default_phase,
        recoverable=False,
        recovery_action=RecoveryAction.ABORT_FATAL,
        details={"exception_type": type(exc).__name__},
    )
