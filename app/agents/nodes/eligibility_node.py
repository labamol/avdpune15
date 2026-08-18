from app.core.rules.eligibility import evaluate_eligibility


def eligibility_node(state: dict) -> dict:
    return {"result": evaluate_eligibility(state["candidate"], state["attempts"], state["request"])}
