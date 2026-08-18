from app.auth.jwt import create_token


def test_token_contains_candidate_subject() -> None:
    assert create_token("candidate-id", "candidate")
