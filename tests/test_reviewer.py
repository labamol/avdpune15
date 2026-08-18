from app.core.reviewer_service import lookup_candidate
from app.db.candidates_repo import create_candidate


def test_reviewer_returns_not_applicable_without_request(connection) -> None:
    create_candidate(connection, {"candidate_id": "C-NONE", "name": "No Request", "country": "IN", "degree_or_experience": "Yes", "source": "dataset"})
    result = lookup_candidate(connection, "C-NONE")
    assert result["decision"]["decision"] == "not_applicable"
    assert result["decision"]["reason_codes"] == ["NO_REGISTRATION_REQUEST_ON_FILE"]
