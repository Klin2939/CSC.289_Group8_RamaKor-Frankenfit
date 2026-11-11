from datetime import date

import pytest
from matplotlib.figure import Figure

from frontend.Deadlift_Graph import (
    daily_deadlift_weights,
    deadlift_graph,
    last_30_days,
    valid_deadlift_goal,
)

pytestmark = pytest.mark.unit


def test_daily_deadlift_weights_totals_matching_workouts_and_skips_invalid_rows():
    now = date(2026, 10, 25)
    workouts = [
        {
            "workout_name": "Deadlift",
            "workout_date": "2026-10-25",
            "weight": 100,
        },
        {
            "workout_name": "  BARBELL DEADLIFT ",
            "workout_date": "2026-10-25",
            "weight": 50,
        },
        {
            "workout_name": "Squat",
            "workout_date": "2026-10-25",
            "weight": 200,
        },
        {
            "workout_name": "Deadlift",
            "workout_date": "2026-10-24",
            "weight": float("inf"),
        },
        {
            "workout_name": "Deadlift",
            "workout_date": "invalid",
            "weight": 80,
        },
    ]

    days, totals, skipped = daily_deadlift_weights(workouts, now)

    assert days == last_30_days(now)
    assert totals[-1] == 150
    assert totals[-2] == 0
    assert skipped == 2


@pytest.mark.parametrize("goal", [0, -1, float("inf"), float("nan"), "invalid", True])
def test_valid_deadlift_goal_rejects_nonpositive_or_nonfinite_values(goal):
    with pytest.raises(ValueError):
        valid_deadlift_goal(goal)


def test_deadlift_graph_shows_daily_totals_and_optional_goal():
    axes = Figure().add_subplot(111)
    now = date(2026, 10, 25)
    workouts = [
        {
            "workout_name": "Deadlift",
            "workout_date": "2026-10-25",
            "weight": 225,
        },
    ]

    today_total, skipped = deadlift_graph(axes, workouts, goal=500, now=now)

    assert today_total == 225
    assert skipped == 0
    assert axes.get_title() == "Deadlift Progress - Last 30 Days"
    assert axes.get_xlabel() == "Date"
    assert axes.get_ylabel() == "Sum of logged weights (lbs)"
    assert [line.get_label() for line in axes.lines] == [
        "Daily logged deadlift weight",
        "Daily total goal: 500 lbs",
    ]
