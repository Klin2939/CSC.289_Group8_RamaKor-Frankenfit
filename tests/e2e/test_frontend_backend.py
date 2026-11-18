import sqlite3
import sys
import threading
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
import requests
from werkzeug.serving import make_server

PROJECT_ROOT = Path(__file__).parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(PROJECT_ROOT.resolve()))
sys.path.insert(0, str(BACKEND_ROOT.resolve()))

from api.app import app
from database import queries
from backend.models import Meal as meal_model
from backend.models import Milestones as milestone_model
from backend.models import User as user_model
from backend.models import Workout as workout_model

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
    monkeypatch.setattr(
        workout_model,
        "BASE_URL",
        f"http://127.0.0.1:{server.server_port}",
    )
    monkeypatch.setattr(
        milestone_model,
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


# Verify seeded exercise options are returned through the frontend workout model.
def test_frontend_workout_model_retrieves_exercise_options(running_api):
    success, exercises = workout_model.Workout_Model.Get_Exercises()

    assert success is True
    assert len(exercises) >= 20
    assert exercises == sorted(
        exercises,
        key=lambda exercise: exercise["exercise_name"],
    )
    bench_press = next(
        exercise
        for exercise in exercises
        if exercise["exercise_name"] == "Barbell Bench Press"
    )
    assert bench_press["exercise_id"] > 0


# Verify workout type, date, exercise lookup, and user retrieval end to end.
def test_frontend_workout_save_and_retrieval_reach_database(
    registered_frontend_user,
):
    success, exercises = workout_model.Workout_Model.Get_Exercises()
    assert success is True
    exercise = next(
        exercise
        for exercise in exercises
        if exercise["exercise_name"] == "Barbell Bench Press"
    )
    workout = workout_model.Workout_Model(
        user_id=registered_frontend_user,
        exercise_id=exercise["exercise_id"],
        workout_type="Chest",
        weight=102.5,
        reps=8,
        workout_date="2026-10-19",
    )

    success, message = workout.Save_Workout()

    assert success is True
    assert message == "Workout created successfully"
    success, workouts = workout_model.Workout_Model.Get_Workouts(
        registered_frontend_user
    )
    assert success is True
    assert workouts == [
        {
            "workout_name": "Barbell Bench Press",
            "weight": 102.5,
            "reps": 8,
            "workout_date": "2026-10-19",
            "workout_type": "Chest",
        }
    ]
    assert queries.get_user_workouts(registered_frontend_user) == workouts


# Verify omitted workout type remains optional in the API contract.
def test_frontend_workout_save_allows_missing_optional_type(
    registered_frontend_user,
):
    success, exercises = workout_model.Workout_Model.Get_Exercises()
    exercise_id = exercises[0]["exercise_id"]
    workout = workout_model.Workout_Model(
        user_id=registered_frontend_user,
        exercise_id=exercise_id,
        weight=50,
        reps=10,
        workout_date="2026-10-19",
    )

    success, message = workout.Save_Workout()

    assert success is True
    assert message == "Workout created successfully"
    workouts = queries.get_user_workouts(registered_frontend_user)
    assert len(workouts) == 1
    assert workouts[0]["workout_type"] is None


# Verify the API rejects non-string workout types.
@pytest.mark.parametrize("workout_type", [42, ["Chest"]])
def test_workout_api_rejects_non_string_type(
    running_api,
    registered_frontend_user,
    workout_type,
):
    success, exercises = workout_model.Workout_Model.Get_Exercises()
    response = requests.post(
        f"{workout_model.BASE_URL}/workouts",
        json={
            "user_id": registered_frontend_user,
            "exercise_id": exercises[0]["exercise_id"],
            "weight": 50,
            "reps": 10,
            "workout_date": "2026-10-19",
            "workout_type": workout_type,
        },
        timeout=10,
    )

    assert response.status_code == 400
    assert response.json()["error"] == (
        "workout_type must be a string if provided"
    )


# Verify workout API numeric fields reject nonpositive and incorrectly typed values.
@pytest.mark.parametrize(
    ("field", "invalid_value", "expected_error"),
    [
        ("weight", 0, "weight must be a positive number"),
        ("weight", -2.5, "weight must be a positive number"),
        ("weight", True, "weight must be a positive number"),
        ("weight", "heavy", "weight must be a positive number"),
        ("reps", 0, "reps must be a positive integer"),
        ("reps", -1, "reps must be a positive integer"),
        ("reps", 2.5, "reps must be a positive integer"),
        ("reps", True, "reps must be a positive integer"),
    ],
)
# Verify the workout API rejects invalid weight and reps values.
def test_workout_api_rejects_invalid_weight_or_reps(
    running_api,
    registered_frontend_user,
    field,
    invalid_value,
    expected_error,
):
    exercises = queries.get_exercise_options()
    payload = {
        "user_id": registered_frontend_user,
        "exercise_id": exercises[0][0],
        "workout_type": "Chest",
        "weight": 50,
        "reps": 10,
        "workout_date": "2026-10-19",
    }
    payload[field] = invalid_value

    response = requests.post(
        f"{workout_model.BASE_URL}/workouts",
        json=payload,
        timeout=10,
    )

    assert response.status_code == 400
    assert response.json()["error"] == expected_error
    assert queries.get_user_workouts(registered_frontend_user) == []


# Verify workouts cannot be created for unknown users or exercises.
@pytest.mark.parametrize(
    ("foreign_key_field", "invalid_id"),
    [("user_id", 9999), ("exercise_id", 9999)],
)
def test_workout_api_rejects_unknown_foreign_keys(
    running_api,
    registered_frontend_user,
    foreign_key_field,
    invalid_id,
):
    exercises = queries.get_exercise_options()
    payload = {
        "user_id": registered_frontend_user,
        "exercise_id": exercises[0][0],
        "weight": 50,
        "reps": 10,
        "workout_date": "2026-10-19",
    }
    payload[foreign_key_field] = invalid_id

    response = requests.post(
        f"{workout_model.BASE_URL}/workouts",
        json=payload,
        timeout=10,
    )

    assert response.status_code == 404
    assert response.json()["error"] == (
        "User ID or Exercise ID not found. Please ensure the IDs are valid."
    )


# Verify blank workout types are accepted as strings by the current API contract.
def test_workout_api_accepts_blank_optional_type(
    registered_frontend_user,
):
    exercise_id = queries.get_exercise_options()[0][0]
    workout = workout_model.Workout_Model(
        user_id=registered_frontend_user,
        exercise_id=exercise_id,
        workout_type="",
        weight=50,
        reps=10,
        workout_date="2026-10-19",
    )

    success, message = workout.Save_Workout()

    assert success is True
    assert message == "Workout created successfully"
    saved_workouts = queries.get_user_workouts(registered_frontend_user)
    assert len(saved_workouts) == 1
    assert saved_workouts[0]["workout_type"] == ""


# Verify calorie goals round trip through the model and progress API.
def test_calorie_goal_model_and_progress_api_round_trip(
    registered_frontend_user,
):
    day = datetime.now(ZoneInfo("America/New_York")).date()
    milestone = milestone_model.Milestone_Model(
        user_id=registered_frontend_user,
        calorie_goal=2000,
    )

    success, message = milestone.Save_Calorie_Goal()

    assert success is True
    assert message == "Calorie goal added successfully"
    assert milestone_model.Milestone_Model.Get_Calorie_Goal(
        registered_frontend_user,
        day,
    ) == (True, 2000.0)

    response = requests.get(
        f"{milestone_model.BASE_URL}/calorie-progress/{registered_frontend_user}",
        params={"start_date": day.isoformat(), "end_date": day.isoformat()},
        timeout=10,
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "date": day.isoformat(),
            "calories_consumed": 0,
            "calorie_goal": 2000.0,
        }
    ]


# Verify meal calorie history returns meals for the Eastern calendar day.
def test_meal_calorie_history_api_returns_meals_for_eastern_day(
    running_api,
    registered_frontend_user,
):
    meal_id = queries.add_meal(
        registered_frontend_user,
        "Late-night meal",
        20,
        50,
        10,
    )
    with sqlite3.connect(running_api) as connection:
        connection.execute(
            "UPDATE meal_log SET logged_at = ? WHERE meal_id = ?",
            ("2026-10-26 03:56:26", meal_id),
        )

    response = requests.get(
        f"{milestone_model.BASE_URL}/meal-calorie-history/{registered_frontend_user}",
        params={"start_date": "2026-10-25", "end_date": "2026-10-25"},
        timeout=10,
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "meal_id": meal_id,
            "meal_name": "Late-night meal",
            "calories": 370.0,
            "logged_at": "2026-10-26 03:56:26",
        }
    ]


@pytest.mark.parametrize(
    ("endpoint", "params"),
    [
        ("calorie-progress", {"start_date": "not-a-date", "end_date": "2026-10-25"}),
        ("calorie-progress", {"start_date": "2026-10-26", "end_date": "2026-10-25"}),
        ("meal-calorie-history", {"start_date": "2026-10-25"}),
        ("meal-calorie-history", {"start_date": "2026-10-26", "end_date": "2026-10-25"}),
        ("meal-calorie-history", {"start_date": "not-a-date", "end_date": "2026-10-25"}),
    ],
)
# Verify calorie endpoints reject invalid date ranges.
def test_calorie_endpoints_reject_invalid_date_ranges(
    registered_frontend_user,
    endpoint,
    params,
):
    response = requests.get(
        f"{milestone_model.BASE_URL}/{endpoint}/{registered_frontend_user}",
        params=params,
        timeout=10,
    )

    assert response.status_code == 400
    assert "error" in response.json()


@pytest.mark.parametrize("calorie_goal", [0, -1, True, "2000"])
# Verify the calorie goal API rejects invalid values.
def test_calorie_goal_api_rejects_invalid_values(
    registered_frontend_user,
    calorie_goal,
):
    response = requests.post(
        f"{milestone_model.BASE_URL}/calorie-goals",
        json={
            "user_id": registered_frontend_user,
            "calorie_goal": calorie_goal,
        },
        timeout=10,
    )

    assert response.status_code == 400
    assert response.json()["error"] == "calorie_goal must be a positive number"