from __future__ import annotations

import sqlite3


def get_staff_by_email(connection: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM staff_users WHERE email = ?", (email,)).fetchone()
