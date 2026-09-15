from flask import Flask, jsonify, request
import bcrypt
import sqlite3

from database.queries import create_user, get_user_by_email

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

if __name__ == "__main__":
    app.run(debug=True)