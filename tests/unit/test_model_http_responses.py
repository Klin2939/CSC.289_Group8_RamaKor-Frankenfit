from datetime import date
from unittest.mock import Mock

import pytest
import requests

from backend.models import Meal, Milestones, User, Workout

pytestmark = pytest.mark.unit


POST_CASES = [
    (
        User,
        User.User_Model("Test User", "test@example.com", "password"),
        "/register",
        {"name": "Test User", "email": "test@example.com", "password": "password"},
        201,
        "Save_User",
    ),
    (
        Meal,
        Meal.Meal_Model(7, "Lunch", 20, 30, 10),
        "/meals",
        {"user_id": 7, "meal_name": "Lunch", "protein": 20, "carbs": 30, "fat": 10},
        201,
        "Save_Meal",
    ),
    (
        Workout,
        Workout.Workout_Model(7, 2, "Chest", 100, 8, "2026-10-19"),
        "/workouts",
        {
            "user_id": 7,
            "exercise_id": 2,
            "workout_type": "Chest",
            "weight": 100,
            "reps": 8,
            "workout_date": "2026-10-19",
        },
        201,
        "Save_Workout",
    ),
    (
        Milestones,
        Milestones.Milestone_Model(7, calorie_goal=2000),
        "/calorie-goals",
        {"user_id": 7, "calorie_goal": 2000},
        201,
        "Save_Calorie_Goal",
    ),
    (
        Milestones,
        Milestones.Milestone_Model(7, exercise_id=2, workout_goal=150),
        "/workout-goals",
        {"user_id": 7, "exercise_id": 2, "workout_goal": 150},
        201,
        "Save_Workout_Goal",
    ),
]


@pytest.mark.parametrize(
    ("model_module", "model", "endpoint", "payload", "status", "_"),
    POST_CASES,
)
@pytest.mark.parametrize(
    ("failure", "message"),
    [
        ("timeout", "The server took too long to respond. Try again."),
        (
            "connection",
            "Cannot connect to the server. Make sure the Flask API is currently running.",
        ),
    ],
)
# Verify model POST helpers surface request failures.
def test_model_posts_surface_request_failures(
    monkeypatch,
    model_module,
    model,
    endpoint,
    payload,
    status,
    _,
    failure,
    message,
):
    exception = (
        requests.Timeout
        if failure == "timeout"
        else requests.ConnectionError
    )
    monkeypatch.setattr(
        model_module.requests,
        "post",
        Mock(side_effect=exception),
    )

    success, data = model._post(endpoint, payload, status)

    assert success is False
    assert data == {"error": message}


@pytest.mark.parametrize(
    ("model_module", "model", "endpoint", "payload", "status", "_"),
    POST_CASES,
)
@pytest.mark.parametrize(
    ("response_status", "response_data", "json_error", "expected"),
    [
        (
            503,
            {"error": "Service unavailable"},
            None,
            {"error": "Service unavailable"},
        ),
        (
            400,
            {"error": "Missing required fields", "missing": ["email", 3]},
            None,
            {"error": "Missing required fields: email, 3"},
        ),
        (
            400,
            {"error": "Invalid request", "missing": []},
            None,
            {"error": "Invalid request"},
        ),
        (502, None, ValueError("invalid JSON"), {
            "error": "The server returned an invalid response (HTTP 502)."
        }),
        (200, ["not", "an", "object"], None, {
            "error": "The server returned an unexpected response."
        }),
    ],
)
# Verify model POST helpers validate server responses.
def test_model_posts_validate_server_responses(
    monkeypatch,
    model_module,
    model,
    endpoint,
    payload,
    status,
    _,
    response_status,
    response_data,
    json_error,
    expected,
):
    response = Mock(status_code=response_status)
    if json_error is not None:
        response.json.side_effect = json_error
    else:
        response.json.return_value = response_data
    monkeypatch.setattr(model_module.requests, "post", Mock(return_value=response))

    success, data = model._post(endpoint, payload, status)

    assert success is False
    if (
        model_module is Milestones
        and isinstance(response_data, dict)
        and response_data.get("missing")
    ):
        expected = {"error": "Missing required fields"}
    assert data == expected


GET_CASES = [
    (Meal, Meal.Meal_Model, "Get_Meals", (7,), []),
    (Workout, Workout.Workout_Model, "Get_Exercises", (), []),
    (Workout, Workout.Workout_Model, "Get_Workouts", (7,), []),
    (
        Milestones,
        Milestones.Milestone_Model,
        "Get_Calorie_Goal",
        (7, date(2026, 10, 19)),
        [{"calorie_goal": 2000}],
    ),
    (
        Milestones,
        Milestones.Milestone_Model,
        "Get_Workout_Goal",
        (7, 2),
        {"workout_goal": 150},
    ),
]


@pytest.mark.parametrize(
    ("model_module", "model_class", "method_name", "args", "valid_data"),
    GET_CASES,
)
@pytest.mark.parametrize(
    ("failure", "expected"),
    [
        ("timeout", "The server took too long to respond. Try again."),
        (
            "connection",
            "Cannot connect to the server. Make sure the Flask API is currently running.",
        ),
        ("status", "Request failed (HTTP 503)."),
        ("invalid_json", "The server returned an invalid response."),
        ("unexpected_shape", "The server returned an unexpected response."),
    ],
)
# Verify model GET helpers surface request and response failures.
def test_model_getters_surface_request_and_response_failures(
    monkeypatch,
    model_module,
    model_class,
    method_name,
    args,
    valid_data,
    failure,
    expected,
):
    response = Mock(status_code=503 if failure == "status" else 200)
    if failure == "timeout":
        get = Mock(side_effect=requests.Timeout)
    elif failure == "connection":
        get = Mock(side_effect=requests.ConnectionError)
    else:
        if failure == "invalid_json":
            response.json.side_effect = ValueError("invalid JSON")
        elif failure == "unexpected_shape":
            response.json.return_value = (
                {} if isinstance(valid_data, list) else []
            )
        else:
            response.json.return_value = valid_data
        get = Mock(return_value=response)
    monkeypatch.setattr(model_module.requests, "get", get)

    success, result = getattr(model_class, method_name)(*args)

    assert success is False
    assert result == expected


@pytest.mark.parametrize(
    ("model_module", "model", "endpoint", "payload", "status", "save_method"),
    POST_CASES,
)
# Verify model save methods use their default success message.
def test_save_methods_use_default_success_message(
    monkeypatch,
    model_module,
    model,
    endpoint,
    payload,
    status,
    save_method,
):
    response = Mock(status_code=status)
    response.json.return_value = {}
    post = Mock(return_value=response)
    monkeypatch.setattr(model_module.requests, "post", post)

    success, message = getattr(model, save_method)()

    assert success is True
    assert message.endswith("saved successfully")
    post.assert_called_once()


@pytest.mark.parametrize(
    ("model_module", "model", "endpoint", "payload", "status", "save_method"),
    POST_CASES,
)
# Verify model save methods return server error messages.
def test_save_methods_return_server_error(
    monkeypatch,
    model_module,
    model,
    endpoint,
    payload,
    status,
    save_method,
):
    response = Mock(status_code=400)
    response.json.return_value = {"error": "Goal rejected"}
    monkeypatch.setattr(
        model_module.requests,
        "post",
        Mock(return_value=response),
    )

    success, message = getattr(model, save_method)()

    assert success is False
    assert message == "Goal rejected"


@pytest.mark.parametrize(
    ("model_module", "method_name", "args", "data", "expected"),
    [
        (Milestones, "Get_Calorie_Goal", (7, date(2026, 10, 19)), [{"calorie_goal": 2000}], (True, 2000)),
        (Milestones, "Get_Workout_Goal", (7, 2), {"workout_goal": 150}, (True, 150)),
    ],
)
# Verify milestone GET methods return saved goal values.
def test_milestone_getters_return_saved_goal(
    monkeypatch,
    model_module,
    method_name,
    args,
    data,
    expected,
):
    response = Mock(status_code=200)
    response.json.return_value = data
    monkeypatch.setattr(
        model_module.requests,
        "get",
        Mock(return_value=response),
    )

    assert getattr(model_module.Milestone_Model, method_name)(*args) == expected


# Verify login rejects successful responses without user fields.
def test_login_rejects_success_response_without_user_fields(monkeypatch):
    response = Mock(status_code=200)
    response.json.return_value = {"message": "Login successful"}
    monkeypatch.setattr(User.requests, "post", Mock(return_value=response))

    success, data = User.User_Model(email="test@example.com").Login_User()

    assert success is False
    assert data == {"Error": "The server returned incomplete user information."}
