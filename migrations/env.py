from pathlib import Path

from app.db.connection import connect
from app.db.schema import initialize_schema


def run_migrations_online() -> None:
    connection = connect(Path(__file__).resolve().parents[1] / "data" / "cfa_registration.db")
    initialize_schema(connection)
    connection.close()
