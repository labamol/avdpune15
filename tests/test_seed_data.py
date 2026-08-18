from pathlib import Path

from app.db.seed_data import seed_workbook


def test_seed_workbook_is_idempotent(connection) -> None:
    workbook = Path(__file__).resolve().parents[2] / "docs" / "CFA_Live_Exercise_Registration_Dataset (1).xlsx"
    seed_workbook(connection, workbook.resolve())
    seed_workbook(connection, workbook.resolve())
    assert connection.execute("SELECT COUNT(*) FROM candidates").fetchone()[0] == 350
    assert connection.execute("SELECT COUNT(*) FROM registration_requests").fetchone()[0] == 309
