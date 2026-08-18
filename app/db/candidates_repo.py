from __future__ import annotations

import sqlite3
from datetime import datetime, timezone


def create_candidate(connection: sqlite3.Connection, candidate: dict[str, str]) -> None:
    connection.execute(
        """INSERT INTO candidates(candidate_id, name, country, degree_or_experience, email, password_hash, source, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            candidate["candidate_id"], candidate["name"], candidate["country"],
            candidate["degree_or_experience"], candidate.get("email"), candidate.get("password_hash"),
            candidate["source"], candidate.get("created_at", datetime.now(timezone.utc).isoformat()),
        ),
    )
    connection.commit()


def get_candidate(connection: sqlite3.Connection, candidate_id: str) -> sqlite3.Row | None:
    if not candidate_id:
        return None
    candidate_id = candidate_id.strip()
    row = connection.execute("SELECT * FROM candidates WHERE candidate_id = ?", (candidate_id,)).fetchone()
    if row:
        return row
    row = connection.execute("SELECT * FROM candidates WHERE UPPER(candidate_id) = UPPER(?)", (candidate_id,)).fetchone()
    if row:
        return row
    if candidate_id.upper().startswith("C") and candidate_id[1:].isdigit():
        num = int(candidate_id[1:])
        padded = f"C{num:04d}"
        row = connection.execute("SELECT * FROM candidates WHERE candidate_id = ?", (padded,)).fetchone()
        if row:
            return row
    elif candidate_id.isdigit():
        num = int(candidate_id)
        padded = f"C{num:04d}"
        row = connection.execute("SELECT * FROM candidates WHERE candidate_id = ?", (padded,)).fetchone()
        if row:
            return row
    return None


def get_candidate_by_email(connection: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM candidates WHERE email = ?", (email,)).fetchone()


def ui_name_country_exists(connection: sqlite3.Connection, name: str, country: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM candidates WHERE name = ? AND country = ? AND source = 'ui'", (name, country)
    ).fetchone() is not None


def get_next_candidate_id(connection: sqlite3.Connection) -> str:
    rows = [
        r[0]
        for r in connection.execute("SELECT candidate_id FROM candidates").fetchall()
        if r[0] and r[0].startswith("C") and r[0][1:].isdigit()
    ]
    max_num = max(int(c[1:]) for c in rows) if rows else 0
    next_num = max_num + 1
    return f"C{next_num:04d}"

