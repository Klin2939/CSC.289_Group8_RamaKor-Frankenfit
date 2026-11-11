# FrankenFit Test Report

**Date:** 2026-11-10
**Status:** Full test suite passes

## Test Summary

| Test group | Location | Result |
|---|---|---:|
| Unit tests | `tests/unit/` | 51 passed |
| E2E tests | `tests/e2e/` | 39 passed |
| UI tests | `tests/ui/` | 31 passed |
| **Total** |  | **121 passed** |

## How To Run

From the repository root:

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

Run one group only:

```powershell
pytest -m unit
pytest -m e2e
pytest -m ui
```

To run tests manually on GitHub, open **Actions → Pytest → Run workflow** and
choose `unit`, `e2e`, `ui`, or `all` from the **Test suite to run** dropdown.
The UI suite runs on a Windows runner.

## Current Coverage

### Unit tests

- SQLite connection and foreign-key settings
- Database schema initialization
- User creation and lookup
- Meal storage and calorie calculations
- Exercise and workout history
- Seeded free-weight and calisthenics exercise options, including duplicate-free reinitialization
- Personal records and milestone progress
- Database constraints and cascade deletion
- Workout type column creation and migration of existing workout logs
- Workout model payloads, exercise/workout retrieval, save responses, and request failures
- Calorie-goal lookup, carry-forward behavior, and Eastern Time daylight-saving boundaries
- Date-range parsing, open-ended bounds, inclusive matching, and local-day conversion for meal timestamps
- Daily calorie graph sorting, running totals, skipped invalid records, goal lines, and invalid-goal rejection
- Daily deadlift graph totals, 30-day date range, skipped invalid records, optional goal lines, and invalid-goal rejection

### End-to-end tests

- Frontend user model registration through Flask into SQLite
- Password hashing before database storage
- Successful login
- Wrong-password rejection
- Unknown-email rejection
- Missing registration field rejection
- Missing login field rejection
- Duplicate email rejection
- Calorie Tracker meal save and retrieval through Flask into SQLite
- Empty meal-list retrieval
- Missing and negative nutrient rejection
- Rejection of a meal for an unknown user ID
- Seeded exercise-list retrieval through the API and workout model
- Workout saving/retrieval with workout type and date
- Optional workout type and invalid workout-type validation
- Rejection of zero, negative, boolean, and invalid-type weight/reps values
- Rejection of workouts referencing unknown users or exercises
- Acceptance of a blank workout type by the API
- Saving and retrieving calorie goals through the milestone model and API
- Daily calorie progress response shape and totals
- Meal calorie history retrieval for an Eastern Time date range
- Rejection of invalid calorie goals and malformed, missing, or reversed calorie date ranges

The e2e tests start a temporary Flask server and use an isolated SQLite database.
No manually running Flask server is required.

### UI tests

- App starts on Login and warns when credentials are empty
- Failed login stays on Login
- Successful login opens the homepage and shows the user's welcome message
- Create-account and back-to-login navigation
- Homepage Calorie Tracker navigation, Home button, and logout
- Calorie Tracker meal submission using macro spinboxes
- Meal filtering by name and macro range, including invalid range rejection
- Home redirects to Login when no user is signed in
- Workout Planner navigation and return to Home
- Workout filtering by name/type and inclusive weight/reps limits
- Show All Workouts behavior, invalid-range validation, and API failure handling
- Exercise/type dropdowns, workout form submission, and invalid-date rejection
- Workout date validation for leap days, impossible dates, and future dates
- Empty/unavailable exercise options block submission without an API dialog
- Inclusive workout weight/reps filter boundaries
- Inclusive workout date filtering
- Calorie range filtering with inclusive boundaries and negative, non-numeric,
  or reversed-limit rejection
- Inclusive meal date filtering by the computer's local date
- Meal Progress dashboard navigation, goal saving, graph updates after saving,
  refresh after new meal data, and return-to-Home navigation
- Workout Progress dashboard-card navigation; Deadlift graph refresh, daily
  total display, and separation from the existing squat graph

The UI suite is in `tests/ui/` and runs separately from API E2E tests. It
requires a graphical desktop and has its own Windows GitHub Actions job.
The UI tests mock API calls; goal persistence and API behavior are exercised by
the e2e tests.

## Manual Testing

Manual API, date-filter, graph, visual styling, and Tkinter frontend checks are
listed in
[`MANUAL_TESTING.md`](MANUAL_TESTING.md).
