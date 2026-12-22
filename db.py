"""SQLite database helpers for the study planner."""

import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterator


DATABASE_PATH = Path(__file__).resolve().with_name("study_planner.db")
DEFAULT_TASK_TITLES = ("LeetCode", "Striver")
DEFAULT_HABITS = (
    "Drink water",
    "Sleep by 11",
    "Exercise",
    "Read 20 minutes",
)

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
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
                task_source TEXT NOT NULL DEFAULT 'manual',
                carried_over INTEGER NOT NULL DEFAULT 0
                    CHECK (carried_over IN (0, 1))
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

            CREATE TABLE IF NOT EXISTS task_suppressions (
                task_date TEXT NOT NULL,
                title TEXT NOT NULL COLLATE NOCASE,
                PRIMARY KEY (task_date, title)
            );

            CREATE TABLE IF NOT EXISTS planner_metadata (
                meta_key TEXT PRIMARY KEY,
                meta_value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS habits (
                habit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                habit_name TEXT NOT NULL UNIQUE COLLATE NOCASE
            );

            CREATE TABLE IF NOT EXISTS habit_checks (
                habit_id INTEGER NOT NULL,
                habit_date TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
                PRIMARY KEY (habit_id, habit_date),
                FOREIGN KEY (habit_id) REFERENCES habits (habit_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS weekly_planner (
                week_start TEXT PRIMARY KEY,
                learning_skills TEXT NOT NULL DEFAULT '',
                big_goal TEXT NOT NULL DEFAULT '',
                intention TEXT NOT NULL DEFAULT '',
                wins TEXT NOT NULL DEFAULT '',
                grateful_for TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS weekly_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                week_start TEXT NOT NULL,
                list_type TEXT NOT NULL,
                title TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
            );
            """
        )
        task_columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(tasks)")
        }
        if "task_source" not in task_columns:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN task_source "
                "TEXT NOT NULL DEFAULT 'manual'"
            )
        if "carried_over" not in task_columns:
            connection.execute(
                "ALTER TABLE tasks ADD COLUMN carried_over "
                "INTEGER NOT NULL DEFAULT 0 CHECK (carried_over IN (0, 1))"
            )
        weekly_sql = connection.execute(
            "SELECT sql FROM sqlite_master "
            "WHERE type = 'table' AND name = 'weekly_items'"
        ).fetchone()
        if weekly_sql is not None and "'errands', 'leetcode'" in weekly_sql["sql"]:
            connection.execute(
                "ALTER TABLE weekly_items RENAME TO weekly_items_old"
            )
            connection.execute(
                """
                CREATE TABLE weekly_items (
                    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    week_start TEXT NOT NULL,
                    list_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1))
                )
                """
            )
            connection.execute(
                """
                INSERT INTO weekly_items (item_id, week_start, list_type, title, done)
                SELECT item_id, week_start, list_type, title, done
                FROM weekly_items_old
                """
            )
            connection.execute("DROP TABLE weekly_items_old")
        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS unique_default_task_per_day
            ON tasks (task_date, title)
            WHERE task_source = 'default'
            """
        )


def _as_dicts(rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert database rows into ordinary dictionaries."""
    return [dict(row) for row in rows]


def get_ui_preference(name: str, default: str) -> str:
    """Return a saved visual preference, or its default value."""
    with _connection() as connection:
        row = connection.execute(
            "SELECT meta_value FROM planner_metadata WHERE meta_key = ?",
            (f"ui_{name}",),
        ).fetchone()
        return row["meta_value"] if row is not None else default


def save_ui_preference(name: str, value: str) -> None:
    """Save a visual preference for the next app visit."""
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO planner_metadata (meta_key, meta_value)
            VALUES (?, ?)
            ON CONFLICT (meta_key)
            DO UPDATE SET meta_value = excluded.meta_value
            """,
            (f"ui_{name}", value),
        )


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
    task_date: str,
    title: str,
    category: str,
    done: bool = False,
    task_source: str = "manual",
    carried_over: bool = False,
) -> int:
    """Add a task and return its new ID."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO tasks (
                task_date, title, category, done, task_source, carried_over
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                task_date,
                title,
                category,
                int(done),
                task_source,
                int(carried_over),
            ),
        )
        return cursor.lastrowid


def list_tasks(task_date: str) -> list[dict[str, Any]]:
    """Return one day's tasks in the order they were added."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT task_id, task_date, title, category, done,
                   task_source, carried_over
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
        task = connection.execute(
            "SELECT task_date, title FROM tasks WHERE task_id = ?",
            (task_id,),
        ).fetchone()
        if task is None:
            return False
        connection.execute(
            """
            INSERT OR IGNORE INTO task_suppressions (task_date, title)
            VALUES (?, ?)
            """,
            (task["task_date"], task["title"]),
        )
        cursor = connection.execute(
            "DELETE FROM tasks WHERE task_id = ?", (task_id,)
        )
        return cursor.rowcount > 0


def ensure_default_habits() -> None:
    """Create the sample habits once, without restoring deleted habits."""
    with _connection() as connection:
        initialized = connection.execute(
            """
            SELECT 1 FROM planner_metadata
            WHERE meta_key = 'default_habits_seeded'
            """
        ).fetchone()
        if initialized is not None:
            return

        connection.executemany(
            "INSERT OR IGNORE INTO habits (habit_name) VALUES (?)",
            ((habit_name,) for habit_name in DEFAULT_HABITS),
        )
        connection.execute(
            """
            INSERT INTO planner_metadata (meta_key, meta_value)
            VALUES ('default_habits_seeded', '1')
            """
        )


def list_habits() -> list[dict[str, Any]]:
    """Return habits in the order they were added."""
    with _connection() as connection:
        rows = connection.execute(
            "SELECT habit_id, habit_name FROM habits ORDER BY habit_id"
        ).fetchall()
        return _as_dicts(rows)


def add_habit(habit_name: str) -> bool:
    """Add a habit; return False if the name already exists."""
    try:
        with _connection() as connection:
            connection.execute(
                "INSERT INTO habits (habit_name) VALUES (?)", (habit_name,)
            )
        return True
    except sqlite3.IntegrityError:
        return False


def rename_habit(habit_id: int, habit_name: str) -> bool:
    """Rename a habit; return False if the name is taken or not found."""
    try:
        with _connection() as connection:
            cursor = connection.execute(
                "UPDATE habits SET habit_name = ? WHERE habit_id = ?",
                (habit_name, habit_id),
            )
            return cursor.rowcount > 0
    except sqlite3.IntegrityError:
        return False


def delete_habit(habit_id: int) -> bool:
    """Delete a habit and all of its daily checks."""
    with _connection() as connection:
        connection.execute(
            "DELETE FROM habit_checks WHERE habit_id = ?", (habit_id,)
        )
        cursor = connection.execute(
            "DELETE FROM habits WHERE habit_id = ?", (habit_id,)
        )
        return cursor.rowcount > 0


def delete_weekly_items_by_type(list_type: str) -> None:
    """Delete every item of one weekly list, in all weeks."""
    with _connection() as connection:
        connection.execute(
            "DELETE FROM weekly_items WHERE list_type = ?", (list_type,)
        )


def list_habit_checks(
    start_date: str, end_date: str
) -> list[dict[str, Any]]:
    """Return habit checkboxes in a date range."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT habit_id, habit_date, done
            FROM habit_checks
            WHERE habit_date BETWEEN ? AND ?
            ORDER BY habit_date, habit_id
            """,
            (start_date, end_date),
        ).fetchall()
        return _as_dicts(rows)


def set_habit_check(habit_id: int, habit_date: str, done: bool) -> None:
    """Save a habit's done state for one date."""
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO habit_checks (habit_id, habit_date, done)
            VALUES (?, ?, ?)
            ON CONFLICT (habit_id, habit_date)
            DO UPDATE SET done = excluded.done
            """,
            (habit_id, habit_date, int(done)),
        )


def get_weekly_planner(week_start: str) -> dict[str, Any]:
    """Return weekly notes, or blank fields if the week has none yet."""
    with _connection() as connection:
        row = connection.execute(
            """
            SELECT week_start, learning_skills, big_goal,
                   intention, wins, grateful_for
            FROM weekly_planner
            WHERE week_start = ?
            """,
            (week_start,),
        ).fetchone()
        if row is not None:
            return dict(row)
        return {
            "week_start": week_start,
            "learning_skills": "",
            "big_goal": "",
            "intention": "",
            "wins": "",
            "grateful_for": "",
        }


def save_weekly_planner(
    week_start: str,
    learning_skills: str,
    big_goal: str,
    intention: str,
    wins: str,
    grateful_for: str,
) -> None:
    """Save or replace notes for one week."""
    with _connection() as connection:
        connection.execute(
            """
            INSERT INTO weekly_planner (
                week_start, learning_skills, big_goal,
                intention, wins, grateful_for
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (week_start)
            DO UPDATE SET
                learning_skills = excluded.learning_skills,
                big_goal = excluded.big_goal,
                intention = excluded.intention,
                wins = excluded.wins,
                grateful_for = excluded.grateful_for
            """,
            (
                week_start,
                learning_skills,
                big_goal,
                intention,
                wins,
                grateful_for,
            ),
        )


def add_weekly_item(week_start: str, list_type: str, title: str) -> int:
    """Add an item to a week's errands or LeetCode list."""
    with _connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO weekly_items (week_start, list_type, title)
            VALUES (?, ?, ?)
            """,
            (week_start, list_type, title),
        )
        return cursor.lastrowid


def list_weekly_items(
    week_start: str, list_type: str
) -> list[dict[str, Any]]:
    """Return items from one weekly list."""
    with _connection() as connection:
        rows = connection.execute(
            """
            SELECT item_id, week_start, list_type, title, done
            FROM weekly_items
            WHERE week_start = ? AND list_type = ?
            ORDER BY item_id
            """,
            (week_start, list_type),
        ).fetchall()
        return _as_dicts(rows)


def update_weekly_item_done(item_id: int, done: bool) -> bool:
    """Set a weekly item's done state and report whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "UPDATE weekly_items SET done = ? WHERE item_id = ?",
            (int(done), item_id),
        )
        return cursor.rowcount > 0


def delete_weekly_item(item_id: int) -> bool:
    """Delete a weekly item and report whether it was found."""
    with _connection() as connection:
        cursor = connection.execute(
            "DELETE FROM weekly_items WHERE item_id = ?", (item_id,)
        )
        return cursor.rowcount > 0


def ensure_default_tasks(
    start_date: str,
    end_date: str,
    today: str,
    exam_dates: set[str],
) -> None:
    """Create missing weekday defaults in a date range, except on exams."""
    first_day = max(date.fromisoformat(start_date), date.fromisoformat(today))
    last_day = date.fromisoformat(end_date)
    if first_day > last_day:
        return

    with _connection() as connection:
        current_day = first_day
        while current_day <= last_day:
            day_key = current_day.isoformat()
            if current_day.weekday() < 5 and day_key not in exam_dates:
                for title in DEFAULT_TASK_TITLES:
                    suppressed = connection.execute(
                        """
                        SELECT 1 FROM task_suppressions
                        WHERE task_date = ? AND title = ?
                        """,
                        (day_key, title),
                    ).fetchone()
                    existing = connection.execute(
                        """
                        SELECT 1 FROM tasks
                        WHERE task_date = ? AND title = ? COLLATE NOCASE
                        """,
                        (day_key, title),
                    ).fetchone()
                    if suppressed is None and existing is None:
                        connection.execute(
                            """
                            INSERT INTO tasks (
                                task_date, title, category, task_source
                            )
                            VALUES (?, ?, 'Study', 'default')
                            """,
                            (day_key, title),
                        )
            current_day += timedelta(days=1)


def rollover_unfinished_tasks(today: str) -> None:
    """Move unfinished past tasks to today and mark them as carried over."""
    with _connection() as connection:
        old_tasks = connection.execute(
            """
            SELECT task_id, title, task_source
            FROM tasks
            WHERE task_date < ? AND done = 0
            ORDER BY task_date, task_id
            """,
            (today,),
        ).fetchall()
        for task in old_tasks:
            if task["task_source"] == "default":
                existing_default = connection.execute(
                    """
                    SELECT task_id, done
                    FROM tasks
                    WHERE task_date = ? AND title = ?
                      AND task_source = 'default' AND task_id != ?
                    """,
                    (today, task["title"], task["task_id"]),
                ).fetchone()
                if existing_default is not None:
                    if not existing_default["done"]:
                        connection.execute(
                            "UPDATE tasks SET carried_over = 1 WHERE task_id = ?",
                            (existing_default["task_id"],),
                        )
                        connection.execute(
                            "DELETE FROM tasks WHERE task_id = ?",
                            (task["task_id"],),
                        )
                    else:
                        connection.execute(
                            """
                            UPDATE tasks
                            SET task_date = ?, task_source = 'rollover',
                                carried_over = 1
                            WHERE task_id = ?
                            """,
                            (today, task["task_id"]),
                        )
                    continue
            connection.execute(
                """
                UPDATE tasks
                SET task_date = ?, carried_over = 1
                WHERE task_id = ?
                """,
                (today, task["task_id"]),
            )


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
