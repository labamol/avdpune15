from fastapi.testclient import TestClient

from app.main import create_app


def test_health_contract() -> None:
    assert TestClient(create_app()).get("/health").json()["status"] == "ok"
