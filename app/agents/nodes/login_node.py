from datetime import datetime

from app.core.onboarding import candidate_from_row
from app.core.schemas import Attempt, Candidate


def _parse_attempt(item) -> Attempt:
    if isinstance(item, Attempt):
        return item
    exam_date = item["exam_date"]
    if isinstance(exam_date, str):
        exam_date = datetime.fromisoformat(exam_date)
    return Attempt(
        candidate_id=item["candidate_id"],
        level=item["level"],
        exam_date=exam_date,
        result=item["result"],
    )


def login_node(state: dict) -> dict:
    row = state["candidate_row"]
    candidate = row if isinstance(row, Candidate) else candidate_from_row(row)
    raw_attempts = state.get("attempts", [])
    attempts = [_parse_attempt(a) for a in raw_attempts]
    return {"candidate": candidate, "attempts": attempts}

