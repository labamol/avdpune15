from app.core.onboarding import candidate_from_row, create_candidate
from app.core.schemas import SignupRequest


def test_create_candidate_and_reject_duplicate(connection) -> None:
    request = SignupRequest(name="Ada", country="India", degree_or_experience=True, email="ada@example.com", password="password123")
    candidate = create_candidate(connection, request)
    assert candidate.candidate_id.startswith("C") and candidate.candidate_id[1:].isdigit()
    try:
        create_candidate(connection, request)
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate candidate should fail")


def test_candidate_from_seed_row() -> None:
    candidate = candidate_from_row({"candidate_id": "C1", "name": "Seed", "country": "IN", "degree_or_experience": "No", "source": "dataset"})
    assert candidate.degree_or_experience is False
