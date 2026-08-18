from __future__ import annotations

import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook

from app.auth.security import hash_password
from app.db.connection import connect
from app.db.schema import initialize_schema


def seed_workbook(connection: sqlite3.Connection, workbook_path: str | Path) -> None:
    workbook = load_workbook(workbook_path, read_only=True, data_only=True)
    now = datetime.now(timezone.utc).isoformat()
    # Clear existing dataset records to ensure exact sync with excel
    connection.execute("DELETE FROM decisions_audit")
    connection.execute("DELETE FROM batch_runs")
    connection.execute("DELETE FROM talk_to_data_messages")
    connection.execute("DELETE FROM registration_requests")
    connection.execute("DELETE FROM attempt_history")
    connection.execute("DELETE FROM candidates WHERE source = 'dataset'")
    for sheet_name, table_name, columns in (
        ("Candidates", "candidates", ("candidate_id", "name", "country", "degree_or_experience")),
        ("Attempt History", "attempt_history", ("candidate_id", "level", "exam_date", "result")),
        ("Registration Requests", "registration_requests", ("candidate_id", "requested_level", "exam_window", "registration_timestamp", "waiver_codes")),
    ):
        worksheet = workbook[sheet_name]
        headers = next(worksheet.iter_rows(values_only=True))
        for row in worksheet.iter_rows(min_row=2, values_only=True):
            record = dict(zip(headers, row))
            if table_name == "candidates":
                connection.execute(
                    """INSERT OR IGNORE INTO candidates(candidate_id, name, country, degree_or_experience, email, password_hash, source, created_at)
                       VALUES (?, ?, ?, ?, NULL, NULL, 'dataset', ?)""",
                    (record["candidate_id"], record["name"], record["country"], record["degree_or_experience"], now),
                )
            elif table_name == "attempt_history":
                connection.execute(
                    """INSERT OR IGNORE INTO attempt_history(candidate_id, level, exam_date, result)
                       SELECT ?, ?, ?, ? WHERE NOT EXISTS (
                         SELECT 1 FROM attempt_history WHERE candidate_id = ? AND level = ? AND exam_date = ? AND result = ?
                       )""",
                    (record["candidate_id"], record["level"], record["exam_date"], record["result"],
                     record["candidate_id"], record["level"], record["exam_date"], record["result"]),
                )
            else:
                request_id = f"dataset-{record['candidate_id']}"
                connection.execute(
                    """INSERT OR REPLACE INTO registration_requests(request_id, candidate_id, requested_level, exam_window, registration_timestamp, waiver_codes, source)
                       VALUES (?, ?, ?, ?, ?, ?, 'dataset')""",
                    (request_id, record["candidate_id"], record["requested_level"], record["exam_window"],
                     str(record["registration_timestamp"]), record["waiver_codes"]),
                )
    connection.commit()


def seed_staff(connection: sqlite3.Connection) -> None:
    connection.execute(
        "UPDATE staff_users SET email = ?, password_hash = ? WHERE email = ?",
        ("reviewer", hash_password("reviewer"), "reviewer@example.com"),
    )
    connection.execute(
        "INSERT OR IGNORE INTO staff_users(email, password_hash, created_at) VALUES (?, ?, ?)",
        ("reviewer", hash_password("reviewer"), datetime.now(timezone.utc).isoformat()),
    )
    connection.commit()


def find_workbook(root: Path) -> Path | None:
    candidates = [
        root.parent / "Data" / "CFA_Live_Exercise_Registration_Dataset (1).xlsx",
        root.parent / "docs" / "CFA_Live_Exercise_Registration_Dataset (1).xlsx",
        root / "docs" / "CFA_Live_Exercise_Registration_Dataset (1).xlsx",
        root / "Data" / "CFA_Live_Exercise_Registration_Dataset (1).xlsx",
    ]
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    database = root / "data" / "cfa_registration.db"
    workbook = find_workbook(root)
    connection = connect(database)
    initialize_schema(connection)
    if workbook and workbook.exists():
        seed_workbook(connection, workbook)
    seed_staff(connection)
    print(f"Seeded {database}")



if __name__ == "__main__":
    main()
