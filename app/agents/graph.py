from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.nodes.eligibility_node import eligibility_node
from app.agents.nodes.fee_node import fee_node
from app.agents.nodes.login_node import login_node
from app.agents.nodes.response_node import response_node
from app.core.schemas import Decision


class RegistrationState(TypedDict, total=False):
    candidate_row: object
    attempts: list
    request: object
    candidate: object
    result: object


def _route_after_eligibility(state: RegistrationState) -> str:
    return "fee" if state["result"].decision == Decision.ELIGIBLE else "response"


def build_registration_graph():
    graph = StateGraph(RegistrationState)
    graph.add_node("login", login_node)
    graph.add_node("eligibility", eligibility_node)
    graph.add_node("fee", fee_node)
    graph.add_node("response", response_node)
    graph.add_edge(START, "login")
    graph.add_edge("login", "eligibility")
    graph.add_conditional_edges("eligibility", _route_after_eligibility, {"fee": "fee", "response": "response"})
    graph.add_edge("fee", "response")
    graph.add_edge("response", END)
    return graph.compile()


registration_graph = build_registration_graph()
