# Database Schema

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 4, "rankSpacing": 14, "padding": 2}}}%%
flowchart LR
    subgraph users["users"]
        direction LR
        users_id["user_id (PK)"]
        users_name["name"]
        users_email["email (UNIQUE)"]
        users_password["password_hash"]
        users_age["age"]
        users_weight["weight"]
        users_height["height"]
        users_created["created_at"]
    end

    subgraph meal_log["meal_log"]
        direction LR
        meal_id["meal_id (PK)"]
        meal_user_id["user_id (FK)"]
        meal_name["meal_name"]
        meal_calories["calories"]
        meal_protein["protein_grams"]
        meal_carbs["carbs_grams"]
        meal_fat["fat_grams"]
        meal_logged["logged_at"]
    end

    subgraph exercise["exercise"]
        direction LR
        exercise_id["exercise_id (PK)"]
        exercise_name["exercise_name (UNIQUE)"]
    end

    subgraph workout_log["workout_log"]
        direction LR
        workout_id["workout_id (PK)"]
        workout_user_id["user_id (FK)"]
        workout_exercise_id["exercise_id (FK)"]
        workout_type["workout_type"]
        workout_weight["weight"]
        workout_reps["reps"]
        workout_date["workout_date"]
    end

    subgraph milestones["milestones"]
        direction LR
        milestone_id["milestone_id (PK)"]
        milestone_user_id["user_id (FK)"]
        milestone_exercise_id["exercise_id (FK, nullable)"]
        milestone_type["milestone_type"]
        milestone_target["target_value"]
        milestone_created["created_at"]
    end

    users_id -->|1:M, CASCADE| meal_user_id
    users_id -->|1:M, CASCADE| workout_user_id
    exercise_id -->|1:M, CASCADE| workout_exercise_id
    users_id -->|1:M, CASCADE| milestone_user_id
    exercise_id -->|1:M, CASCADE| milestone_exercise_id
```

The schema enforces positive workout weights and reps, and positive milestone
target values. `milestones.exercise_id` is nullable.
