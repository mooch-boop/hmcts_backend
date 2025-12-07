import sqlite3
from pathlib import Path

DB_FOLDER = Path(__file__).parent / "tasks"
DB_PATH = DB_FOLDER / "tasks.db"
DB_FOLDER.mkdir(parents=True, exist_ok=True)

def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection