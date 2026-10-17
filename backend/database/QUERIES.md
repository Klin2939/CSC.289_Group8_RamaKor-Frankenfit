# Query API Reference

Import these functions from `database.queries` while running backend code from
the `backend` directory:

```python
from database import queries
```

All examples below assume `queries` was imported this way. The functions open
their own SQLite connection, commit writes, and close the connection before
returning.

## Users

### `create_user(name, email, password_hash, age=None, weight=None, height=None)`

Creates a user and returns the new integer `user_id`.

`name`, `email`, and `password_hash` are required. `age`, `weight`, and
`height` are optional and are stored as provided. `email` must be unique.

```python
user_id = queries.create_user(
    "John Smith",
    "john@example.com",
    password_hash,
    age=28,
    weight=175.5,
    height=70,
)
```

### `get_user_by_email(email)`

Returns the matching user as a SQLite tuple, or `None` if no user exists.

Tuple order:

| Index | Field |
| ---: | --- |
| 0 | `user_id` |
| 1 | `name` |
| 2 | `email` |
| 3 | `password_hash` |
| 4 | `age` |
| 5 | `weight` |
| 6 | `height` |
| 7 | `created_at` |

```python
user = queries.get_user_by_email("john@example.com")
if user is None:
    print("User not found")
else:
    user_id = user[0]
```

## Meals

### `add_meal(user_id, meal_name, protein, carbs, fat)`

Adds a meal for `user_id` and returns the new integer `meal_id`.

`protein`, `carbs`, and `fat` are gram values. Calories are calculated by the
function and are not passed separately:

```python
meal_id = queries.add_meal(3, "Chicken bowl", 42, 55, 14)
```

The referenced user must exist. A missing user raises a SQLite foreign-key
error.

### `get_meal_info(user_id)`

Returns a list of tuples for the user's meals, newest first. An empty list is
returned when the user has no meals.

Tuple order:

| Index | Field |
| ---: | --- |
| 0 | `meal_id` |
| 1 | `meal_name` |
| 2 | `calories` |
| 3 | `protein_grams` |
| 4 | `carbs_grams` |
| 5 | `fat_grams` |
| 6 | `logged_at` |

### `calculate_calories(user_id, date)`

Returns the user's total meal calories for one date as a number. Pass `date`
as `YYYY-MM-DD`. If there are no meals for that date, the function returns
`0`.

```python
today_calories = queries.calculate_calories(3, "2026-09-13")
```

## Exercises and workouts

### `add_exercise(exercise_name)`

Adds an exercise option and returns its integer `exercise_id`. Exercise names
must be unique.

### `get_exercise_options()`

Returns all exercises as a list of `(exercise_id, exercise_name)` tuples,
sorted alphabetically by name.

```python
for exercise_id, exercise_name in queries.get_exercise_options():
    print(exercise_id, exercise_name)
```

### `add_workout_log(user_id, exercise_id, weight, reps, workout_date)`

Adds one workout set and returns the new integer `workout_id`.

Use a positive `weight`, positive integer `reps`, and an ISO date string:

```python
workout_id = queries.add_workout_log(3, 2, 135, 8, "2026-09-13")
```

The referenced user and exercise must exist. The database rejects zero or
negative weight and reps. Workout logs also support an optional `workout_type`
text value; existing logs have no type (`NULL`) unless one is provided. The
query function and API will need to be updated to read or write this field.

### `get_exercise_history(user_id, exercise_id)`

Returns a list of tuples for one user's exercise history, newest workout date
first. An empty list means there is no matching history.

Tuple order: `(weight, reps, workout_date)`.

### `get_exercise_pr(user_id, exercise_id)`

Returns the user's highest recorded weight for the exercise, or `None` if no
matching workout exists. This is a weight PR; reps are not considered.

```python
personal_record = queries.get_exercise_pr(3, 2)
```

## Milestones

### `add_milestone(user_id, milestone_type, target_value, exercise_id=None)`

Creates a milestone and returns the new integer `milestone_id`.

Use `milestone_type="exercise"` with an `exercise_id` for exercise milestones.
The optional `exercise_id` may be omitted for other milestone types. The
`target_value` must be greater than zero.

```python
milestone_id = queries.add_milestone(
    user_id=3,
    milestone_type="exercise",
    target_value=225,
    exercise_id=2,
)
```

### `get_milestone_progress(user_id, exercise_id)`

Returns progress for the user's exercise milestone as a dictionary:

```python
{
    "target": 225.0,
    "current": 185.0,
    "percentage": 82.22222222222221,
}
```

`current` is the highest recorded workout weight for that exercise. If there
is no matching exercise milestone, the function returns `None`. If a milestone
exists but has no workout history, `current` is `0` and `percentage` is `0`.

This function currently supports exercise milestones only; diet milestones do
not have a progress query yet.