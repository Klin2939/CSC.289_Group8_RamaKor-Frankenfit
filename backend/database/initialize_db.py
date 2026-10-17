from pathlib import Path

from .connection import get_connection

# Create the database tables from the shared schema file.
def initialize_database():
    connection = get_connection()

    schema_path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r") as file:
        schema = file.read()

    try:
        connection.executescript(schema)
        workout_log_columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(workout_log)")
        }
        if "workout_type" not in workout_log_columns:
            connection.execute(
                "ALTER TABLE workout_log ADD COLUMN workout_type TEXT"
            )
        connection.commit()
    finally:
        connection.close()