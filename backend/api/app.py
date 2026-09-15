from flask import Flask, jsonify, request
import bcrypt
import sqlite3

from database.queries import create_user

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

if __name__ == "__main__":
    app.run(debug=True)