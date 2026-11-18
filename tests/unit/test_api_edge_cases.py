import importlib
from pathlib import Path
import runpy
import sqlite3
from unittest.mock import Mock

import pytest

pytestmark = pytest.mark.unit


@pytest.fixture
def api_module(monkeypatch):
    backend_dir = Path(__file__).resolve().parents[2] / "backend"
    monkeypatch.syspath_prepend(str(backend_dir))
    return importlib.import_module("api.app")


# Verify health and empty workout history routes return successful responses.
def test_health_and_empty_history_routes(api_module, monkeypatch):
    monkeypatch.setattr(api_module, "get_user_workouts", lambda user_id: [])
    monkeypatch.setattr(api_module, "get_exercise_history", lambda *args: [])
    client = api_module.app.test_client()

    assert client.get("/health").get_json() == {"status": "ok"}
    assert client.get("/workouts/1").get_json() == []
    assert client.get("/workouts/1/exercises/2").get_json() == []


# Verify running the API module directly starts the Flask server.
def test_api_module_starts_server_when_run_as_script(api_module, monkeypatch):
    from flask import Flask

    calls = []
    monkeypatch.setattr(
        Flask,
        "run",
        lambda self, **kwargs: calls.append(kwargs),
    )
    api_path = Path(__file__).resolve().parents[2] / "backend" / "api" / "app.py"

    runpy.run_path(str(api_path), run_name="__main__")

    assert calls == [{"debug": True}]


@pytest.mark.parametrize(
    ("payload", "expected_missing"),
    [
        ({}, ["user_id", "protein", "carbs", "fat"]),
        ({"user_id": 1, "protein": 1}, ["carbs", "fat"]),
    ],
)
# Verify meal creation reports each missing required field.
def test_meal_route_reports_missing_fields(api_module, payload, expected_missing):
    response = api_module.app.test_client().post("/meals", json=payload)

    assert response.status_code == 400
    assert response.get_json()["missing"] == expected_missing


@pytest.mark.parametrize("user_id", [0, -1, True, "1"])
# Verify meal creation rejects invalid user IDs.
def test_meal_route_rejects_invalid_user_ids(api_module, user_id):
    response = api_module.app.test_client().post(
        "/meals",
        json={"user_id": user_id, "protein": 1, "carbs": 1, "fat": 1},
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "user_id must be a positive integer"


# Verify workout creation reports all missing required fields.
def test_workout_route_reports_missing_fields(api_module):
    response = api_module.app.test_client().post("/workouts", json={})

    assert response.status_code == 400
    assert response.get_json()["missing"] == [
        "user_id",
        "exercise_id",
        "weight",
        "reps",
        "workout_date",
    ]


@pytest.mark.parametrize(
    ("field", "value", "expected"),
    [
        ("user_id", True, "user_id must be a positive integer"),
        ("exercise_id", 0, "exercise_id must be a positive integer"),
        ("weight", True, "weight must be a positive number"),
        ("reps", "3", "reps must be a positive integer"),
        ("workout_type", 4, "workout_type must be a string if provided"),
    ],
)
# Verify workout creation validates field types.
def test_workout_route_validates_field_types(api_module, field, value, expected):
    payload = {
        "user_id": 1,
        "exercise_id": 2,
        "weight": 100,
        "reps": 5,
        "workout_date": "2026-10-19",
    }
    payload[field] = value
    response = api_module.app.test_client().post("/workouts", json=payload)

    assert response.status_code == 400
    assert response.get_json()["error"] == expected


# Verify workout history rejects noncanonical ISO dates.
def test_workout_history_requires_canonical_iso_dates(api_module, monkeypatch):
    history = Mock(return_value=[])
    monkeypatch.setattr(api_module, "get_exercise_history", history)
    response = api_module.app.test_client().get(
        "/workouts/1/exercises/2?start_date=2026-2-3"
    )

    assert response.status_code == 400
    assert response.get_json()["error"].startswith("Dates must be valid ISO dates")
    history.assert_not_called()


# Verify calorie progress requires a valid user and both date bounds.
def test_calorie_progress_requires_valid_user_and_both_dates(api_module, monkeypatch):
    progress = Mock(return_value=[])
    monkeypatch.setattr(api_module, "get_calorie_progress", progress)
    client = api_module.app.test_client()

    invalid_user = client.get(
        "/calorie-progress/0?start_date=2026-10-01&end_date=2026-10-02"
    )
    assert invalid_user.status_code == 400
    missing = client.get("/calorie-progress/1?start_date=2026-10-01")
    assert missing.status_code == 400
    assert missing.get_json()["error"] == "Both start_date and end_date are required"
    progress.assert_not_called()


@pytest.mark.parametrize(
    ("path", "payload", "database_function"),
    [
        ("/calorie-goals", {"user_id": 1, "calorie_goal": 2000}, "add_milestone"),
        (
            "/workout-goals",
            {"user_id": 1, "exercise_id": 2, "workout_goal": 150},
            "add_milestone",
        ),
    ],
)
# Verify goal routes reject non-JSON input and database constraint errors.
def test_goal_routes_reject_non_json_and_report_database_constraints(
    api_module,
    monkeypatch,
    path,
    payload,
    database_function,
):
    client = api_module.app.test_client()
    assert client.post(path, data="not json").status_code == 400

    add_goal = Mock(side_effect=sqlite3.IntegrityError("invalid foreign key"))
    monkeypatch.setattr(api_module, database_function, add_goal)
    response = client.post(path, json=payload)

    assert response.status_code == 400
    assert response.get_json()["error"].startswith("Unable to save")


@pytest.mark.parametrize(
    ("path", "expected_error"),
    [
        ("/workout-goals/0/exercises/2", "user_id must be a positive integer"),
        ("/workout-goals/1/exercises/0", "exercise_id must be a positive integer"),
        (
            "/meal-calorie-history/0?start_date=2026-10-01&end_date=2026-10-02",
            "user_id must be a positive integer",
        ),
    ],
)
# Verify goal and meal history routes reject nonpositive IDs.
def test_goal_and_meal_history_routes_reject_nonpositive_ids(
    api_module,
    path,
    expected_error,
):
    response = api_module.app.test_client().get(path)

    assert response.status_code == 400
    assert response.get_json()["error"] == expected_error


# Verify meal history requires dates and returns query results.
def test_meal_history_requires_dates_and_returns_query_results(api_module, monkeypatch):
    get_history = Mock(return_value=[{"meal_id": 1, "meal_name": "Lunch"}])
    monkeypatch.setattr(api_module, "get_meal_calorie_history", get_history)
    client = api_module.app.test_client()

    missing = client.get("/meal-calorie-history/1?start_date=2026-10-01")
    assert missing.status_code == 400
    response = client.get(
        "/meal-calorie-history/1?start_date=2026-10-01&end_date=2026-10-02"
    )

    assert response.status_code == 200
    assert response.get_json() == [{"meal_id": 1, "meal_name": "Lunch"}]
    get_history.assert_called_once_with(1, "2026-10-01", "2026-10-02")
