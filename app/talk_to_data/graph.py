from __future__ import annotations

from langgraph.graph import END, START, StateGraph
from langchain_core.messages import HumanMessage, SystemMessage

from app.talk_to_data.llm_client import get_chat_model
from app.talk_to_data.prompts import SYSTEM_PROMPT


def router(state: dict) -> dict:
    return {"needs_retrieval": True}


def retrieve(state: dict) -> dict:
    return {"context": state.get("context", {})}


def synthesize(state: dict) -> dict:
    context = state.get("context", {})
    if not context:
        return {"answer": "I don't have that information.", "system_prompt": SYSTEM_PROMPT}
    model = state.get("model")
    if model is None:
        try:
            model = get_chat_model()
        except RuntimeError:
            return {"answer": "I don't have that information.", "system_prompt": SYSTEM_PROMPT}
    question = state.get("question", "Summarize the available data.")
    prompt = [SystemMessage(SYSTEM_PROMPT), HumanMessage(content=f"Question: {question}\nApproved context: {context}")]
    response = model.invoke(prompt)
    return {"answer": str(response.content), "system_prompt": SYSTEM_PROMPT}


def guardrail(state: dict) -> dict:
    answer = state.get("answer", "")
    if not answer.strip():
        answer = "I don't have that information."
    return {"answer": answer}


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
