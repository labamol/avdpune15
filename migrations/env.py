from app.db.connection import connect
from app.db.schema import initialize_schema


def run_migrations_online() -> None:
    connection = connect("data/cfa_registration.db")
    initialize_schema(connection)
    connection.close()
