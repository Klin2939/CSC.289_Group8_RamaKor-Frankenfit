import sqlite3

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
	assert queries.calculate_calories(user_id, meals[0][6][:10]) == 390.0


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
