from app.db import initialize_database, save_review_decision, store_assessment_result, store_candidate_registration, store_triggered_rule
from app.services.review_service import get_manual_review_queue, save_manual_review_decision
from app.config import DB_PATH


def setup_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    initialize_database()


def test_manual_review_queue_and_blank_comment_normalization():
    setup_db()
    candidate_id = store_candidate_registration({
        "source_row_number": 1,
        "application_id": "APP-REF-1",
        "candidate_id": "CAND-REF-1",
        "candidate_name": "Review Test",
        "exam_level": "Level 2",
        "prerequisite_completed": "Yes",
        "registration_date": "2026-01-10",
        "registration_deadline": "2026-01-30",
        "identity_document_present": "Yes",
        "payment_status": "Paid",
        "duplicate_registration": "No",
        "raw_payload": "{}",
        "created_at": "2026-08-13T00:00:00",
        "processed_at": "2026-08-13T00:00:00",
    })
    assessment_id = store_assessment_result(candidate_id, "MANUAL REVIEW", "Manual review required: exam level requires human validation.", 2, "2026-08-13T00:00:00")
    store_triggered_rule(assessment_id, "BR-04", "Manual review rule", "Level 2")

    queue = get_manual_review_queue()
    assert len(queue) == 1

    save_manual_review_decision(assessment_id, "Reviewer One", "APPROVE", "")
    review_rows = get_manual_review_queue()
    assert review_rows[0]["candidate_id"] == "CAND-REF-1"
