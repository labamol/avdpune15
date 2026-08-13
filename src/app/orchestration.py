"""Minimal LangGraph-style orchestration boundary.

This module exists to formalize the workflow coordination contract: it may coordinate
steps such as ingestion, validation, evaluation, persistence, and reviewer routing, but
it must never override the rule engine's final eligibility decision.
"""

from __future__ import annotations

from typing import Any


class WorkflowCoordinator:
    """Lightweight orchestration layer for workflow coordination only."""

    def run_workflow(self, rows: list[dict[str, Any]]) -> dict[str, Any]:
        if not rows:
            return {"status": "empty", "rule_authority": "rule_engine"}

        return {
            "status": "processed",
            "count": len(rows),
            "rule_authority": "rule_engine",
            "note": "Workflow orchestration is informational only; final eligibility remains rule-driven.",
        }

    def detect_duplicate_or_reupload_flags(self, data) -> dict[str, bool]:
        flags = {
            "duplicate_registration": False,
            "reupload_detected": False,
        }
        if data is None or len(data) == 0:
            return flags

        if "Duplicate Registration" in data.columns and (data["Duplicate Registration"] == "Yes").any():
            flags["duplicate_registration"] = True
        return flags
