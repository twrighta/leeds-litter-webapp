# For establishing a connection to the database and executing queries
import sqlite3 as sl

DATABASE_NAME = "leeds_litter.db"

def get_db_connection():
    conn = sl.connect(database=DATABASE_NAME, timeout=10)
    conn.row_factory = sl.Row  # This allows us to access columns by name
    return conn




