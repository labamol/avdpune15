from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from app.talk_to_data.prompts import SYSTEM_PROMPT


def router(state: dict) -> dict:
    return {"needs_retrieval": True}


def retrieve(state: dict) -> dict:
    return {"context": state.get("context", {})}


def synthesize(state: dict) -> dict:
    context = state.get("context", {})
    if not context:
        return {"answer": "I don't have that information.", "system_prompt": SYSTEM_PROMPT}
    return {"answer": state.get("answer", str(context)), "system_prompt": SYSTEM_PROMPT}


def guardrail(state: dict) -> dict:
    return {"answer": state["answer"]}


def build_talk_graph():
    graph = StateGraph(dict)
    graph.add_node("router", router)
    graph.add_node("retrieve", retrieve)
    graph.add_node("synthesize", synthesize)
    graph.add_node("guardrail", guardrail)
    graph.add_edge(START, "router")
    graph.add_edge("router", "retrieve")
    graph.add_edge("retrieve", "synthesize")
    graph.add_edge("synthesize", "guardrail")
    graph.add_edge("guardrail", END)
    return graph.compile()


talk_to_data_graph = build_talk_graph()
