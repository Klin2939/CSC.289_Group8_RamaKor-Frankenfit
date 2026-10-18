# FrankenFit Test Report

**Date:** 2026-10-14
**Status:** Half Complete testing through Sprint 3

## Test Summary

| Test group | Location | Result |
|---|---|---:|
| Unit tests | `tests/unit/` | 15 passed |
| E2E tests | `tests/e2e/` | 12 passed |
| UI tests | `tests/ui/` | 15 passed |
| **Total** |  | **42 passed** |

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
- Workout model payloads, save/retrieval responses, and request failures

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

The e2e tests start a temporary Flask server and use an isolated SQLite database. No manually running Flask server is required.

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
- Workout filtering by name and inclusive reps/sets limits
- Show All Workouts behavior, invalid-range validation, and API failure handling

The UI suite is in `tests/ui/` and runs separately from API E2E tests. It
requires a graphical desktop and has its own Windows GitHub Actions job.

## Manual Testing

Manual API, Postman, and Tkinter frontend instructions are documented in
[`MANUAL_TESTING.md`](MANUAL_TESTING.md).

## Future Testing

- Revisit API integration tests for PR #23's exercise list, workout creation
  validation, foreign-key errors, and per-exercise history later. Routes
  are not present on this branch, and PR #23's API contract differs from the
  Workout Model introduced in PR #21. Reconcile the contracts before adding a
  frontend-to-API workout test.
- Add coverage for graphical developments such as workout graphs and charts.
