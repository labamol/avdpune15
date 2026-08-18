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
