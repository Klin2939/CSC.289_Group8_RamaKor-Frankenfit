import importlib
from pathlib import Path
from unittest.mock import Mock
import pytest

pytestmark = pytest.mark.unit

@pytest.fixture
def api_module(monkeypatch):
    # Make the backend folder available for imports
    backend_dir = Path(__file__).resolve().parents[2] / "backend"
    monkeypatch.syspath_prepend(str(backend_dir))

    return importlib.import_module("api.app")

# Verify workout goal creation succeeds for valid data.
def test_create_workout_goal(api_module, monkeypatch):
    fake_add_milestone = Mock(return_value=123)

    monkeypatch.setattr(api_module, "add_milestone", fake_add_milestone)

    client = api_module.app.test_client()

    response = client.post(
        "/workout-goals",
        json={
            "user_id": 1,
            "exercise_id": 2,
            "workout_goal": 150
        }
    )

    assert response.status_code == 201
    assert response.get_json()["milestone_id"] == 123
    assert response.get_json()["workout_goal"] == 150

    fake_add_milestone.assert_called_once_with(1, "exercise", 150, 2)

# Verify workout goal creation rejects invalid values.
def test_invalid_workout_goals(api_module, monkeypatch):
    fake_add_milestone = Mock()

    monkeypatch.setattr(api_module, "add_milestone", fake_add_milestone)

    client = api_module.app.test_client()

    valid_data = {
        "user_id": 1,
        "exercise_id": 2,
        "workout_goal": 150
    }

    invalid_values = [
        ("user_id", 0),
        ("user_id", True),
        ("exercise_id", -1),
        ("exercise_id", "abc"),
        ("workout_goal", 0),
        ("workout_goal", -100),
        ("workout_goal", "abc"),
        ("workout_goal", True),
        ("workout_goal", None),
    ]

    for field, value in invalid_values:
        data = valid_data.copy()
        data[field] = value

        response = client.post("/workout-goals", json=data)

        assert response.status_code == 400

    # No invalid request should reach the database
    fake_add_milestone.assert_not_called()

# Verify workout goals are retrieved for a user and exercise.
def test_get_workout_goal(api_module, monkeypatch):
    fake_get_goal = Mock(return_value=150.0)

    monkeypatch.setattr(api_module, "get_workout_goal", fake_get_goal)

    client = api_module.app.test_client()

    response = client.get("/workout-goals/1/exercises/2")

    assert response.status_code == 200
    assert response.get_json() == {"user_id": 1, "exercise_id": 2, "workout_goal": 150.0}

    fake_get_goal.assert_called_once_with(1, 2)

# Verify workout goal retrieval returns null without a milestone.
def test_get_workout_goal_without_milestone(api_module, monkeypatch):
    fake_get_goal = Mock(return_value=None)

    monkeypatch.setattr(api_module, "get_workout_goal", fake_get_goal)

    client = api_module.app.test_client()

    response = client.get("/workout-goals/1/exercises/2")

    assert response.status_code == 200
    assert response.get_json() == {"user_id": 1, "exercise_id": 2, "workout_goal": None}

    fake_get_goal.assert_called_once_with(1, 2)
