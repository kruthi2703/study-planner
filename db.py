"""SQLite database helpers for the study planner."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


DATABASE_PATH = Path(__file__).resolve().with_name("study_planner.db")

QUESTION_PLAN_DEFAULTS = (
    ("LeetCode", 150, 2, 3),
    ("Striver", 180, 3, 5),
    ("Maths practice", 200, 10, 15),
)


@contextmanager
def _connection() -> Iterator[sqlite3.Connection]:
    """Open a database connection and close it after the operation."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_tables() -> None:
    """Create planner tables if they do not already exist."""
    with _connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_name TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                priority TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS study_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_id INTEGER NOT NULL,
                planned_date TEXT NOT NULL,
                planned_minutes INTEGER NOT NULL,
                actual_minutes INTEGER NOT NULL,
                topic TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Planned'
                    CHECK (status IN ('Planned', 'Completed', 'Missed')),
                FOREIGN KEY (subject_id) REFERENCES subjects (subject_id)
            );

            CREATE TABLE IF NOT EXISTS deadlines (
                deadline_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS daily_focus (
                focus_date TEXT PRIMARY KEY,
                focus_text TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                title TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_date TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            );

            CREATE TABLE IF NOT EXISTS study_log (
                log_date TEXT NOT NULL,
                category TEXT NOT NULL,
                questions_done INTEGER NOT NULL DEFAULT 0
                    CHECK (questions_done >= 0),
                notes TEXT NOT NULL DEFAULT '',
                PRIMARY KEY (log_date, category)
            );

            CREATE TABLE IF NOT EXISTS question_plan (
                category TEXT PRIMARY KEY,
                questions_left INTEGER NOT NULL CHECK (questions_left >= 0),
                weekday_target INTEGER NOT NULL CHECK (weekday_target >= 0),
                weekend_target INTEGER NOT NULL CHECK (weekend_target >= 0)
            );
            """
        )


def _as_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert database rows into ordinary dictionaries."""
    return [dict(row) for row in rows]


def add_subject(subject_name: str, exam_date: str, priority: str) -> int:
    """Add a subject and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO subjects (subject_name, exam_date, priority)
            VALUES (?, ?, ?)
            """,
            (subject_name, exam_date, priority),
        )
        return cursor.lastrowid


def list_subjects() -> list[dict[str, Any]]:
    """Return all subjects, ordered by their IDs."""
    with _connection() as connection:
        rows = connection.execute(
            "SELECT subject_id, subject_name, exam_date, priority "
            "FROM subjects ORDER BY subject_id"
        ).fetchall()
        return _as_dicts(rows)


def update_subject(
    subject_id: int, subject_name: str, exam_date: str, priority: str
) -> bool:
    """Replace a subject's details and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            UPDATE subjects
            SET subject_name = ?, exam_date = ?, priority = ?
            WHERE subject_id = ?
            """,
            (subject_name, exam_date, priority, subject_id),
        )
        return cursor.rowcount > 0


def delete_subject(subject_id: int) -> bool:
    """Delete a subject and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM subjects WHERE subject_id = ?", (subject_id,)
        )
        return cursor.rowcount > 0


def add_study_session(
    subject_id: int,
    planned_date: str,
    planned_minutes: int,
    actual_minutes: int,
    topic: str,
    status: str = "Planned",
) -> int:
    """Add a study session and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO study_sessions (
                subject_id, planned_date, planned_minutes,
                actual_minutes, topic, status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                subject_id,
                planned_date,
                planned_minutes,
                actual_minutes,
                topic,
                status,
            ),
        )
        return cursor.lastrowid


def list_study_sessions() -> list[dict[str, Any]]:
    """Return all study sessions, ordered by their IDs."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT session_id, subject_id, planned_date, planned_minutes,
                   actual_minutes, topic, status
            FROM study_sessions
            ORDER BY session_id
            """
        ).fetchall()
        return _as_dicts(rows)


def update_study_session(
    session_id: int,
    subject_id: int,
    planned_date: str,
    planned_minutes: int,
    actual_minutes: int,
    topic: str,
    status: str,
) -> bool:
    """Replace a session's details and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            UPDATE study_sessions
            SET subject_id = ?, planned_date = ?, planned_minutes = ?,
                actual_minutes = ?, topic = ?, status = ?
            WHERE session_id = ?
            """,
            (
                subject_id,
                planned_date,
                planned_minutes,
                actual_minutes,
                topic,
                status,
                session_id,
            ),
        )
        return cursor.rowcount > 0


def delete_study_session(session_id: int) -> bool:
    """Delete a study session and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM study_sessions WHERE session_id = ?", (session_id,)
        )
        return cursor.rowcount > 0


def add_deadline(title: str, due_date: str, done: bool = False) -> int:
    """Add a deadline and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            "INSERT INTO deadlines (title, due_date, done) VALUES (?, ?, ?)",
            (title, due_date, int(done)),
        )
        return cursor.lastrowid


def list_deadlines() -> list[dict[str, Any]]:
    """Return all deadlines, ordered by their IDs."""
    with _connection() as connection:
        rows = connection.execute(
            "SELECT deadline_id, title, due_date, done "
            "FROM deadlines ORDER BY deadline_id"
        ).fetchall()
        return _as_dicts(rows)


def update_deadline(
    deadline_id: int, title: str, due_date: str, done: bool
) -> bool:
    """Replace a deadline's details and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            UPDATE deadlines
            SET title = ?, due_date = ?, done = ?
            WHERE deadline_id = ?
            """,
            (title, due_date, int(done), deadline_id),
        )
        return cursor.rowcount > 0


def delete_deadline(deadline_id: int) -> bool:
    """Delete a deadline and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM deadlines WHERE deadline_id = ?", (deadline_id,)
        )
        return cursor.rowcount > 0


def save_daily_focus(focus_date: str, focus_text: str) -> None:
    """Save or replace the focus text for one date."""
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO daily_focus (focus_date, focus_text)
            VALUES (?, ?)
            ON CONFLICT (focus_date)
            DO UPDATE SET focus_text = excluded.focus_text
            """,
            (focus_date, focus_text),
        )


def list_daily_focus(start_date: str, end_date: str) -> list[dict[str, Any]]:
    """Return saved focus text between two dates, inclusive."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT focus_date, focus_text
            FROM daily_focus
            WHERE focus_date BETWEEN ? AND ?
            ORDER BY focus_date
            """,
            (start_date, end_date),
        ).fetchall()
        return _as_dicts(rows)


def add_event(event_date: str, event_time: str, title: str) -> int:
    """Add an event and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO events (event_date, event_time, title)
            VALUES (?, ?, ?)
            """,
            (event_date, event_time, title),
        )
        return cursor.lastrowid


def list_events(event_date: str) -> list[dict[str, Any]]:
    """Return one day's events in time order."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT event_id, event_date, event_time, title
            FROM events
            WHERE event_date = ?
            ORDER BY event_time, event_id
            """,
            (event_date,),
        ).fetchall()
        return _as_dicts(rows)


def delete_event(event_id: int) -> bool:
    """Delete an event and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM events WHERE event_id = ?", (event_id,)
        )
        return cursor.rowcount > 0


def add_task(
    task_date: str, title: str, category: str, done: bool = False
) -> int:
    """Add a task and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (task_date, title, category, done)
            VALUES (?, ?, ?, ?)
            """,
            (task_date, title, category, int(done)),
        )
        return cursor.lastrowid


def list_tasks(task_date: str) -> list[dict[str, Any]]:
    """Return one day's tasks in the order they were added."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT task_id, task_date, title, category, done
            FROM tasks
            WHERE task_date = ?
            ORDER BY task_id
            """,
            (task_date,),
        ).fetchall()
        return _as_dicts(rows)


def update_task_done(task_id: int, done: bool) -> bool:
    """Set a task's done state and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "UPDATE tasks SET done = ? WHERE task_id = ?",
            (int(done), task_id),
        )
        return cursor.rowcount > 0


def delete_task(task_id: int) -> bool:
    """Delete a task and say whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE task_id = ?", (task_id,)
        )
        return cursor.rowcount > 0


def save_study_log(
    log_date: str, category: str, questions_done: int, notes: str
) -> None:
    """Save or replace one category's study log for a date."""
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO study_log (
                log_date, category, questions_done, notes
            )
            VALUES (?, ?, ?, ?)
            ON CONFLICT (log_date, category)
            DO UPDATE SET
                questions_done = excluded.questions_done,
                notes = excluded.notes
            """,
            (log_date, category, questions_done, notes),
        )


def list_study_logs(
    start_date: str, end_date: str
) -> list[dict[str, Any]]:
    """Return study logs between two dates, inclusive."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT log_date, category, questions_done, notes
            FROM study_log
            WHERE log_date BETWEEN ? AND ?
            ORDER BY log_date, category
            """,
            (start_date, end_date),
        ).fetchall()
        return _as_dicts(rows)


def ensure_question_plan_defaults() -> None:
    """Insert default question plans without replacing saved settings."""
    with _connection() as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO question_plan (
                category, questions_left, weekday_target, weekend_target
            )
            VALUES (?, ?, ?, ?)
            """,
            QUESTION_PLAN_DEFAULTS,
        )


def list_question_plans() -> list[dict[str, Any]]:
    """Return all question plan settings."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT category, questions_left, weekday_target, weekend_target
            FROM question_plan
            ORDER BY category
            """
        ).fetchall()
        return _as_dicts(rows)


def update_question_plan(
    category: str,
    questions_left: int,
    weekday_target: int,
    weekend_target: int,
) -> bool:
    """Update a category's remaining questions and daily targets."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            UPDATE question_plan
            SET questions_left = ?, weekday_target = ?, weekend_target = ?
            WHERE category = ?
            """,
            (questions_left, weekday_target, weekend_target, category),
        )
        return cursor.rowcount > 0


if __name__ == "__main__":
    create_tables()
