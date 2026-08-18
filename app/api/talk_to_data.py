from __future__ import annotations

import os
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.auth.jwt import require_role
from app.config import get_settings
from app.db.connection import connect
from app.talk_to_data.analytics_engine import answer_data_question
from app.talk_to_data.context import get_candidate, get_decision, get_summary_stats
from app.talk_to_data.graph import talk_to_data_graph
from app.talk_to_data.history_repo import append_message, clear_session, message_count_in_window

router = APIRouter(prefix="/reviewer/talk-to-data", tags=["talk-to-data"])


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    session_id: str | None = None
    candidate_focus_id: str | None = None


@router.post("")
def ask(request: AskRequest, _: dict = Depends(require_role("staff"))):
    connection = connect(get_settings().database_path)
    try:
        session_id = request.session_id or str(uuid.uuid4())
        if message_count_in_window(connection, session_id) >= 50:
            raise HTTPException(status_code=429, detail="Please wait before asking more data questions")
        append_message(connection, session_id, "user", request.question, request.candidate_focus_id)

        # If OpenAI is configured, attempt LLM graph invocation; fallback to analytics engine
        if get_settings().openai_api_key:
            try:
                context = {"summary": get_summary_stats(connection)}
                if request.candidate_focus_id:
                    context["candidate"] = get_candidate(connection, request.candidate_focus_id)
                    context["decision"] = get_decision(connection, request.candidate_focus_id)
                graph_result = talk_to_data_graph.invoke({"question": request.question, "context": context})
                answer = graph_result.get("answer")
                if not answer or answer == "I don't have that information.":
                    answer = answer_data_question(connection, request.question, request.candidate_focus_id)
            except Exception:
                answer = answer_data_question(connection, request.question, request.candidate_focus_id)
        else:
            answer = answer_data_question(connection, request.question, request.candidate_focus_id)

        append_message(connection, session_id, "assistant", answer, request.candidate_focus_id)
        return {"answer": answer, "session_id": session_id, "context_used": ["summary", "records"]}
    finally:
        connection.close()



@router.post("/reset")
def reset(payload: dict, _: dict = Depends(require_role("staff"))):
    session_id = payload.get("session_id")
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    connection = connect(get_settings().database_path)
    try:
        clear_session(connection, session_id)
        return {"session_id": session_id, "cleared": True}
    finally:
        connection.close()
