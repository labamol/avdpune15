from __future__ import annotations

from langchain_openai import ChatOpenAI

from app.config import get_settings


def get_chat_model() -> ChatOpenAI:
    key = get_settings().openai_api_key
    if not key:
        raise RuntimeError("Talk to Data assistant unavailable")
    return ChatOpenAI(api_key=key, temperature=0)
