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
from backend.models import Meal as meal_model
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
    monkeypatch.setattr(
        meal_model,
        "BASE_URL",
        f"http://127.0.0.1:{server.server_port}",
    )

    yield database_path

    server.shutdown()
    server_thread.join()


@pytest.fixture
def registered_frontend_user(running_api):
    user = user_model.User_Model(
        name="John Smith",
        email="john@example.com",
        password="testpass",
    )
    success, message = user.Save_User()

    assert success is True
    assert message == "User registered successfully"
    return queries.get_user_by_email("john@example.com")[0]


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


# Verify the Calorie Tracker meal model saves meals through Flask into SQLite.
def test_frontend_meal_save_and_retrieval_reach_database(
    registered_frontend_user,
):
    meal = meal_model.Meal_Model(
        user_id=registered_frontend_user,
        meal_name="Chicken bowl",
        protein=30,
        carbs=45,
        fat=10,
    )

    success, message = meal.Save_Meal()

    assert success is True
    assert message == "Meal added successfully"

    found, meals = meal_model.Meal_Model.Get_Meals(registered_frontend_user)

    assert found is True
    assert len(meals) == 1
    assert meals[0]["meal_name"] == "Chicken bowl"
    assert meals[0]["calories"] == 390
    assert meals[0]["protein"] == 30
    assert meals[0]["carbs"] == 45
    assert meals[0]["fat"] == 10
    assert queries.get_meal_info(registered_frontend_user)[0][1:6] == (
        "Chicken bowl",
        390.0,
        30.0,
        45.0,
        10.0,
    )


# Verify the Calorie Tracker meal model returns an empty list for a new user.
def test_frontend_meal_retrieval_returns_empty_list(registered_frontend_user):
    success, meals = meal_model.Meal_Model.Get_Meals(registered_frontend_user)

    assert success is True
    assert meals == []


# Verify the Calorie Tracker meal model surfaces missing nutrient errors.
def test_frontend_meal_save_rejects_missing_nutrient(registered_frontend_user):
    meal = meal_model.Meal_Model(
        user_id=registered_frontend_user,
        meal_name="Chicken bowl",
        protein=30,
        carbs=None,
        fat=10,
    )

    success, message = meal.Save_Meal()

    assert success is False
    assert message == "Missing required fields: carbs"


# Verify the Calorie Tracker meal model surfaces invalid nutrient errors.
def test_frontend_meal_save_rejects_negative_nutrient(registered_frontend_user):
    meal = meal_model.Meal_Model(
        user_id=registered_frontend_user,
        meal_name="Chicken bowl",
        protein=30,
        carbs=45,
        fat=-1,
    )

    success, message = meal.Save_Meal()

    assert success is False
    assert message == "Nutrients must be non-negative numbers"


# Verify the Calorie Tracker meal model rejects a user ID absent from SQLite.
def test_frontend_meal_save_rejects_unknown_user(running_api):
    meal = meal_model.Meal_Model(
        user_id=999,
        meal_name="Chicken bowl",
        protein=30,
        carbs=45,
        fat=10,
    )

    success, message = meal.Save_Meal()

    assert success is False
    assert message == (
        "User ID not found. Please ensure the user_id is valid."
    )