# FrankenFit Test Report

**Date:** 2026-09-22  
**Status:** Initial testing baseline

## Test Summary

| Test group | Location | Result |
|---|---|---:|
| Unit tests | `tests/unit/` | 7 passed |
| End-to-end tests | `tests/e2e/` | 7 passed |
| **Total** |  | **14 passed** |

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
```

## Current Coverage

### Unit tests

- SQLite connection and foreign-key settings
- Database schema initialization
- User creation and lookup
- Meal storage and calorie calculations
- Exercise and workout history
- Personal records and milestone progress
- Database constraints and cascade deletion

### End-to-end tests

- Frontend user model registration through Flask into SQLite
- Password hashing before database storage
- Successful login
- Wrong-password rejection
- Unknown-email rejection
- Missing registration field rejection
- Missing login field rejection
- Duplicate email rejection

The e2e tests start a temporary Flask server and use an isolated SQLite database. No manually running Flask server is required.

## Manual Testing

Manual API, Postman, and Tkinter frontend instructions are documented in
[`MANUAL_TESTING.md`](MANUAL_TESTING.md).

## Future Testing

- Add coverage for meal and workout reports or graphs when those features are implemented.
