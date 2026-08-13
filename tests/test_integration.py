from app.db import initialize_database
from app.config import DB_PATH
from app.services.review_service import get_record_detail


def setup_db():
    if DB_PATH.exists():
        DB_PATH.unlink()
    initialize_database()


def test_record_lookup_returns_detail_payload():
    setup_db()
    from app.db import store_assessment_result, store_candidate_registration, store_triggered_rule

    candidate_id = store_candidate_registration({
        "source_row_number": 7,
        "application_id": "APP-LOOKUP-1",
        "candidate_id": "CAND-LOOKUP-1",
        "candidate_name": "Lookup Candidate",
        "exam_level": "Level 1",
        "prerequisite_completed": "Yes",
        "registration_date": "2026-01-05",
        "registration_deadline": "2026-01-31",
        "identity_document_present": "Yes",
        "payment_status": "Paid",
        "duplicate_registration": "No",
        "raw_payload": "{}",
        "created_at": "2026-08-13T00:00:00",
        "processed_at": "2026-08-13T00:00:00",
    })
    assessment_id = store_assessment_result(candidate_id, "ELIGIBLE", "Eligible: all validation and exclusion checks passed.", 3, "2026-08-13T00:00:00")
    store_triggered_rule(assessment_id, "BR-05", "Eligible rule", "Eligible")

    result = get_record_detail(candidate_id="CAND-LOOKUP-1")
    assert result is not None
    assert result["outcome"] == "ELIGIBLE"
    assert result["candidate_id"] == "CAND-LOOKUP-1"
