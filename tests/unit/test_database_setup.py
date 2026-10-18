import sqlite3

import pytest

from backend.database.connection import get_connection
from backend.database.initialize_db import initialize_database

pytestmark = pytest.mark.unit


# Verify database connections enable SQLite foreign-key enforcement.
def test_get_connection_enables_foreign_keys(tmp_path):
    connection = get_connection(tmp_path / "connection_test.db")

    assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    connection.close()


# Verify database initialization creates every table from the schema.
def test_initialize_database_creates_schema(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    initialize_database()
    initialize_database()

    connection = sqlite3.connect("frankenfit.db")
    tables = {
        row[0]
        for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
    }
    connection.close()

    assert {"users", "meal_log", "exercise", "workout_log", "milestones"} <= tables
    with sqlite3.connect("frankenfit.db") as connection:
        workout_log_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(workout_log)")
        }
        exercises = connection.execute(
            "SELECT exercise_id, exercise_name FROM exercise ORDER BY exercise_name"
        ).fetchall()
    assert "workout_type" in workout_log_columns
    assert len(exercises) == 20
    assert all(exercise_id > 0 for exercise_id, _ in exercises)
    exercise_names = {exercise_name for _, exercise_name in exercises}
    assert {
        "Barbell Bench Press",
        "Barbell Row",
        "Barbell Squat",
        "Bicep Curl",
        "Deadlift",
        "Dumbbell Bench Press",
        "Dumbbell Lateral Raise",
        "Dumbbell Row",
        "Dumbbell Shoulder Press",
        "Overhead Press",
    } <= exercise_names
    assert {
        "Bodyweight Squat",
        "Burpee",
        "Chin-Up",
        "Dip",
        "Glute Bridge",
        "Hanging Leg Raise",
        "Lunge",
        "Plank",
        "Pull-Up",
        "Push-Up",
    } <= exercise_names


# Verify initialization adds the workout type to existing databases without
# removing prior workout records, and remains safe to run more than once.
def test_initialize_database_migrates_existing_workout_log(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    database_path = tmp_path / "frankenfit.db"
    with sqlite3.connect(database_path) as connection:
        connection.executescript(
            """
            CREATE TABLE users (user_id INTEGER PRIMARY KEY);
            CREATE TABLE exercise (
                exercise_id INTEGER PRIMARY KEY,
                exercise_name TEXT NOT NULL UNIQUE
            );
            CREATE TABLE workout_log (
                workout_id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                exercise_id INTEGER NOT NULL,
                weight REAL NOT NULL,
                reps INTEGER NOT NULL,
                workout_date DATE NOT NULL
            );
            INSERT INTO users VALUES (1);
            INSERT INTO exercise VALUES (1, 'Bench Press');
            INSERT INTO workout_log
                (workout_id, user_id, exercise_id, weight, reps, workout_date)
            VALUES (1, 1, 1, 100, 8, '2026-10-01');
            """
        )

    initialize_database()
    initialize_database()

    with sqlite3.connect(database_path) as connection:
        columns = [
            row[1]
            for row in connection.execute("PRAGMA table_info(workout_log)")
        ]
        workout = connection.execute(
            "SELECT workout_id, workout_type FROM workout_log"
        ).fetchone()

    assert columns.count("workout_type") == 1
    assert workout == (1, None)