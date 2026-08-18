from datetime import datetime, timezone

from app.db.batch_runs_repo import create_batch_run, get_batch_run


def test_batch_run_is_durable(connection) -> None:
    create_batch_run(connection, {"run_id": "run-1", "correlation_id": "correlation", "status": "completed", "decision_counts": {"eligible": 1, "ineligible": 0}, "fee_tier_counts": {"early": 1}, "expected_revenue_cents": 90000, "created_at": datetime.now(timezone.utc).isoformat(), "completed_at": datetime.now(timezone.utc).isoformat()})
    assert get_batch_run(connection, "run-1")["expected_revenue"] == 900
