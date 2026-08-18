from datetime import datetime, timedelta

from app.core.rules.eligibility import evaluate_eligibility
from app.core.schemas import Attempt, Candidate, Decision, Level, RegistrationRequest


def candidate(ok: bool = True) -> Candidate:
    return Candidate(candidate_id="C1", name="A", country="IN", degree_or_experience=ok)


def request(level: Level = Level.LEVEL_I, when: datetime = datetime(2026, 7, 1)) -> RegistrationRequest:
    return RegistrationRequest(candidate_id="C1", requested_level=level, registration_timestamp=when)


def test_level_one_requires_degree() -> None:
    result = evaluate_eligibility(candidate(False), [], request())
    assert result.decision == Decision.INELIGIBLE
    assert "DEGREE_OR_EXPERIENCE_REQUIRED" in result.reason_codes


def test_level_two_requires_prior_pass() -> None:
    result = evaluate_eligibility(candidate(), [], request(Level.LEVEL_II))
    assert "PREREQUISITE_NOT_PASSED" in result.reason_codes


def test_retake_wait_and_attempt_limit() -> None:
    attempts = [Attempt(candidate_id="C1", level=Level.LEVEL_I, exam_date=datetime(2026, 1, 2), result="Fail")]
    result = evaluate_eligibility(candidate(), attempts, request(when=datetime(2026, 6, 1)))
    assert "RETAKE_WAIT_REQUIRED" in result.reason_codes
    many = [Attempt(candidate_id="C1", level=Level.LEVEL_I, exam_date=datetime(2025, 1, 1) + timedelta(days=index), result="Fail") for index in range(6)]
    assert "ATTEMPT_LIMIT_REACHED" in evaluate_eligibility(candidate(), many, request()).reason_codes


def test_already_passed_is_rejected() -> None:
    attempts = [Attempt(candidate_id="C1", level=Level.LEVEL_I, exam_date=datetime(2025, 1, 1), result="Pass")]
    assert "ALREADY_PASSED" in evaluate_eligibility(candidate(), attempts, request()).reason_codes


def test_registration_closed_is_rejected() -> None:
    result = evaluate_eligibility(candidate(), [], request(when=datetime(2026, 10, 16)))
    assert "REGISTRATION_CLOSED" in result.reason_codes


def test_eligible_level_one_has_no_failure_reasons() -> None:
    result = evaluate_eligibility(candidate(), [], request())
    assert result.decision == Decision.ELIGIBLE
    assert result.reason_codes == ["ELIGIBLE"]
