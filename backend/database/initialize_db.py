from pathlib import Path

from .connection import get_connection

# Create the database tables from the shared schema file.
def initialize_database():
    connection = get_connection()

    schema_path = Path(__file__).parent / "schema.sql"

    with open(schema_path, "r") as file:
        schema = file.read()

    connection.executescript(schema)
    connection.commit()
    connection.close()