from datetime import datetime, timezone

import pytest
from matplotlib.figure import Figure

from frontend.calorie_graph import daily_calories, daily_graph, valid_goal

pytestmark = pytest.mark.unit


# Verify daily calorie totals sort meals and skip invalid or out-of-day rows.
def test_daily_calories_sorts_meals_and_skips_invalid_or_out_of_day_rows():
    now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
    meals = [
        {"logged_at": "2026-10-25T10:00:00Z", "calories": 20},
        {"logged_at": "2026-10-25T09:00:00+00:00", "calories": 10},
        {"logged_at": "2026-10-25T13:00:00Z", "calories": 50},
        {"logged_at": "2026-10-24T23:59:59Z", "calories": 5},
        {"logged_at": "2026-10-25T11:00:00Z", "calories": float("nan")},
        {"calories": 15},
        {"logged_at": "2026-10-25T11:30:00Z", "calories": 7},
    ]

    times, totals, skipped = daily_calories(meals, now)

    assert times == [
        datetime(2026, 10, 25, 0, tzinfo=timezone.utc),
        datetime(2026, 10, 25, 9, tzinfo=timezone.utc),
        datetime(2026, 10, 25, 10, tzinfo=timezone.utc),
        datetime(2026, 10, 25, 11, 30, tzinfo=timezone.utc),
        now,
    ]
    assert totals == [0.0, 10.0, 30.0, 37.0, 37.0]
    assert skipped == 2


@pytest.mark.parametrize("goal", [0, -1, float("inf"), float("nan"), "invalid"])
# Verify calorie goals reject nonpositive or nonfinite values.
def test_valid_goal_rejects_nonpositive_or_nonfinite_values(goal):
    with pytest.raises(ValueError):
        valid_goal(goal)


# Verify the daily graph shows running calories and an optional goal line.
def test_daily_graph_shows_running_calories_and_optional_goal_line():
    figure = Figure()
    axes = figure.add_subplot(111)
    now = datetime(2026, 10, 25, 12, tzinfo=timezone.utc)
    meals = [{"logged_at": "2026-10-25T10:00:00Z", "calories": 500}]

    total, skipped = daily_graph(axes, meals, goal=2000, now=now)

    assert total == 500
    assert skipped == 0
    assert axes.get_title() == "Daily calorie progress - Oct 25, 2026"
    assert axes.get_xlabel() == "Time of day (local)"
    assert axes.get_ylabel() == "Calories (kcal)"
    assert [line.get_label() for line in axes.lines] == [
        "Calories consumed",
        "Goal: 2000 kcal",
    ]
    assert axes.lines[0].get_drawstyle() == "steps-post"


# Verify the daily graph omits the goal line when no goal is set.
def test_daily_graph_omits_goal_line_when_goal_is_not_set():
    axes = Figure().add_subplot(111)

    daily_graph(axes, [], now=datetime(2026, 10, 25, 12, tzinfo=timezone.utc))

    assert [line.get_label() for line in axes.lines] == ["Calories consumed"]
