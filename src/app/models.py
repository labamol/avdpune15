"""Shared data model definitions for the eligibility workflow."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class CandidateRegistration:
    application_id: str
    candidate_id: str
    candidate_name: str
    exam_level: str
    prerequisite_completed: str
    registration_date: str
    registration_deadline: str
    identity_document_present: str
    payment_status: str
    duplicate_registration: str
    source_row_number: int | None = None
    raw_payload: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds"))
    processed_at: str | None = None


@dataclass
class AssessmentResult:
    candidate_registration_id: int
    outcome: str
    reason: str
    rule_priority: int
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds"))
    triggered_rules: list[str] = field(default_factory=list)


@dataclass
class ReviewDecision:
    assessment_result_id: int
    reviewer_role: str
    reviewer_name: str
    decision: str
    comment: str
    reviewed_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds"))
