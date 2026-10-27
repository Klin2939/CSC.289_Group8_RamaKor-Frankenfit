# FrankenFit Manual Testing

These checks complement the automated database tests in
`tests/unit/`, the frontend/backend tests in
`tests/e2e/`, and the Tkinter UI tests in
`tests/ui/`.
Run them from the repository root in a test copy of the project. The commands
below use the project's virtual environment directly, so activation is optional.

## Database setup

```powershell
cd backend
..\.venv\Scripts\python.exe main.py
```

Confirm that `backend/frankenfit.db` is created and that starting the command a
second time does not create duplicate tables or remove existing rows.

## Database checks

1. Create a user with a unique email. Confirm that the user receives an ID.
2. Look up the user by email. Confirm that the name, email, and password hash
   are returned and that plaintext passwords are not stored.
3. Add a meal with 30g protein, 45g carbohydrates, and 10g fat. Confirm that
   the calculated calories are 390.
4. Request the user's meals and today's calorie total. Confirm that the meal
   appears and the total is 390 calories.
5. Add an exercise and two workout logs on different dates. Confirm that the
   exercise list is alphabetized, history is newest first, and the personal
   record is the highest weight.
6. Add an exercise milestone. Confirm that progress starts at 0% and updates
   when a workout reaches a higher weight.
7. Try a workout with zero weight or reps, and a milestone with a zero target.
   Confirm that SQLite rejects each invalid value.

Run the query checks with a temporary database so manual testing does not alter
`backend/frankenfit.db`:

The output should show a created user, one meal with 390 calories, two workout
logs in newest-first order, a 120-pound personal record, and milestone progress
of 80%.

```powershell
cd ..
@'
from datetime import date
from pathlib import Path
import sqlite3

from backend.database import queries

database_path = Path("manual_test.db")
connection = sqlite3.connect(database_path)
connection.execute("PRAGMA foreign_keys = ON")
connection.executescript(Path("backend/database/schema.sql").read_text())
connection.close()

queries.get_connection = lambda: sqlite3.connect(database_path)
user_id = queries.create_user("John Smith", "john@example.com", "manual-hash")
print("Created user:", user_id)
print("Found user:", queries.get_user_by_email("john@example.com"))
queries.add_meal(user_id, "Chicken bowl", 30, 45, 10)
print("Meals:", queries.get_meal_info(user_id))
print("Today's calories:", queries.calculate_calories(user_id, date.today().isoformat()))
exercise_id = queries.add_exercise("Bench press")
queries.add_workout_log(user_id, exercise_id, 100, 8, "2026-09-17")
queries.add_workout_log(user_id, exercise_id, 120, 5, "2026-09-18")
queries.add_milestone(user_id, "exercise", 150, exercise_id)
print("Exercise history:", queries.get_exercise_history(user_id, exercise_id))
print("Personal record:", queries.get_exercise_pr(user_id, exercise_id))
print("Milestone progress:", queries.get_milestone_progress(user_id, exercise_id))
connection = sqlite3.connect(database_path)
connection.close()
database_path.unlink()
'@ | .\.venv\Scripts\python.exe -
```

## Tkinter UI checks

Initialize the database as described above. Start the API in one PowerShell
window:

```powershell
cd backend
..\.venv\Scripts\python.exe -m api.app
```

From the repository root in a second PowerShell window, launch the desktop app:

```powershell
.\.venv\Scripts\python.exe -m frontend.main
```

From the repository root, run the automated Tkinter tests on a machine with a
graphical desktop.

```powershell
.\.venv\Scripts\python.exe -m pytest -m ui
```

With the app open and signed in, verify the following frontend behavior:

1. The homepage's **Calorie Tracker** card opens the tracker form.
2. Enter a meal name and macro amounts, select **Add Meal**, and confirm the
   new meal appears in the list. Use **Refresh** to reload the list.
3. Select **Filter Meals**, search by part of a meal name, or enter nutrient
   minimum/maximum values. Confirm the list shows only matching meals.
   Enter a minimum greater than its maximum and confirm an invalid-filter
   warning appears while the filter dialog remains open.
4. Select **Show All Meals** to restore the full list, then close the filter
   dialog.
5. Select the homepage's **Meal Progress** card. Confirm the Daily Calorie
   Progress page opens and shows a daily calorie goal entry, **Save Goal** and
   **Refresh** buttons, and a Today's Progress placeholder panel. Confirm
   **Home** returns to the dashboard and **Logout** returns to Login.
   These controls are UI scaffolding only; goal saving, refreshing progress,
   and graph display are not implemented.
6. Select **Workout Planner** and confirm it opens the Workout Planner page
   with its exercise and workout controls. **Home** returns to the dashboard.

## API checks

Start the Flask API from the `backend` directory after initializing the database:

```powershell
cd backend
..\.venv\Scripts\python.exe -m api.app
```

In a second terminal, run these commands against `http://127.0.0.1:5000`:

```powershell
curl.exe http://127.0.0.1:5000/health

curl.exe -X POST http://127.0.0.1:5000/register `
   -H "Content-Type: application/json" `
   -d '{"name":"John Smith","email":"john@example.com","password":"testpass"}'

curl.exe -X POST http://127.0.0.1:5000/register `
   -H "Content-Type: application/json" `
   -d '{"name":"John Smith","email":"john@example.com","password":"testpass"}'

curl.exe -X POST http://127.0.0.1:5000/register `
   -H "Content-Type: application/json" `
   -d '{"name":"John Smith","email":"","password":"testpass"}'

curl.exe -X POST http://127.0.0.1:5000/login `
   -H "Content-Type: application/json" `
   -d '{"email":"john@example.com","password":"testpass"}'

curl.exe -X POST http://127.0.0.1:5000/login `
   -H "Content-Type: application/json" `
   -d '{"email":"john@example.com","password":"wrongpass"}'

curl.exe -X POST http://127.0.0.1:5000/login `
   -H "Content-Type: application/json" `
   -d '{"email":"unknown@example.com","password":"testpass"}'
```

Expected results:

| Command | Expected result |
|---|---|
| `GET /health` | `200` and `{"status":"ok"}` |
| First registration command | `201` and a user ID |
| Second registration command | `409` email-already-registered error |
| Registration command with an empty email | `400` with the missing field listed |
| Login command with `testpass` | `200` and the user details |
| Login command with `wrongpass` | `401` with an invalid-credentials error |
| Login command with `unknown@example.com` | `401` with an invalid-credentials error |