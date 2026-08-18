from __future__ import annotations

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from app.core.schemas import Decision, DecisionResult, Discount, FeeTier, RegistrationRequest


def apply_fee(result: DecisionResult, request: RegistrationRequest, existing_candidate: bool) -> DecisionResult:
    if result.decision != Decision.ELIGIBLE:
        return result
    timestamp = request.registration_timestamp
    if timestamp.tzinfo is not None:
        timestamp = timestamp.astimezone().replace(tzinfo=None)
    early = datetime(2026, 7, 15, 23, 59, 59)
    standard = datetime(2026, 9, 15, 23, 59, 59)
    late = datetime(2026, 10, 15, 23, 59, 59)
    if timestamp <= early:

        base, tier = Decimal("900.00"), FeeTier.EARLY
    elif timestamp <= standard:
        base, tier = Decimal("1200.00"), FeeTier.STANDARD
    elif timestamp <= late:
        base, tier = Decimal("1500.00"), FeeTier.LATE
    else:
        return DecisionResult(decision=Decision.INELIGIBLE, reason_codes=["REGISTRATION_CLOSED"],
                              assumptions_applied=result.assumptions_applied, fee_tier=FeeTier.NOT_APPLICABLE,
                              base_fee=Decimal("0"), final_fee=Decimal("0"))
    discounts: list[Discount] = []
    if existing_candidate and request.waiver_code:
        code = request.waiver_code.split(";")[0].strip()
        if code == "SCHOLAR25":
            discounts.append(Discount(code=code, amount=(base * Decimal("0.25")).quantize(Decimal("0.01"))))
        elif code == "PARTNER100":
            discounts.append(Discount(code=code, amount=Decimal("100.00")))
    final = max(Decimal("0"), base - sum(discount.amount for discount in discounts)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return result.model_copy(update={"fee_tier": tier, "base_fee": base, "discounts": discounts, "final_fee": final})
