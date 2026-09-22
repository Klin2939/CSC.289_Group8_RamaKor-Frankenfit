import sqlite3
import sys
import threading
from pathlib import Path

import pytest
from werkzeug.serving import make_server

PROJECT_ROOT = Path(__file__).parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(PROJECT_ROOT.resolve()))
sys.path.insert(0, str(BACKEND_ROOT.resolve()))

from api.app import app
from database import queries
from backend.models import User as user_model

pytestmark = pytest.mark.e2e


@pytest.fixture
def running_api(tmp_path, monkeypatch):
    database_path = tmp_path / "integration.db"
    schema_path = BACKEND_ROOT / "database" / "schema.sql"

    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(schema_path.read_text())
    connection.close()

    def get_test_connection():
        
        connection = sqlite3.connect(database_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    monkeypatch.setattr(queries, "get_connection", get_test_connection)

    server = make_server("127.0.0.1", 0, app)
    server_thread = threading.Thread(target=server.serve_forever)
    server_thread.start()
    monkeypatch.setattr(
        user_model,
        "BASE_URL",
        f"http://127.0.0.1:{server.server_port}",
    )

    yield database_path

    server.shutdown()
    server_thread.join()


# Verify the frontend user model can register through Flask into SQLite.
def test_frontend_registration_reaches_database(running_api):
    user = user_model.User_Model(
        name="John Smith",
        email="john@example.com",
        password="testpass",
    )

    success, message = user.Save_User()

    assert success is True
    assert message == "User registered successfully"
    stored_user = queries.get_user_by_email("john@example.com")
    assert stored_user[1:3] == ("John Smith", "john@example.com")
    assert stored_user[3] != "testpass"


# Verify the frontend user model can log in through Flask with bcrypt data.
def test_frontend_login_reaches_database(running_api):
    registered_user = user_model.User_Model(
        name="John Smith",
        email="john@example.com",
        password="testpass",
    )
    registered_user.Save_User()

    user = user_model.User_Model(
        email="john@example.com",
        password="testpass",
    )
    success, data = user.Login_User()

    assert success is True
    assert data["name"] == "John Smith"
    assert data["email"] == "john@example.com"


# Verify failed frontend login returns the API error without logging in.
def test_frontend_login_rejects_wrong_password(running_api):
    registered_user = user_model.User_Model(
        name="John Smith",
        email="john@example.com",
        password="testpass",
    )
    registered_user.Save_User()

    user = user_model.User_Model(
        email="john@example.com",
        password="wrongpass",
    )
    success, data = user.Login_User()

    assert success is False
    assert data["error"] == "Invalid email or password"


# Verify failed frontend login rejects an unknown email address.
def test_frontend_login_rejects_unknown_email(running_api):
    user = user_model.User_Model(
        email="unknown@example.com",
        password="testpass",
    )
    success, data = user.Login_User()

    assert success is False
    assert data["error"] == "Invalid email or password"


# Verify registration reports a missing required field.
def test_frontend_registration_rejects_missing_email(running_api):
    user = user_model.User_Model(
        name="John Smith",
        email="",
        password="testpass",
    )

    success, message = user.Save_User()

    assert success is False
    assert message == "Missing required fields: email"


# Verify login reports a missing required field.
def test_frontend_login_rejects_missing_password(running_api):
    user = user_model.User_Model(
        email="john@example.com",
        password="",
    )

    success, data = user.Login_User()

    assert success is False
    assert data["error"] == "Missing required fields: password"


# Verify registration rejects an email that is already in use.
def test_frontend_registration_rejects_duplicate_email(running_api):
    registered_user = user_model.User_Model(
        name="John Smith",
        email="john@example.com",
        password="testpass",
    )
    registered_user.Save_User()

    duplicate_user = user_model.User_Model(
        name="Jane Smith",
        email="john@example.com",
        password="differentpass",
    )
    success, message = duplicate_user.Save_User()

    assert success is False
    assert message == "Email is already registered"