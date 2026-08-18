from __future__ import annotations

from datetime import timedelta

from app.core.schemas import Attempt, Candidate, Decision, DecisionResult, FeeTier, Level, RegistrationRequest


REASON_DEGREE = "DEGREE_OR_EXPERIENCE_REQUIRED"
REASON_PREREQUISITE = "PREREQUISITE_NOT_PASSED"
REASON_ALREADY_PASSED = "ALREADY_PASSED"
REASON_ATTEMPT_LIMIT = "ATTEMPT_LIMIT_REACHED"
REASON_RETAKE = "RETAKE_WAIT_REQUIRED"
REASON_CLOSED = "REGISTRATION_CLOSED"


def evaluate_eligibility(candidate: Candidate, attempts: list[Attempt], request: RegistrationRequest) -> DecisionResult:
    reasons: list[str] = []
    assumptions = ["Deadlines are inclusive through the end of the application-timezone date", "Retake wait is 180 days"]
    if request.registration_timestamp.date().isoformat() > "2026-10-15":
        reasons.append(REASON_CLOSED)
    if request.requested_level == Level.LEVEL_I and not candidate.degree_or_experience:
        reasons.append(REASON_DEGREE)
    previous = {Level.LEVEL_II: Level.LEVEL_I, Level.LEVEL_III: Level.LEVEL_II}.get(request.requested_level)
    if previous and not any(attempt.level == previous and attempt.result == "Pass" for attempt in attempts):
        reasons.append(REASON_PREREQUISITE)
    same_level = [attempt for attempt in attempts if attempt.level == request.requested_level]
    if any(attempt.result == "Pass" for attempt in same_level):
        reasons.append(REASON_ALREADY_PASSED)
    if len(same_level) >= 6:
        reasons.append(REASON_ATTEMPT_LIMIT)
    failed = [attempt.exam_date for attempt in same_level if attempt.result == "Fail"]
    if failed:
        max_failed = max(failed)
        req_time = request.registration_timestamp
        if req_time.tzinfo is not None and max_failed.tzinfo is None:
            req_time = req_time.astimezone().replace(tzinfo=None)
        elif req_time.tzinfo is None and max_failed.tzinfo is not None:
            max_failed = max_failed.astimezone().replace(tzinfo=None)
        if req_time < max_failed + timedelta(days=180):
            reasons.append(REASON_RETAKE)

    if reasons:
        return DecisionResult(decision=Decision.INELIGIBLE, reason_codes=reasons, assumptions_applied=assumptions,
                              fee_tier=FeeTier.NOT_APPLICABLE, base_fee=0, final_fee=0)
    return DecisionResult(decision=Decision.ELIGIBLE, reason_codes=["ELIGIBLE"], assumptions_applied=assumptions,
                          fee_tier=FeeTier.NOT_APPLICABLE, base_fee=0, final_fee=0)
