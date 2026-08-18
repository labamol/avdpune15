from __future__ import annotations

import sqlite3


def get_request(connection: sqlite3.Connection, request_id: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM registration_requests WHERE request_id = ?", (request_id,)).fetchone()


def get_requests_for_candidate(connection: sqlite3.Connection, candidate_id: str) -> list[sqlite3.Row]:
    return list(connection.execute("SELECT * FROM registration_requests WHERE candidate_id = ? ORDER BY registration_timestamp", (candidate_id,)))


def all_dataset_requests(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    return list(connection.execute("SELECT * FROM registration_requests WHERE source = 'dataset' ORDER BY request_id"))


def create_request(connection: sqlite3.Connection, request: dict[str, str]) -> None:
    connection.execute("DELETE FROM registration_requests WHERE candidate_id = ?", (request["candidate_id"],))
    connection.execute(
        """INSERT INTO registration_requests(request_id, candidate_id, requested_level, exam_window, registration_timestamp, waiver_codes, source)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (request["request_id"], request["candidate_id"], request["requested_level"], request["exam_window"],
         request["registration_timestamp"], request.get("waiver_codes"), request["source"]),
    )
    connection.commit()
