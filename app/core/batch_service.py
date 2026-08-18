from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from decimal import Decimal

from app.agents.graph import registration_graph
from app.core.schemas import Attempt, RegistrationRequest
from app.db import attempts_repo, candidates_repo, requests_repo
from app.db.batch_runs_repo import create_batch_run
from app.db.decisions_repo import write_decision


def run_batch(connection) -> dict:
    run_id = str(uuid.uuid4())
    correlation_id = str(uuid.uuid4())
    results = []
    counts = {"eligible": 0, "ineligible": 0}
    tiers = {"early": 0, "standard": 0, "late": 0}
    revenue = Decimal("0")
    for row in requests_repo.all_dataset_requests(connection):
        candidate_row = candidates_repo.get_candidate(connection, row["candidate_id"])
        attempts = [Attempt(candidate_id=item["candidate_id"], level=item["level"], exam_date=datetime.fromisoformat(item["exam_date"]), result=item["result"]) for item in attempts_repo.get_attempts(connection, row["candidate_id"])]
        request = RegistrationRequest(candidate_id=row["candidate_id"], requested_level=row["requested_level"], registration_timestamp=datetime.fromisoformat(row["registration_timestamp"]), waiver_code=row["waiver_codes"], request_id=row["request_id"], exam_window=row["exam_window"], source="dataset")
        result = registration_graph.invoke({"candidate_row": candidate_row, "attempts": attempts, "request": request})["result"]
        counts[result.decision.value] += 1
        if result.fee_tier.value in tiers:
            tiers[result.fee_tier.value] += 1
        revenue += result.final_fee
        write_decision(connection, correlation_id=correlation_id, candidate_id=row["candidate_id"], request_id=row["request_id"], requested_level=row["requested_level"], result=result, source="batch", batch_run_id=run_id)
        results.append({"request_id": row["request_id"], "candidate_id": row["candidate_id"], "decision": result.model_dump(mode="json")})
    create_batch_run(connection, {"run_id": run_id, "correlation_id": correlation_id, "status": "completed", "decision_counts": counts, "fee_tier_counts": tiers, "expected_revenue_cents": int(revenue * 100), "created_at": datetime.now(timezone.utc).isoformat(), "completed_at": datetime.now(timezone.utc).isoformat()})
    return {"run_id": run_id, "status": "completed", "decision_counts": counts, "fee_tier_counts": tiers, "expected_revenue": float(revenue), "results": results}
