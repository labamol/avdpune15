from app.core.schemas import DecisionResult


def test_decision_contract_contains_assumptions() -> None:
    fields = DecisionResult.model_fields
    assert {"decision", "reason_codes", "assumptions_applied", "fee_tier", "base_fee", "discounts", "final_fee"} <= set(fields)
