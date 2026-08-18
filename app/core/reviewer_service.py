from __future__ import annotations

from datetime import datetime

from app.agents.graph import registration_graph
from app.core.schemas import Attempt, Decision, DecisionResult, FeeTier, RegistrationRequest
from app.db import attempts_repo, candidates_repo, requests_repo


def lookup_candidate(connection, candidate_id: str) -> dict | None:
    candidate = candidates_repo.get_candidate(connection, candidate_id)
    if candidate is None:
        return None
    attempts = [Attempt(candidate_id=row["candidate_id"], level=row["level"], exam_date=datetime.fromisoformat(row["exam_date"]), result=row["result"]) for row in attempts_repo.get_attempts(connection, candidate_id)]
    requests = requests_repo.get_requests_for_candidate(connection, candidate_id)
    registration_request = None
    if not requests:
        result = DecisionResult(decision=Decision.NOT_APPLICABLE, reason_codes=["NO_REGISTRATION_REQUEST_ON_FILE"], assumptions_applied=[], fee_tier=FeeTier.NOT_APPLICABLE, base_fee=0, final_fee=0)
    else:
        row = requests[-1]
        request = RegistrationRequest(candidate_id=candidate_id, requested_level=row["requested_level"], registration_timestamp=datetime.fromisoformat(row["registration_timestamp"]), waiver_code=row["waiver_codes"], request_id=row["request_id"], exam_window=row["exam_window"], source=row["source"])
        registration_request = {
            "requested_level": request.requested_level.value,
            "exam_window": request.exam_window,
            "registration_timestamp": request.registration_timestamp.isoformat(),
        }
        result = registration_graph.invoke({"candidate_row": candidate, "attempts": attempts, "request": request})["result"]
    return {"candidate": {"candidate_id": candidate_id, "name": candidate["name"], "country": candidate["country"], "degree_or_experience": candidate["degree_or_experience"] == "Yes"}, "registration_request": registration_request, "attempt_history": [item.model_dump(mode="json") for item in attempts], "decision": result.model_dump(mode="json")}
