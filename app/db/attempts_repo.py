from __future__ import annotations

import sqlite3


def get_attempts(connection: sqlite3.Connection, candidate_id: str) -> list[sqlite3.Row]:
    return list(connection.execute("SELECT * FROM attempt_history WHERE candidate_id = ? ORDER BY exam_date", (candidate_id,)))
