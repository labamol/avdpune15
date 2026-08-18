from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone

from app.core.schemas import DecisionResult


def write_decision(
    connection: sqlite3.Connection,
    *,
    correlation_id: str,
    candidate_id: str,
    request_id: str | None,
    requested_level: str,
    result: DecisionResult,
    source: str,
    rule_version: str = "1.0.0",
    batch_run_id: str | None = None,
) -> None:
    connection.execute(
        """INSERT INTO decisions_audit(
            correlation_id, batch_run_id, candidate_id, request_id, requested_level, decision,
            reason_codes, assumptions_applied, fee_tier, base_fee_cents, discount_cents,
            final_fee_cents, rule_version, source, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            correlation_id, batch_run_id, candidate_id, request_id, requested_level,
            result.decision.value, json.dumps(result.reason_codes), json.dumps(result.assumptions_applied),
            result.fee_tier.value, int(result.base_fee * 100), int(sum(d.amount for d in result.discounts) * 100),
            int(result.final_fee * 100), rule_version, source, datetime.now(timezone.utc).isoformat(),
        ),
    )
    connection.commit()
