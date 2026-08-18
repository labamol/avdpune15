from app.core.onboarding import candidate_from_row


def login_node(state: dict) -> dict:
    row = state["candidate_row"]
    return {"candidate": candidate_from_row(row), "attempts": state["attempts"]}
