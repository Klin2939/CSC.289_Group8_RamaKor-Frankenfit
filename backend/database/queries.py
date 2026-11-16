from .connection import get_connection
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

# Add a new user and return the generated user ID.
def create_user(name, email, password_hash, age=None, weight=None, height=None):
    connection = get_connection()
    cursor = connection.execute(
        """
        INSERT INTO users (name, email, password_hash, age, weight, height) 
        VALUES (?, ?, ?, ?, ?, ?)
        """, 
        (name, email, password_hash, age, weight, height)
    )
    connection.commit()
    user_id = cursor.lastrowid
    connection.close()

    return user_id

# Find one user by their unique email address.
def get_user_by_email(email):
    connection = get_connection()
    user = connection.execute(
        "SELECT * FROM users WHERE email = ?", 
        (email,)
    ).fetchone()
    connection.close()

    return user

# Add a meal and calculate its calories from the macronutrients.
def add_meal(user_id, meal_name, protein, carbs, fat):
    calories = (protein * 4) + (carbs * 4) + (fat * 9)

    connection = get_connection()

    try: 
        cursor = connection.execute(
            """
            INSERT INTO meal_log (user_id, meal_name, calories, protein_grams, carbs_grams, fat_grams) 
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, meal_name, calories, protein, carbs, fat)
        )
        connection.commit()
        meal_id = cursor.lastrowid
        
        return meal_id

    except:
        connection.rollback()
        raise

    finally:
        connection.close() # Make sure to close the connection in the finally block to ensure it always gets closed, even if an error occurs.

# Return a user's meals, newest meals first.
def get_meal_info(user_id):
    connection = get_connection()
    meals = connection.execute(
        """
        SELECT meal_id, meal_name, calories, protein_grams, carbs_grams, fat_grams, logged_at
        FROM meal_log 
        WHERE user_id = ?
        ORDER BY logged_at DESC
        """, 
        (user_id,)
    ).fetchall()
    connection.close()

    return meals

# Calculate a user's total meal calories for a date.
def calculate_calories(user_id, date):
    # Get the UTC boundaries for the requested local day
    start_utc, end_utc = get_utc_day_bounds(date)
    
    connection = get_connection()

    try:
        result = connection.execute(
            """
            SELECT COALESCE(SUM(calories), 0)
            FROM meal_log 
            WHERE user_id = ? 
            AND logged_at >= ?
            AND logged_at < ?
            """, 
            (user_id, start_utc, end_utc)
        ).fetchone()

        return result[0]
    
    finally:
        connection.close()

# Add an exercise and return the generated exercise ID.
def add_exercise(exercise_name):
    connection = get_connection()
    cursor = connection.execute(
        """
        INSERT INTO exercise (exercise_name)
        VALUES (?)
        """,
        (exercise_name,)
    )
    connection.commit()
    exercise_id = cursor.lastrowid
    connection.close()

    return exercise_id

# Return all available exercises in alphabetical order.
def get_exercise_options():
    connection = get_connection()
    exercises = connection.execute(
        """
        SELECT exercise_id, exercise_name
        FROM exercise
        ORDER BY exercise_name
        """
    ).fetchall()
    connection.close()

    return exercises

# Record a workout and return the generated workout log ID.
def add_workout_log(user_id, exercise_id, weight, reps, workout_date, workout_type=None):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO workout_log
            (user_id, exercise_id, weight, reps, workout_date, workout_type)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, exercise_id, weight, reps, workout_date, workout_type)
        )

        connection.commit()
        workout_log_id = cursor.lastrowid
        return workout_log_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()  # Ensure the connection is closed even if an error occurs.

# Return all workouts logged by a specific user, ordered by date, newest first.
def get_user_workouts(user_id):
    connection = get_connection()

    try:
        workouts = connection.execute(
            """
            SELECT exercise.exercise_name, workout_log.weight, workout_log.reps, workout_log.workout_date, workout_log.workout_type
            FROM workout_log
            JOIN exercise ON workout_log.exercise_id = exercise.exercise_id
            WHERE workout_log.user_id = ?
            ORDER BY workout_log.workout_date DESC
            """,
            (user_id,)
        ).fetchall()

        workout_objects = []

        for workout in workouts:
            workout_objects.append({
                "workout_name": workout[0],
                "weight": workout[1],
                "reps": workout[2],
                "workout_date": workout[3],
                "workout_type": workout[4]
            })

        return workout_objects

    finally:
        connection.close()  # Ensure the connection is closed even if an error occurs.

# Return a user's workout history for one exercise.
def get_exercise_history(user_id, exercise_id, start_date=None, end_date=None):
    connection = get_connection()

    try:
        query = """
            SELECT weight, reps, workout_date
            FROM workout_log
            WHERE user_id = ? 
            AND exercise_id = ?
        """
        params = [user_id, exercise_id]

        if start_date is not None:
            query += " AND workout_date >= ?"
            params.append(start_date)

        if end_date is not None:
            query += " AND workout_date <= ?"
            params.append(end_date)

        query += " ORDER BY workout_date DESC"

        history = connection.execute(query, params).fetchall()

        return history
    
    finally:
        connection.close()  # Ensure the connection is closed even if an error occurs.

# Return the highest recorded weight for one exercise.
def get_exercise_pr(user_id, exercise_id):
    connection = get_connection()
    best = connection.execute(
        """
        SELECT MAX(weight)
        FROM workout_log
        WHERE user_id = ? 
        AND exercise_id = ?
        """,
        (user_id, exercise_id)
    ).fetchone()
    connection.close()

    return best[0]

# Add a milestone and return the generated milestone ID.
def add_milestone(user_id, milestone_type, target_value, exercise_id=None):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO milestones
            (user_id, exercise_id, milestone_type, target_value)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, exercise_id, milestone_type, target_value)
        )
        connection.commit()
        milestone_id = cursor.lastrowid

        return milestone_id

    except Exception:
        connection.rollback()
        raise

    finally: 
        connection.close()  # Ensure the connection is closed even if an error occurs.

# Calculate progress toward an exercise milestone.
def get_milestone_progress(user_id, exercise_id):
    connection = get_connection()
    progress = connection.execute(
        """
        SELECT
            milestones.target_value,
            MAX(workout_log.weight)
        FROM milestones
        LEFT JOIN workout_log
            ON workout_log.user_id = milestones.user_id
            AND workout_log.exercise_id = milestones.exercise_id
        WHERE milestones.user_id = ?
        AND milestones.exercise_id = ?
        AND milestones.milestone_type = 'exercise'
        GROUP BY milestones.milestone_id
        """,
        (user_id, exercise_id)
    ).fetchone()
    connection.close()
    if progress is None:
        return None
    target, current = progress

    if current is None:
        current = 0

    return {
        "target": target,
        "current": current,
        "percentage": (current / target) * 100
    }

# Return the most recently saved goal for an exercise
def get_workout_goal(user_id, exercise_id):
    connection = get_connection()

    try:
        goal = connection.execute(
            """
            SELECT target_value
            FROM milestones
            WHERE user_id = ? AND exercise_id = ? AND milestone_type = 'exercise'
            ORDER BY created_at DESC, milestone_id DESC
            LIMIT 1
            """,
            (user_id, exercise_id)
        ).fetchone()

        if goal is None:
            return None

        return goal[0]

    finally:
        connection.close()  # Ensure the connection is closed even if an error occurs.

def get_daily_calorie_goal(user_id, day):
    # Find the end of the requested local day in UTC
    _, end_utc = get_utc_day_bounds(day)

    connection = get_connection()

    try:
        goal = connection.execute(
            """
            SELECT target_value
            FROM milestones
            WHERE user_id = ? AND milestone_type = 'calorie' AND created_at < ?
            ORDER BY created_at DESC, milestone_id DESC
            LIMIT 1
            """,
            (user_id, end_utc)
        ).fetchone()

        if goal is None:
            return None

        return goal[0]

    finally:
        connection.close()  # Ensure the connection is closed even if an error occurs.

# Return daily calorie totals and goals for a date range
def get_calorie_progress(user_id, start_date, end_date):
    start = date.fromisoformat(start_date)
    end = date.fromisoformat(end_date)

    if start > end:
        raise ValueError("Start date cannot be after end date.")

    progress = []
    current_date = start

    while current_date <= end:
        day = current_date.isoformat()

        calories = calculate_calories(user_id, day)
        goal = get_daily_calorie_goal(user_id, day)

        progress.append({
            "date": day,
            "calories_consumed": calories,
            "calorie_goal": goal
        })

        current_date += timedelta(days=1)

    return progress

# Retrieve individual meals and their timestamps for a date range
def get_meal_calorie_history(user_id, start_date, end_date):
    # Get UTC boundaries for the requested local date range
    start_utc, _ = get_utc_day_bounds(start_date)
    _, end_utc = get_utc_day_bounds(end_date)

    connection = get_connection()

    try:
        meals = connection.execute(
            """
            SELECT meal_id, meal_name, calories, logged_at
            FROM meal_log
            WHERE user_id = ? AND logged_at >= ? AND logged_at < ?
            ORDER BY logged_at ASC, meal_id ASC
            """,
            (user_id, start_utc, end_utc)
        ).fetchall()

        meal_objects = []

        for meal in meals:
            meal_objects.append({
                "meal_id": meal[0],
                "meal_name": meal[1],
                "calories": meal[2],
                "logged_at": meal[3]
            })

        return meal_objects

    finally:
        connection.close()

# Convert a local calendar day into its UTC start and end times
def get_utc_day_bounds(day, timezone_name="America/New_York"):
    if isinstance(day, str):
        day = date.fromisoformat(day)

    local_timezone = ZoneInfo(timezone_name)

    start_local = datetime.combine(day, time.min, tzinfo=local_timezone)
    end_local = datetime.combine(day + timedelta(days=1), time.min, tzinfo=local_timezone)

    start_utc = start_local.astimezone(timezone.utc)
    end_utc = end_local.astimezone(timezone.utc)

    return (start_utc.strftime("%Y-%m-%d %H:%M:%S"), end_utc.strftime("%Y-%m-%d %H:%M:%S"))