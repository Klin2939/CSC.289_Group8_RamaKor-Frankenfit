import sqlite3

import pytest

from backend.database.connection import get_connection
from backend.database.initialize_db import initialize_database

pytestmark = pytest.mark.unit


# Verify database connections enable SQLite foreign-key enforcement.
def test_get_connection_enables_foreign_keys(tmp_path):
    connection = get_connection(tmp_path / "connection_test.db")

    assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    connection.close()


# Verify database initialization creates every table from the schema.
def test_initialize_database_creates_schema(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    initialize_database()

    connection = sqlite3.connect("frankenfit.db")
    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    connection.close()

    assert {"users", "meal_log", "exercise", "workout_log", "milestones"} <= tables