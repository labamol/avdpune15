from __future__ import annotations

import sqlite3


def get_candidate(connection: sqlite3.Connection, candidate_id: str) -> dict | None:
    row = connection.execute("SELECT candidate_id, name, country, degree_or_experience FROM candidates WHERE candidate_id = ?", (candidate_id,)).fetchone()
    return dict(row) if row else None


def get_decision(connection: sqlite3.Connection, candidate_id: str) -> dict | None:
    row = connection.execute("SELECT * FROM decisions_audit WHERE candidate_id = ? ORDER BY id DESC LIMIT 1", (candidate_id,)).fetchone()
    return dict(row) if row else None


def search_candidates(connection: sqlite3.Connection, country: str | None = None, limit: int = 50) -> list[dict]:
    return [dict(row) for row in connection.execute("SELECT candidate_id, name, country FROM candidates WHERE (? IS NULL OR country = ?) LIMIT ?", (country, country, min(limit, 50)))]


def get_summary_stats(connection: sqlite3.Connection) -> dict:
    return {"candidates": connection.execute("SELECT COUNT(*) FROM candidates").fetchone()[0], "requests": connection.execute("SELECT COUNT(*) FROM registration_requests").fetchone()[0]}
