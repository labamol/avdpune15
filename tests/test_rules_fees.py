from datetime import datetime
from decimal import Decimal

from app.core.rules.fees import apply_fee
from app.core.schemas import Decision, DecisionResult, FeeTier, Level, RegistrationRequest


def eligible() -> DecisionResult:
    return DecisionResult(decision=Decision.ELIGIBLE, reason_codes=["ELIGIBLE"], assumptions_applied=[], fee_tier=FeeTier.NOT_APPLICABLE, base_fee=0, final_fee=0)


def test_fee_tiers_and_partner_waiver() -> None:
    request = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 9, 1), waiver_code="PARTNER100")
    result = apply_fee(eligible(), request, True)
    assert result.fee_tier == FeeTier.STANDARD
    assert result.final_fee == Decimal("1100.00")


def test_new_candidate_receives_no_waiver() -> None:
    request = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 7, 1), waiver_code="SCHOLAR25")
    assert apply_fee(eligible(), request, False).final_fee == Decimal("900.00")


def test_fee_tiers_scholarship_and_unknown_waiver() -> None:
    early = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 7, 15, 23, 59, 59), waiver_code="SCHOLAR25")
    assert apply_fee(eligible(), early, True).final_fee == Decimal("675.00")
    late = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 10, 1), waiver_code="UNKNOWN")
    assert apply_fee(eligible(), late, True).final_fee == Decimal("1500.00")


def test_fee_closes_after_late_deadline() -> None:
    closed = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 10, 16))
    assert apply_fee(eligible(), closed, True).decision == Decision.INELIGIBLE


def test_fee_keeps_ineligible_result_unchanged() -> None:
    result = eligible().model_copy(update={"decision": Decision.INELIGIBLE})
    request = RegistrationRequest(candidate_id="C1", requested_level=Level.LEVEL_I, registration_timestamp=datetime(2026, 7, 1))
    assert apply_fee(result, request, True) == result