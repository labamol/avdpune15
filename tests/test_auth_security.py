from app.auth.jwt import create_token
from app.auth.security import hash_password, verify_password


def test_password_hash_and_token() -> None:
    password_hash = hash_password("password123")
    assert verify_password("password123", password_hash)
    assert create_token("candidate", "candidate")