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
5. Add a calorie goal, then request calorie progress for a range of dates.
   Confirm that each returned date has a calorie total and that the newest goal
   carries forward.
6. Request meal calorie history for a date range. Confirm that meals near
   midnight are grouped by their America/New_York calendar date.
7. Add an exercise and two workout logs on different dates. Confirm that the
   exercise list is alphabetized, history is newest first, and the personal
   record is the highest weight.
8. Add an exercise milestone. Confirm that progress starts at 0% and updates
   when a workout reaches a higher weight.
9. Try a workout with zero weight or reps, and a milestone with a zero target.
   Confirm that SQLite rejects each invalid value.

Run the query checks with a temporary database so manual testing does not alter
`backend/frankenfit.db`:

The output should show a created user, one meal with 390 calories, two workout
logs in newest-first order, a 120-pound personal record, and milestone progress
of 80%.

```powershell
cd ..
@'
from datetime import datetime
from pathlib import Path
import sqlite3
from zoneinfo import ZoneInfo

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
eastern_today = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
print("Today's calories:", queries.calculate_calories(user_id, eastern_today))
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
   Progress page opens. Enter a positive calorie goal and select **Save Goal**;
   confirm the goal is saved and the target line and progress text update.
   Select **Refresh** after adding a meal and confirm the total and graph
   update. Try a zero or negative goal and confirm it is rejected. Confirm
   **Home** returns to the dashboard and **Logout** returns to Login.
6. Select **Workout Planner** and confirm it opens the Workout Planner page
   with its exercise and workout controls. **Home** returns to the dashboard.
7. Select the dashboard's **Workout Progress** card. Confirm the workout
   progress page opens. Select **Deadlift**, enter an optional positive weight
   goal, and select **Refresh**. Confirm the graph shows the daily sum of logged
   deadlift weights for the last 30 days, includes a goal line when a goal is
   set, and displays today's total below the graph. Try a zero or negative goal
   and confirm it is rejected. Select **Squat** and refresh to confirm the
   existing squat graph still appears.
8. Open **Filter Meals** and **Filter Workouts** and apply a date range along
   with a name or nutrient/workout filter. Confirm the selected dates are
   inclusive, a blank date field leaves that boundary open, and invalid or
   reversed dates show a warning without closing the filter dialog. Use each
   page's **Show All** action to restore the full list.
9. Review the dashboard and tracker pages visually: cards remain readable,
   Home/Logout controls align, and the Save Goal, Refresh, Add Meal, and
   Add Workout buttons display their icons without clipping.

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

$localDate = [TimeZoneInfo]::ConvertTimeBySystemTimeZoneId((Get-Date), "Eastern Standard Time").ToString("yyyy-MM-dd")
$tomorrow = ([datetime]::ParseExact($localDate, "yyyy-MM-dd", $null)).AddDays(1).ToString("yyyy-MM-dd")

curl.exe -X POST http://127.0.0.1:5000/calorie-goals `
   -H "Content-Type: application/json" `
   -d '{"user_id":1,"calorie_goal":2000}'

curl.exe "http://127.0.0.1:5000/calorie-progress/1?start_date=$localDate&end_date=$localDate"

curl.exe "http://127.0.0.1:5000/meal-calorie-history/1?start_date=$localDate&end_date=$localDate"

curl.exe "http://127.0.0.1:5000/calorie-progress/1?start_date=$tomorrow&end_date=$localDate"
```

Replace `1` with the user ID returned by registration. The calorie endpoints
interpret calendar dates in America/New_York time.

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
| `POST /calorie-goals` with a positive goal | `201` and the saved goal |
| `GET /calorie-progress/{user_id}` with a valid range | `200` and one progress row per date, including calories and goal |
| `GET /meal-calorie-history/{user_id}` with a valid range | `200` and matching meals in timestamp order |
| Calorie progress request with reversed dates | `400` and a date-range error |

Also try a goal of `0` and a malformed or incomplete date range; each should
return `400` without changing the saved goal or meal history.