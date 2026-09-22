import sqlite3
from pathlib import Path

import pytest

from backend.database import queries


# Create a temporary schema and redirect queries to it for each test.
@pytest.fixture
def database(tmp_path, monkeypatch):
	database_path = tmp_path / "test_frankenfit.db"
	schema_path = Path(__file__).parents[1] / "backend" / "database" / "schema.sql"

	connection = sqlite3.connect(database_path)
	connection.execute("PRAGMA foreign_keys = ON")
	connection.executescript(schema_path.read_text())
	connection.commit()
	connection.close()

	# Return a fresh connection to the temporary test database.
	def get_test_connection():
		connection = sqlite3.connect(database_path)
		connection.execute("PRAGMA foreign_keys = ON")
		return connection

	monkeypatch.setattr(queries, "get_connection", get_test_connection)
	return database_path
