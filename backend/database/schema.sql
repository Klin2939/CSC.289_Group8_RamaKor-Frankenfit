PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    age INTEGER,
    weight REAL,
    height REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS meal_log(
    meal_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    meal_name TEXT,
    calories REAL NOT NULL,
    protein_grams REAL NOT NULL,
    carbs_grams REAL NOT NULL,
    fat_grams REAL NOT NULL,
    logged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS exercise (
    exercise_id INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_name TEXT NOT NULL UNIQUE
);

INSERT OR IGNORE INTO exercise (exercise_name) VALUES
    ('Barbell Bench Press'),
    ('Barbell Row'),
    ('Barbell Squat'),
    ('Bicep Curl'),
    ('Deadlift'),
    ('Dumbbell Bench Press'),
    ('Dumbbell Lateral Raise'),
    ('Dumbbell Row'),
    ('Dumbbell Shoulder Press'),
    ('Overhead Press'),
    ('Bodyweight Squat'),
    ('Burpee'),
    ('Chin-Up'),
    ('Dip'),
    ('Glute Bridge'),
    ('Hanging Leg Raise'),
    ('Lunge'),
    ('Plank'),
    ('Pull-Up'),
    ('Push-Up');

CREATE TABLE IF NOT EXISTS workout_log(
    workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    exercise_id INTEGER NOT NULL,
    workout_type TEXT,
    weight REAL NOT NULL CHECK(weight > 0),
    reps INTEGER NOT NULL CHECK(reps > 0),
    workout_date DATE NOT NULL,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    FOREIGN KEY (exercise_id)
        REFERENCES exercise(exercise_id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS milestones(
    milestone_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    exercise_id INTEGER,
    -- Diet or exercise milestone
    milestone_type TEXT NOT NULL,
    target_value REAL NOT NULL CHECK(target_value > 0),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,
        
    FOREIGN KEY (exercise_id)
        REFERENCES exercise(exercise_id)
        ON DELETE CASCADE
);