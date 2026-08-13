"""Deterministic eligibility rule engine for candidate registrations."""

from __future__ import annotations

from datetime import datetime


def parse_date(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()
    except ValueError:
        try:
            from datetime import date
            return date.fromisoformat(str(value))
        except ValueError:
            return None


def evaluate_record(record: dict[str, object]) -> dict[str, object]:
    triggered_rules: list[str] = []
    reasons: list[str] = []

    result = {
        "outcome": "ELIGIBLE",
        "reason": "Eligible: all validation and exclusion checks passed.",
        "triggered_rules": triggered_rules,
    }

    prerequisite = str(record.get("Prerequisite Completed", "")).strip().lower()
    identity = str(record.get("Identity Document Present", "")).strip().lower()
    payment = str(record.get("Payment Status", "")).strip()
    duplicate = str(record.get("Duplicate Registration", "")).strip().lower()
    reg_date = parse_date(record.get("Registration Date"))
    reg_deadline = parse_date(record.get("Registration Deadline"))
    application_id = str(record.get("Application ID", "")).strip()
    candidate_id = str(record.get("Candidate ID", "")).strip()

    if prerequisite == "no":
        triggered_rules.append("BR-03")
        reasons.append("Prerequisite not completed")
    if identity == "no":
        triggered_rules.append("BR-03")
        reasons.append("Identity document not present")
    if payment.lower() != "paid":
        triggered_rules.append("BR-03")
        reasons.append("Payment status is not paid")
    if duplicate == "yes":
        triggered_rules.append("BR-03")
        reasons.append("Duplicate registration flag is Yes")
    if application_id and candidate_id and (
        application_id.lower() == "duplicate" or candidate_id.lower() == "duplicate"
    ):
        triggered_rules.append("BR-03")
        reasons.append("Duplicate candidate or application identifier detected")
    if reg_date and reg_deadline and reg_date > reg_deadline:
        triggered_rules.append("BR-03")
        reasons.append("Registration date is after deadline")

    if reasons:
        result["outcome"] = "INELIGIBLE"
        result["reason"] = "Ineligible: " + "; ".join(reasons)
        result["triggered_rules"] = sorted(set(triggered_rules))
        return result

    result["triggered_rules"] = ["BR-05"]
    return result
