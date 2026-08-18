from app.talk_to_data.history_repo import append_message, clear_session
from app.talk_to_data.graph import talk_to_data_graph


def test_reset_clears_only_selected_session(connection) -> None:
    append_message(connection, "one", "user", "hello")
    append_message(connection, "two", "user", "keep")
    clear_session(connection, "one")
    assert connection.execute("SELECT COUNT(*) FROM talk_to_data_messages WHERE session_id = 'one'").fetchone()[0] == 0
    assert connection.execute("SELECT COUNT(*) FROM talk_to_data_messages WHERE session_id = 'two'").fetchone()[0] == 1


def test_graph_declines_empty_context_without_model() -> None:
    result = talk_to_data_graph.invoke({"question": "Unknown?", "context": {}})
    assert result["answer"] == "I don't have that information."