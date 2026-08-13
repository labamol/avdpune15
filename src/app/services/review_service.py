"""Manual review queue and reviewer decision support."""

from __future__ import annotations

import json
from datetime import datetime

from app.db import get_connection, save_review_decision


def get_manual_review_queue() -> list[dict]:
    conn = get_connection()
    try:
        rows = conn.execute(
            """
            SELECT ar.id AS assessment_result_id, cr.application_id, cr.candidate_id, cr.candidate_name,
                   ar.outcome AS automated_outcome, ar.reason, ar.created_at AS assessment_created_at
            FROM assessment_result ar
            JOIN candidate_registration cr ON cr.id = ar.candidate_registration_id
            WHERE ar.outcome = 'MANUAL REVIEW'
            ORDER BY ar.created_at DESC
            """
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get_record_detail(candidate_id: str | None = None, application_id: str | None = None) -> dict | None:
    conn = get_connection()
    try:
        if candidate_id:
            row = conn.execute(
                """
                SELECT cr.*, ar.id AS assessment_result_id, ar.outcome, ar.reason, ar.rule_priority
                FROM candidate_registration cr
                LEFT JOIN assessment_result ar ON ar.candidate_registration_id = cr.id
                WHERE cr.candidate_id = ?
                ORDER BY cr.id DESC
                LIMIT 1
                """,
                (candidate_id,),
            ).fetchone()
        elif application_id:
            row = conn.execute(
                """
                SELECT cr.*, ar.id AS assessment_result_id, ar.outcome, ar.reason, ar.rule_priority
                FROM candidate_registration cr
                LEFT JOIN assessment_result ar ON ar.candidate_registration_id = cr.id
                WHERE cr.application_id = ?
                ORDER BY cr.id DESC
                LIMIT 1
                """,
                (application_id,),
            ).fetchone()
        else:
            return None

        if row is None:
            return None

        triggered_rules = conn.execute(
            "SELECT rule_code, rule_description, matched_value FROM triggered_rule WHERE assessment_result_id = ?",
            (row["assessment_result_id"],),
        ).fetchall()
        review_decision = conn.execute(
            "SELECT decision, comment, reviewed_at FROM review_decision WHERE assessment_result_id = ? ORDER BY id DESC LIMIT 1",
            (row["assessment_result_id"],),
        ).fetchone()

        payload = dict(row)
        payload["triggered_rules"] = [dict(item) for item in triggered_rules]
        payload["review_decision"] = dict(review_decision) if review_decision else None
        return payload
    finally:
        conn.close()


def save_manual_review_decision(assessment_result_id: int, reviewer_name: str, decision: str, comment: str | None) -> None:
    normalized_comment = comment if comment and comment.strip() else "No comment provided"
    save_review_decision(
        assessment_result_id=assessment_result_id,
        reviewer_role="Operations Reviewer",
        reviewer_name=reviewer_name,
        decision=decision,
        comment=normalized_comment,
        reviewed_at=datetime.utcnow().isoformat(timespec="seconds"),
    )


def get_queue_summary() -> dict:
    queue = get_manual_review_queue()
    return {"count": len(queue), "records": queue}
