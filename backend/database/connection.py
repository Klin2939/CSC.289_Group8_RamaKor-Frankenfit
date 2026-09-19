import sqlite3

DATABASE_NAME = "frankenfit.db"

# Open a SQLite connection with foreign-key checks enabled.
def get_connection(database_name=DATABASE_NAME):
    connection = sqlite3.connect(database_name)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection