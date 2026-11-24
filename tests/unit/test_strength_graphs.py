from datetime import date, datetime

import pytest
from matplotlib.figure import Figure

from frontend.Bench_Graph import (
    best_1RM_per_day,
    bench_graph,
    date_range,
    estimated_1RM,
    valid_goal,
)
from frontend.Deadlift_Graph import (
    daily_deadlift_weights,
    deadlift_graph,
    last_30_days as deadlift_last_30_days,
    valid_deadlift_goal,
)
from frontend.Squat_Graph import (
    daily_squat_weights,
    last_30_days,
    squat_graph,
    valid_squat_goal,
)

pytestmark = pytest.mark.unit


# Verify bench graph helpers select the best valid lift and count bad rows.
def test_bench_graph_helpers_select_best_valid_lift_and_count_bad_rows():
    days = date_range(date(2026, 10, 25), days=3)
    workouts = [
        {"workout_name": "Barbell Bench Press", "workout_date": "2026-10-24", "weight": 100, "reps": 5},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 90, "reps": 5},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 100, "reps": 3},
        {"workout_name": "Bench Press", "workout_date": "invalid", "weight": 100, "reps": 5},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 0, "reps": 5},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 100, "reps": 0},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": float("inf"), "reps": 5},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 100},
        {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": None, "reps": 5},
    ]

    best, skipped = best_1RM_per_day(workouts, "Bench Press", days)

    assert best[date(2026, 10, 25)] == pytest.approx(100)
    assert skipped == 6
    assert estimated_1RM(125, 1) == 125
    assert estimated_1RM(100, 5) == pytest.approx(116.6666667)
    with pytest.raises(ValueError, match="greater than zero"):
        estimated_1RM(100, 0)


@pytest.mark.parametrize("goal", [0, -1, float("inf"), float("nan"), "invalid"])
# Verify bench goals reject invalid values.
def test_bench_goal_rejects_invalid_values(goal):
    with pytest.raises((ValueError, OverflowError)):
        valid_goal(goal)


# Verify bench graphs handle empty data, optional goals, and bad records.
def test_bench_graph_handles_empty_data_optional_goal_and_bad_records():
    axes = Figure().add_subplot(111)
    assert valid_goal(None) is None
    assert valid_goal("150") == 150

    best, skipped = bench_graph(
        axes,
        [
            {"workout_name": "Bench Press", "workout_date": "2026-10-25", "weight": 100, "reps": 5},
            {"workout_name": "Bench Press", "workout_date": "bad-date", "weight": 100, "reps": 5},
        ],
        "Bench Press",
        now=date(2026, 10, 25),
        days=3,
    )

    assert best == pytest.approx(100)
    assert skipped == 1
    assert axes.get_title() == "Bench Press Highest Weight (Last 3 Days)"
    assert [line.get_label() for line in axes.lines] == ["Daily highest weight"]
    assert axes.get_ylim() == (0, 150)
    assert len(axes.lines[0].get_xdata()) == 3
    assert len(axes.collections) == 1
    assert axes.collections[0].get_label() == "30-day highest"


# Verify squat graph helpers include zero days and reject invalid workouts.
def test_squat_graph_helpers_include_zero_days_and_reject_invalid_workouts():
    now = datetime(2026, 10, 25, 12)
    days = last_30_days(now)
    assert days[0] == date(2026, 9, 26)
    assert days[-1] == date(2026, 10, 25)

    result_days, totals, skipped = daily_squat_weights(
        [
            {"workout_name": " Squat ", "workout_date": "2026-10-25", "weight": 100, "reps": 5},
            {"workout_name": "BARBELL SQUAT", "workout_date": "2026-10-25", "weight": 50, "reps": 1},
            {"workout_name": "Deadlift", "workout_date": "2026-10-25", "weight": 200},
            {"workout_name": "Squat", "workout_date": "invalid", "weight": 80},
            {"workout_name": "Squat", "workout_date": "2026-10-25", "weight": True, "reps": 5},
            {"workout_name": "Squat", "workout_date": "2026-10-25", "weight": float("inf"), "reps": 5},
            {"workout_name": "Squat", "workout_date": "2026-10-25"},
            {"workout_name": "Squat", "workout_date": "2026-10-25", "weight": 10**400},
        ],
        now,
    )

    assert result_days == days
    assert totals[-1] == 100
    assert totals[0] == 0
    assert skipped == 5


@pytest.mark.parametrize("goal", [0, -1, float("inf"), float("nan"), "invalid", True])
# Verify squat goals reject invalid values.
def test_squat_goal_rejects_invalid_values(goal):
    with pytest.raises((ValueError, OverflowError)):
        valid_squat_goal(goal)


# Verify squat graphs draw daily totals with or without a goal.
def test_squat_graph_draws_daily_totals_with_or_without_goal():
    axes = Figure().add_subplot(111)
    assert valid_squat_goal(None) is None
    assert valid_squat_goal("200") == 200

    total, skipped = squat_graph(
        axes,
        [{"workout_name": "Squat", "workout_date": "2026-10-25", "weight": 120, "reps": 1}],
        goal=300,
        now=date(2026, 10, 25),
    )

    assert total == 120
    assert skipped == 0
    assert axes.get_title() == "Squat Progress - Last 30 Days"
    assert [line.get_label() for line in axes.lines] == [
        "Daily highest weight",
        "Weight goal",
    ]
    assert len(axes.collections) == 1
    assert axes.collections[0].get_label() == "30-day highest"
    assert axes.lines[0].get_marker() == "None"
    assert axes.get_ylim() == (0, 345)


# Verify daily deadlift weights total matching workouts and skip invalid rows.
def test_daily_deadlift_weights_totals_matching_workouts_and_skips_invalid_rows():
    now = date(2026, 10, 25)
    workouts = [
        {
            "workout_name": "Deadlift",
            "workout_date": "2026-10-25",
            "weight": 100,
            "reps": 3,
        },
        {
            "workout_name": "  BARBELL DEADLIFT ",
            "workout_date": "2026-10-25",
            "weight": 50,
            "reps": 1,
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

    assert days == deadlift_last_30_days(now)
    assert totals[-1] == 100
    assert totals[-2] == 0
    assert skipped == 2


@pytest.mark.parametrize(
    "goal",
    [0, -1, float("inf"), float("nan"), "invalid", True],
)
# Verify deadlift goals reject nonpositive or nonfinite values.
def test_valid_deadlift_goal_rejects_nonpositive_or_nonfinite_values(goal):
    with pytest.raises(ValueError):
        valid_deadlift_goal(goal)


# Verify deadlift graphs show daily totals and an optional goal.
def test_deadlift_graph_shows_daily_totals_and_optional_goal():
    axes = Figure().add_subplot(111)
    now = date(2026, 10, 25)
    workouts = [
        {
            "workout_name": "Deadlift",
            "workout_date": "2026-10-25",
            "weight": 225,
            "reps": 1,
        },
    ]

    today_total, skipped = deadlift_graph(axes, workouts, goal=500, now=now)

    assert today_total == 225
    assert skipped == 0
    assert axes.get_title() == "Deadlift Progress - Last 30 Days"
    assert axes.get_xlabel() == "Date"
    assert axes.get_ylabel() == "Highest Weight (lbs)"
    assert [line.get_label() for line in axes.lines] == [
        "Daily highest weight",
        "Weight goal",
    ]
    assert len(axes.collections) == 1
    assert axes.collections[0].get_label() == "30-day highest"
    assert axes.lines[0].get_marker() == "None"
    assert axes.get_ylim() == (0, 575)
