
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATABASE = ROOT / "memory" / "calendar.db"


def get_connection():
    DATABASE.parent.mkdir(exist_ok=True)

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_calendar():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                reminder_minutes INTEGER DEFAULT 10,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def get_events():
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM events
            ORDER BY event_date, event_time
        """).fetchall()

        return [dict(row) for row in rows]


def add_event(title, description, event_date, event_time,
              reminder_minutes=10):

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO events
            (title, description, event_date, event_time,
             reminder_minutes)
            VALUES (?, ?, ?, ?, ?)
        """, (
            title,
            description,
            event_date,
            event_time,
            reminder_minutes
        ))

        return cursor.lastrowid


def delete_event(event_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM events WHERE id = ?",
            (event_id,)
        )


def update_event(event_id, title, description,
                 event_date, event_time, reminder_minutes):

    with get_connection() as connection:
        connection.execute("""
            UPDATE events
            SET title = ?,
                description = ?,
                event_date = ?,
                event_time = ?,
                reminder_minutes = ?
            WHERE id = ?
        """, (
            title,
            description,
            event_date,
            event_time,
            reminder_minutes,
            event_id
        ))


initialize_calendar()
