DECISION_LABELS = {
    "eligible": "Eligible to register",
    "ineligible": "Not eligible to register",
    "not_applicable": "No registration decision available",
}

REASON_LABELS = {
    "ELIGIBLE": "All eligibility checks passed.",
    "DEGREE_OR_EXPERIENCE_REQUIRED": "A degree or equivalent experience is required for Level I.",
    "PREREQUISITE_NOT_PASSED": "The prerequisite level has not been passed.",
    "ALREADY_PASSED": "This level has already been passed.",
    "ATTEMPT_LIMIT_REACHED": "The maximum number of attempts for this level has been reached.",
    "RETAKE_WAIT_REQUIRED": "The required waiting period after a failed attempt has not ended.",
    "REGISTRATION_CLOSED": "Registration is closed for the selected exam window.",
    "NO_REGISTRATION_REQUEST_ON_FILE": "No registration request is on file for this candidate.",
}


def decision_banner(result: dict) -> str:
    css = "eligible" if result["decision"] == "eligible" else "ineligible"
    label = DECISION_LABELS.get(result["decision"], result["decision"].replace("_", " ").title())
    return f'<div class="decision-banner decision-banner--{css}">{label}</div>'


def reason_code_badge(code: str) -> str:
    return f'<span class="reason-badge">{REASON_LABELS.get(code, code.replace("_", " ").title())}</span>'
