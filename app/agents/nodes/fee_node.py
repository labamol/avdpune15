from app.core.rules.fees import apply_fee


def fee_node(state: dict) -> dict:
    return {"result": apply_fee(state["result"], state["request"], state["candidate"].source == "dataset")}
