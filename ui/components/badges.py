def decision_banner(result: dict) -> str:
    css = "eligible" if result["decision"] == "eligible" else "ineligible"
    return f'<div class="decision-banner decision-banner--{css}">{result["decision"].upper()}</div>'


def reason_code_badge(code: str) -> str:
    return f'<span class="reason-badge">{code}</span>'
