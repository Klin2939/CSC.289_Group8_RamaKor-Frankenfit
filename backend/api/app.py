from flask import Flask, jsonify, request
import bcrypt
import sqlite3

from database.queries import (
    create_user, 
    get_user_by_email,
    add_meal,
    get_meal_info,
    calculate_calories,
    get_exercise_options,
    add_workout_log,
    get_exercise_history,
    get_user_workouts
)

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify({"status":"ok"}), 200

@app.post("/register")
def register():
    # Data request formed this way to avoid exceptions from receiving no JSON
    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password")

    # Keep track of fields in case any are missing to display error
    fields = {
        "name": name,
        "email": email,
        "password": password
    }
    missing = [field for field, value in fields.items() if not value]

    if missing:
        return jsonify({"error": "Missing required fields", "missing": missing}), 400

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:
        user_id = create_user(name, email, password_hash)

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Email is already registered"
        }), 409

    return jsonify({
        "message": "User registered successfully",
        "user_id": user_id
    }), 201

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    # Sanitizing email makes it easier to check for matches
    email = data.get("email", "").strip().lower()
    password = data.get("password")

    fields = {
        "email": email,
        "password": password
    }

    missing = [field for field, value in fields.items() if not value]

    if missing:
        return jsonify({
            "error": "Missing required fields",
            "missing": missing
        }), 400

    user = get_user_by_email(email)

    if user is None:
        return jsonify({"error": "Invalid email or password"}), 401

    password_matches = bcrypt.checkpw(
        password.encode("utf-8"),
        user[3].encode("utf-8")
    )

    if not password_matches:
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({
        "message": "Login successful",
        "user_id": user[0],
        "name": user[1],
        "email": user[2]
    }), 200

@app.post("/meals")
def create_meal():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    meal_name = data.get("meal_name", "").strip()
    protein = data.get("protein")
    carbs = data.get("carbs")
    fat = data.get("fat") 

    # Keep track of required fields in case any are missing to display error
    fields = {
        "user_id": user_id,
        "protein": protein,
        "carbs": carbs,
        "fat": fat
    }
    missing = [field for field, value in fields.items() if value is None]

    if missing:
        return jsonify({"error": "Missing required fields", "missing": missing}), 400

    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return jsonify({
        "error": "user_id must be a positive integer"
        }), 400

    # Keep track of nutrients in case any are negative or not numbers to display error
    nutrients = {
        "protein": protein,
        "carbs": carbs,
        "fat": fat
    }

    invalid_nutrients = [
        nutrient
        for nutrient, value in nutrients.items()
        if not isinstance(value, (int, float)) or value < 0
    ]

    if invalid_nutrients:
        return jsonify({
            "error": "Nutrients must be non-negative numbers",
            "invalid": invalid_nutrients
        }), 400

    try:
        meal_id = add_meal(user_id, meal_name, protein, carbs, fat)
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "User ID not found. Please ensure the user_id is valid."
        }), 404

    return jsonify({
        "message": "Meal added successfully",
        "meal_id": meal_id
    }), 201

@app.get("/meals/<int:user_id>")
def get_meals(user_id):
    meals = get_meal_info(user_id)

    meal_objects = []

    for meal in meals:
        meal_objects.append({
            "meal_id": meal[0],
            "meal_name": meal[1],
            "calories": meal[2],
            "protein": meal[3],
            "carbs": meal[4],
            "fat": meal[5],
            "logged_at": meal[6]
        })

    return jsonify(meal_objects), 200

@app.get("/exercises")
def get_exercises():
    exercises = get_exercise_options()

    exercise_objects = []

    for exercise in exercises:
        exercise_objects.append({
            "exercise_id": exercise[0],
            "exercise_name": exercise[1]
        })

    return jsonify(exercise_objects), 200

@app.post("/workouts")
def create_workout():
    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id")
    exercise_id = data.get("exercise_id")
    weight = data.get("weight")
    reps = data.get("reps")
    workout_date = data.get("workout_date")
    workout_type = data.get("workout_type")  # Can be None; don't check for missing since it's optional

    fields = {
        "user_id": user_id,
        "exercise_id": exercise_id,
        "weight": weight,
        "reps": reps,
        "workout_date": workout_date
    }

    missing = [field for field, value in fields.items() if value is None]

    if missing:
        return jsonify({"error": "Missing required fields", "missing": missing}), 400

    if not isinstance(user_id, int) or isinstance(user_id, bool) or user_id <= 0:
        return jsonify({
            "error": "user_id must be a positive integer"
        }), 400

    if not isinstance(exercise_id, int) or isinstance(exercise_id, bool) or exercise_id <= 0:
        return jsonify({
        "error": "exercise_id must be a positive integer"
    }), 400

    if (not isinstance(weight, (int, float)) or isinstance(weight, bool) or weight <= 0):
        return jsonify({
            "error": "weight must be a positive number"
        }), 400

    if (not isinstance(reps, int) or isinstance(reps, bool) or reps <= 0):
        return jsonify({
            "error": "reps must be a positive integer"
        }), 400

    if workout_type is not None and not isinstance(workout_type, str):
        return jsonify({
            "error": "workout_type must be a string if provided"
        }), 400

    try:
        workout_log_id = add_workout_log(user_id, exercise_id, weight, reps, workout_date, workout_type)
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "User ID or Exercise ID not found. Please ensure the IDs are valid."
        }), 404

    return jsonify({
        "message": "Workout created successfully",
        "workout_log_id": workout_log_id
    }), 201

@app.get("/workouts/<int:user_id>")
def get_all_workouts(user_id):
    workouts = get_user_workouts(user_id)
    return jsonify(workouts), 200

@app.get("/workouts/<int:user_id>/exercises/<int:exercise_id>")
def get_workout_history(user_id, exercise_id):
    history = get_exercise_history(user_id, exercise_id)

    workout_objects = []

    for workout in history:
        workout_objects.append({
            "weight": workout[0],
            "reps": workout[1],
            "workout_date": workout[2]
        })

    return jsonify(workout_objects), 200

if __name__ == "__main__":
    app.run(debug=True)