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
    return connection.execute("SELECT * FROM candidates WHERE candidate_id = ?", (candidate_id,)).fetchone()


def get_candidate_by_email(connection: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM candidates WHERE email = ?", (email,)).fetchone()


def ui_name_country_exists(connection: sqlite3.Connection, name: str, country: str) -> bool:
    return connection.execute(
        "SELECT 1 FROM candidates WHERE name = ? AND country = ? AND source = 'ui'", (name, country)
    ).fetchone() is not None
