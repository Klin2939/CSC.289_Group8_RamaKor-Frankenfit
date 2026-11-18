import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from backend.database import queries

pytestmark = pytest.mark.unit


# Verify user creation, meal storage, and calorie calculations.
def test_user_and_meal_queries_use_schema(database):
	user_id = queries.create_user(
		"John Smith",
		"john@example.com",
		"hashed-password",
	)

	user = queries.get_user_by_email("john@example.com")
	meal_id = queries.add_meal(user_id, "Chicken bowl", 30, 45, 10)
	meals = queries.get_meal_info(user_id)

	assert user[0] == user_id
	assert user[1:4] == ("John Smith", "john@example.com", "hashed-password")
	assert meal_id == 1
	assert meals[0][1:6] == (
		"Chicken bowl",
		390.0,
		30.0,
		45.0,
		10.0,
	)
	local_day = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
	assert queries.calculate_calories(user_id, local_day) == 390.0


# Verify workout history, personal records, and milestone progress.
def test_exercise_history_pr_and_milestone_progress(database):
	user_id = queries.create_user("John Smith", "john@example.com", "hash")
	exercise_id = queries.add_exercise("Bench press")

	first_log = queries.add_workout_log(user_id, exercise_id, 100, 8, "2026-09-17")
	second_log = queries.add_workout_log(user_id, exercise_id, 120, 5, "2026-09-18")
	milestone_id = queries.add_milestone(user_id, "exercise", 150, exercise_id)

	assert first_log == 1
	assert second_log == 2
	assert milestone_id == 1
	exercise_options = queries.get_exercise_options()
	assert (exercise_id, "Bench press") in exercise_options
	assert exercise_options == sorted(exercise_options, key=lambda item: item[1])
	assert queries.get_exercise_history(user_id, exercise_id) == [
		(120.0, 5, "2026-09-18"),
		(100.0, 8, "2026-09-17"),
	]
	assert queries.get_exercise_pr(user_id, exercise_id) == 120.0
	assert queries.get_milestone_progress(user_id, exercise_id) == {
		"target": 150.0,
		"current": 120.0,
		"percentage": 80.0,
	}


# Verify milestone progress starts at zero before a workout is logged.
def test_milestone_progress_is_zero_before_workout(database):
	user_id = queries.create_user("John Smith", "john@example.com", "hash")
	exercise_id = queries.add_exercise("Squat")
	queries.add_milestone(user_id, "exercise", 200, exercise_id)

	assert queries.get_milestone_progress(user_id, exercise_id) == {
		"target": 200.0,
		"current": 0,
		"percentage": 0.0,
	}


# Verify progress is absent when no matching milestone exists.
def test_milestone_progress_is_none_without_milestone(database):
	user_id = queries.create_user("John Smith", "john@example.com", "hash")
	exercise_id = queries.add_exercise("Row")

	assert queries.get_milestone_progress(user_id, exercise_id) is None


# Verify database constraints and user deletion cascades.
def test_constraints_and_user_cascade_are_enforced(database):
	user_id = queries.create_user("John Smith", "john@example.com", "hash")
	exercise_id = queries.add_exercise("Test Deadlift")
	queries.add_meal(user_id, "Breakfast", 20, 30, 10)
	queries.add_workout_log(user_id, exercise_id, 150, 3, "2026-09-19")

	with sqlite3.connect(database) as connection:
		connection.execute("PRAGMA foreign_keys = ON")
		with pytest.raises(sqlite3.IntegrityError):
			connection.execute(
				"INSERT INTO workout_log "
				"(user_id, exercise_id, weight, reps, workout_date) "
				"VALUES (?, ?, 0, 3, '2026-09-19')",
				(user_id, exercise_id),
			)
		connection.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
		assert connection.execute(
			"SELECT COUNT(*) FROM meal_log WHERE user_id = ?", (user_id,)
		).fetchone()[0] == 0
		assert connection.execute(
			"SELECT COUNT(*) FROM workout_log WHERE user_id = ?", (user_id,)
		).fetchone()[0] == 0
	connection.close()

# Verify that late-night meals count toward the correct Eastern day
def test_calories_use_local_dates(database):
	user_id = queries.create_user("Test User", "test@example.com", "hash")

	meal_id = queries.add_meal(user_id, "Test Meal", 20, 50, 10)

	# Set a fixed UTC timestamp for predictable testing
	with sqlite3.connect(database) as connection:
		connection.execute(
			"UPDATE meal_log SET logged_at = ? WHERE meal_id = ?", ("2026-10-26 03:56:26", meal_id)
		)

	# This UTC timestamp is October 25 in Eastern Time, so it should count toward October 25's calories
	assert queries.calculate_calories(user_id, "2026-10-25") == 370.0
	assert queries.calculate_calories(user_id, "2026-10-26") == 0.0

	meals = queries.get_meal_calorie_history(user_id, "2026-10-25", "2026-10-25")

	assert len(meals) == 1
	assert meals[0]["meal_id"] == meal_id

# Verify the newest calorie goal applies and carries forward
def test_calorie_goal_updates_and_carries_forward(database):
	user_id = queries.create_user("Test User", "test@example.com", "hash")

	first_id = queries.add_milestone(user_id, "calorie", 1800)
	second_id = queries.add_milestone(user_id, "calorie", 2000)

	# Give the goals predictable timestamps
	with sqlite3.connect(database) as connection:
		connection.execute(
			"UPDATE milestones SET created_at = ? WHERE milestone_id = ?",
			("2026-10-25 18:00:00", first_id),
		)

		connection.execute(
			"UPDATE milestones SET created_at = ? WHERE milestone_id = ?",
			("2026-10-25 19:00:00", second_id),
		)
	
	with sqlite3.connect(database) as connection:
		milestones = connection.execute(
			"""
			SELECT milestone_id, user_id, milestone_type,
				target_value, created_at
			FROM milestones
			ORDER BY milestone_id
			"""
		).fetchall()	

	# Before any goal was created
	assert queries.get_daily_calorie_goal(user_id, "2026-10-24") is None

	# The latest goal should win
	assert queries.get_daily_calorie_goal(user_id, "2026-10-25") == 2000.0

	# The goal should carry forward
	assert queries.get_daily_calorie_goal(user_id, "2026-10-26") == 2000.0

# Verify that the applications default calendar timezone is Eastern
def test_default_timezone_is_eastern():
	day = "2026-10-25"
	timezone_name = "America/New_York"

	expected_bounds = ("2026-10-25 04:00:00", "2026-10-26 04:00:00")

	# Explicitly request Eastern Time
	assert queries.get_utc_day_bounds(day, timezone_name=timezone_name) == expected_bounds

	# Verify that the default also uses Eastern Time
	assert queries.get_utc_day_bounds(day) == expected_bounds

def test_eastern_daylight_saving_transition():
	# November 1, 2026 is the fall DST transition
	bounds = queries.get_utc_day_bounds("2026-11-01", timezone_name="America/New_York")

	assert bounds == ("2026-11-01 04:00:00", "2026-11-02 05:00:00")
	                              

# Verify that workout history can be filtered by date
def test_exercise_history_date_filtering(database):
    user_id = queries.create_user("Test User", "test@example.com", "hash")
    exercise_id = queries.add_exercise("Bench press")

    # Add workouts on three different dates
    queries.add_workout_log(user_id, exercise_id, 100, 8, "2026-11-01")
    queries.add_workout_log(user_id, exercise_id, 120, 6, "2026-11-05")
    queries.add_workout_log(user_id, exercise_id, 140, 4, "2026-11-09")

    # No dates: return every workout, newest first
    assert queries.get_exercise_history(user_id, exercise_id) == [
        (140.0, 4, "2026-11-09"),
        (120.0, 6, "2026-11-05"),
        (100.0, 8, "2026-11-01")
    ]

    # Both dates: return only workouts in the range
    assert queries.get_exercise_history(
        user_id, exercise_id, "2026-11-03", "2026-11-07"
    ) == [
        (120.0, 6, "2026-11-05")
    ]

    # Start date only
    assert len(queries.get_exercise_history(
        user_id, exercise_id, start_date="2026-11-05"
    )) == 2

    # End date only
    assert len(queries.get_exercise_history(
        user_id, exercise_id, end_date="2026-11-05"
    )) == 2

    # No workouts in the requested range
    assert queries.get_exercise_history(
        user_id, exercise_id, "2026-11-10", "2026-11-15"
    ) == []

# Verify that workout goals are retrieved independently for each user and exercise
# and that the newest goal takes precedence.
def test_workout_goal_retrieval(database):
	user_id = queries.create_user("Test User", "test@example.com", "hash")
	other_user_id = queries.create_user("Other User", "other@example.com", "hash")

	bench_id = queries.add_exercise("Bench press")	
	squat_id = queries.add_exercise("Squat")

	# No goal has been set yet
	assert queries.get_workout_goal(user_id, bench_id) is None

	# Create initial workout goals
	first_id = queries.add_milestone(user_id, "exercise", 150, bench_id)
	queries.add_milestone(user_id, "exercise", 200, squat_id)
	queries.add_milestone(other_user_id, "exercise", 300, bench_id)

	# Verify that each goal is retrieved independently
	assert queries.get_workout_goal(user_id, bench_id) == 150.0
	assert queries.get_workout_goal(user_id, squat_id) == 200.0
	assert queries.get_workout_goal(other_user_id, bench_id) == 300.0

	# Set a new bench press goal
	second_id = queries.add_milestone(user_id, "exercise", 125, bench_id)

	# Give both goals the same timestamp to test the ID tiebreaker
	with sqlite3.connect(database) as connection:
		connection.execute(
			"UPDATE milestones SET created_at = ? WHERE milestone_id IN (?, ?)",
			("2026-11-16 18:00:00", first_id, second_id),
		)

	# The newest goal should take precedence
	assert queries.get_workout_goal(user_id, bench_id) == 125.0

	# Other goals should remain unaffected
	assert queries.get_workout_goal(user_id, squat_id) == 200.0
	assert queries.get_workout_goal(other_user_id, bench_id) == 300.0


# Verify milestone insertion rolls back and closes the database after an error.
def test_add_milestone_rolls_back_and_closes_after_database_error(monkeypatch):
	class ConnectionWithFailure:
		def __init__(self):
			self.rolled_back = False
			self.closed = False

		def execute(self, *_args):
			raise sqlite3.IntegrityError("invalid milestone")

		def rollback(self):
			self.rolled_back = True

		def close(self):
			self.closed = True

	connection = ConnectionWithFailure()
	monkeypatch.setattr(queries, "get_connection", lambda: connection)

	with pytest.raises(sqlite3.IntegrityError, match="invalid milestone"):
		queries.add_milestone(1, "exercise", 100, 1)

	assert connection.rolled_back
	assert connection.closed