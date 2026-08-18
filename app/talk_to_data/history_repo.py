from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


def append_message(connection: sqlite3.Connection, session_id: str, role: str, content: str, candidate_focus_id: str | None = None) -> None:
    connection.execute(
        "INSERT INTO talk_to_data_messages(session_id, candidate_focus_id, role, content, created_at) VALUES (?, ?, ?, ?, ?)",
        (session_id, candidate_focus_id, role, content, datetime.now(timezone.utc).isoformat()),
    )
    connection.commit()


def clear_session(connection: sqlite3.Connection, session_id: str) -> None:
    connection.execute("DELETE FROM talk_to_data_messages WHERE session_id = ?", (session_id,))
    connection.commit()


def message_count_in_window(connection: sqlite3.Connection, session_id: str) -> int:
    threshold = datetime.now(timezone.utc).timestamp() - 600
    return connection.execute(
        "SELECT COUNT(*) FROM talk_to_data_messages WHERE session_id = ? AND role = 'user' AND strftime('%s', created_at) >= ?",
        (session_id, int(threshold)),
    ).fetchone()[0]
