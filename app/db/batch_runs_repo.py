from __future__ import annotations

import json
import sqlite3


def create_batch_run(connection: sqlite3.Connection, run: dict[str, object]) -> None:
    connection.execute(
        """INSERT INTO batch_runs(run_id, correlation_id, status, decision_counts, fee_tier_counts,
           expected_revenue_cents, created_at, completed_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (run["run_id"], run["correlation_id"], run["status"], json.dumps(run["decision_counts"]),
         json.dumps(run["fee_tier_counts"]), run["expected_revenue_cents"], run["created_at"], run.get("completed_at")),
    )
    connection.commit()


def get_batch_run(connection: sqlite3.Connection, run_id: str) -> dict | None:
    row = connection.execute("SELECT * FROM batch_runs WHERE run_id = ?", (run_id,)).fetchone()
    if row is None:
        return None
    audit_rows = connection.execute(
        "SELECT request_id, candidate_id, decision, reason_codes, assumptions_applied, fee_tier, base_fee_cents, discount_cents, final_fee_cents FROM decisions_audit WHERE batch_run_id = ? ORDER BY id",
        (run_id,),
    ).fetchall()
    return {
        "run_id": row["run_id"],
        "status": row["status"],
        "decision_counts": json.loads(row["decision_counts"]),
        "fee_tier_counts": json.loads(row["fee_tier_counts"]),
        "expected_revenue": row["expected_revenue_cents"] / 100,
        "results": [
            {
                "request_id": item["request_id"],
                "candidate_id": item["candidate_id"],
                "decision": {
                    "decision": item["decision"],
                    "reason_codes": json.loads(item["reason_codes"]),
                    "assumptions_applied": json.loads(item["assumptions_applied"]),
                    "fee_tier": item["fee_tier"],
                    "base_fee": item["base_fee_cents"] / 100,
                    "discounts": [],
                    "final_fee": item["final_fee_cents"] / 100,
                },
            }
            for item in audit_rows
        ],
    }
