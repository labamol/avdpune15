"""Database helpers for the candidate registration workflow."""

import json
import sqlite3
from pathlib import Path
from typing import Any

from app.config import DB_PATH


def get_connection() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    schema_path = Path(__file__).resolve().parents[2] / "db" / "schema.sql"
    conn = get_connection()
    try:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


def store_candidate_registration(record: dict[str, Any]) -> int:
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO candidate_registration (
                source_row_number, application_id, candidate_id, candidate_name, exam_level,
                prerequisite_completed, registration_date, registration_deadline,
                identity_document_present, payment_status, duplicate_registration,
                raw_payload, created_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record.get("source_row_number"),
                record.get("application_id"),
                record.get("candidate_id"),
                record.get("candidate_name"),
                record.get("exam_level"),
                record.get("prerequisite_completed"),
                record.get("registration_date"),
                record.get("registration_deadline"),
                record.get("identity_document_present"),
                record.get("payment_status"),
                record.get("duplicate_registration"),
                json.dumps(record, ensure_ascii=False),
                record.get("created_at"),
                record.get("processed_at"),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)
    finally:
        conn.close()


def store_assessment_result(candidate_registration_id: int, outcome: str, reason: str, rule_priority: int, created_at: str) -> int:
    conn = get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO assessment_result (candidate_registration_id, outcome, reason, rule_priority, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (candidate_registration_id, outcome, reason, rule_priority, created_at),
        )
        conn.commit()
        return int(cursor.lastrowid)
    finally:
        conn.close()


def store_triggered_rule(assessment_result_id: int, rule_code: str, rule_description: str, matched_value: str | None) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO triggered_rule (assessment_result_id, rule_code, rule_description, matched_value) VALUES (?, ?, ?, ?)",
            (assessment_result_id, rule_code, rule_description, matched_value),
        )
        conn.commit()
    finally:
        conn.close()


def store_invalid_record(source_row_number: int | None, raw_payload: dict[str, Any], validation_errors: list[str], created_at: str) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO invalid_record (source_row_number, raw_payload, validation_errors, created_at) VALUES (?, ?, ?, ?)",
            (source_row_number, json.dumps(raw_payload, ensure_ascii=False), json.dumps(validation_errors), created_at),
        )
        conn.commit()
    finally:
        conn.close()


def get_existing_registration_keys() -> tuple[set[str], set[str]]:
    conn = get_connection()
    try:
        app_rows = conn.execute("SELECT application_id FROM candidate_registration WHERE application_id IS NOT NULL").fetchall()
        candidate_rows = conn.execute("SELECT candidate_id FROM candidate_registration WHERE candidate_id IS NOT NULL").fetchall()
    finally:
        conn.close()

    application_ids = {str(row["application_id"]).strip() for row in app_rows if str(row["application_id"]).strip()}
    candidate_ids = {str(row["candidate_id"]).strip() for row in candidate_rows if str(row["candidate_id"]).strip()}
    return application_ids, candidate_ids


def save_review_decision(assessment_result_id: int, reviewer_role: str, reviewer_name: str, decision: str, comment: str, reviewed_at: str) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO review_decision (assessment_result_id, reviewer_role, reviewer_name, decision, comment, reviewed_at) VALUES (?, ?, ?, ?, ?, ?)",
            (assessment_result_id, reviewer_role, reviewer_name, decision, comment, reviewed_at),
        )
        conn.commit()
    finally:
        conn.close()
