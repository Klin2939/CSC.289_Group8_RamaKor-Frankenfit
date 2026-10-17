from unittest.mock import Mock

import pytest
import requests

from backend.models.Workout import Workout_Model

pytestmark = pytest.mark.unit


# Verify the workout model serializes the fields used by the Workout Planner.
def test_get_workoutinfo_returns_all_workout_fields():
    workout = Workout_Model(
        user_id=7,
        workout_name="Bench Press",
        weight=100,
        sets=3,
        reps=8,
    )

    assert workout.get_workoutinfo() == {
        "user_id": 7,
        "workout_name": "Bench Press",
        "weight": 100,
        "sets": 3,
        "reps": 8,
    }


# Verify saving a workout posts its payload and reports API success.
def test_save_workout_posts_payload(monkeypatch):
    response = Mock(status_code=201)
    response.json.return_value = {
        "message": "Workout saved successfully",
    }
    post = Mock(return_value=response)
    monkeypatch.setattr("backend.models.Workout.requests.post", post)
    workout = Workout_Model(
        user_id=7,
        workout_name="Bench Press",
        weight=100,
        sets=3,
        reps=8,
    )

    success, message = workout.Save_Workout()

    assert success is True
    assert message == "Workout saved successfully"
    post.assert_called_once_with(
        "http://localhost:5000/workouts",
        json=workout.get_workoutinfo(),
        timeout=10,
    )


# Verify workout API validation errors, including missing fields, are surfaced.
def test_save_workout_surfaces_validation_error(monkeypatch):
    response = Mock(status_code=400)
    response.json.return_value = {
        "error": "Missing required fields",
        "missing": ["reps"],
    }
    monkeypatch.setattr(
        "backend.models.Workout.requests.post",
        Mock(return_value=response),
    )

    success, message = Workout_Model().Save_Workout()

    assert success is False
    assert message == "Missing required fields: reps"


# Verify workout retrieval accepts a list response and targets the signed-in user.
def test_get_workouts_returns_list(monkeypatch):
    workouts = [
        {
            "workout_name": "Bench Press",
            "weight": 100,
            "sets": 3,
            "reps": 8,
        },
    ]
    response = Mock(status_code=200)
    response.json.return_value = workouts
    get = Mock(return_value=response)
    monkeypatch.setattr("backend.models.Workout.requests.get", get)

    success, result = Workout_Model.Get_Workouts(7)

    assert success is True
    assert result == workouts
    get.assert_called_once_with("http://localhost:5000/workouts/7", timeout=10)


# Verify request timeouts and unexpected response shapes are not reported as success.
@pytest.mark.parametrize(
    ("get_response", "expected_error"),
    [
        (
            requests.Timeout,
            "The server took too long to respond. Try again.",
        ),
        (
            requests.ConnectionError,
            "Cannot connect to the server. Make sure the Flask API is currently running.",
        ),
    ],
)
def test_get_workouts_surfaces_request_errors(
    monkeypatch,
    get_response,
    expected_error,
):
    monkeypatch.setattr(
        "backend.models.Workout.requests.get",
        Mock(side_effect=get_response),
    )

    success, result = Workout_Model.Get_Workouts(7)

    assert success is False
    assert result == expected_error


def test_get_workouts_rejects_unexpected_response_shape(monkeypatch):
    response = Mock(status_code=200)
    response.json.return_value = {"workouts": []}
    monkeypatch.setattr(
        "backend.models.Workout.requests.get",
        Mock(return_value=response),
    )

    success, result = Workout_Model.Get_Workouts(7)

    assert success is False
    assert result == "The server returned an unexpected response."