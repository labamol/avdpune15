from __future__ import annotations

from pathlib import Path

import pytest

from app.db.connection import connect
from app.db.schema import initialize_schema


@pytest.fixture
def database_path(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def connection(database_path: Path):
    database = connect(database_path)
    initialize_schema(database)
    yield database
    database.close()