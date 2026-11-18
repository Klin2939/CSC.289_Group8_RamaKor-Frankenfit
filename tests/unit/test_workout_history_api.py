
import importlib
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit


# Verify workout history date filtering and workout creation use the API contract.
def test_workout_history_date_filtering(monkeypatch):
    # Make the backend folder available for imports
    backend_dir = Path(__file__).resolve().parents[2] / "backend"
    monkeypatch.syspath_prepend(str(backend_dir))

    # Import Flask after setting up the import path
    api_module = importlib.import_module("backend.api.app")

    # Record what the API passes to the database function.
    received = {}

    def fake_history(user_id, exercise_id, start_date, end_date):
        received["args"] = (user_id, exercise_id, start_date, end_date)
        return [(120.0, 8, "2026-11-05")]

    monkeypatch.setattr(
        api_module, "get_exercise_history", fake_history
    )

    client = api_module.app.test_client()

    response = client.get(
        "/workouts/1/exercises/2"
        "?start_date=2026-11-01&end_date=2026-11-07"
    )

    assert response.status_code == 200
    assert received["args"] == (
        1, 2, "2026-11-01", "2026-11-07"
    )

    assert response.get_json() == [
        {
            "weight": 120.0,
            "reps": 8,
            "workout_date": "2026-11-05"
        }
    ]
    
    # No dates: should return the entire exercise history
    response = client.get("/workouts/1/exercises/2")

    assert response.status_code == 200
    assert received["args"] == (1, 2, None, None)

    # Invalid date format: should return HTTP 400
    response = client.get(
        "/workouts/1/exercises/2?start_date=not-a-date"
    )

    assert response.status_code == 400

    # Start date after end date: should return HTTP 400
    response = client.get(
        "/workouts/1/exercises/2"
        "?start_date=2026-11-09&end_date=2026-11-01"
    )

    assert response.status_code == 400

    # Only a start date: should be accepted
    response = client.get(
        "/workouts/1/exercises/2?start_date=2026-11-01"
    )

    assert response.status_code == 200
    assert received["args"] == (1, 2, "2026-11-01", None)


# Verify workout creation submits both omitted and explicit workout types.
def test_create_workout_post(monkeypatch):
    # Make the backend folder available for imports
    backend_dir = Path(__file__).resolve().parents[2] / "backend"
    monkeypatch.syspath_prepend(str(backend_dir))

    api_module = importlib.import_module("backend.api.app")

    # Record the workout without modifying the database
    received = {}

    def fake_add_workout_log(*args, **kwargs):
        received["args"] = args
        received["kwargs"] = kwargs
        return 123

    monkeypatch.setattr(
        api_module, "add_workout_log", fake_add_workout_log
    )

    client = api_module.app.test_client()

    response = client.post(
        "/workouts",
        json={
            "user_id": 1,
            "exercise_id": 2,
            "weight": 100,
            "reps": 8,
            "workout_date": "2026-11-05"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["workout_log_id"] == 123

    # Verify that the endpoint called our fake function
    assert received["args"] == (1, 2, 100, 8, "2026-11-05", None)
    assert received["kwargs"] == {}

    
    # Test with an explicitly provided workout type
    response = client.post(
        "/workouts",
        json={
            "user_id": 1,
            "exercise_id": 2,
            "weight": 100,
            "reps": 8,
            "workout_date": "2026-11-05",
            "workout_type": "strength"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["workout_log_id"] == 123

    # Verify workout_type was passed correctly
    assert received["args"] == (
        1, 2, 100, 8, "2026-11-05", "strength"
    )
    assert received["kwargs"] == {}


