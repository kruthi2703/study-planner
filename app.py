from datetime import date, time, timedelta
from html import escape
from math import pi
from typing import Any

import streamlit as st

import db
import style


st.set_page_config(page_title="My Study Planner", layout="wide")
db.create_tables()
ACTIVE_THEME = db.get_ui_preference("theme", "Chic")
ACTIVE_MODE = db.get_ui_preference("mode", "Light")
if ACTIVE_THEME not in {"Chic", "Soft"}:
    ACTIVE_THEME = "Chic"
if ACTIVE_MODE not in {"Light", "Dark"}:
    ACTIVE_MODE = "Light"
style.apply_styles(ACTIVE_THEME, ACTIVE_MODE)


DAY_DOODLES = (
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 2v9"/><circle cx="24" cy="27" r="13"/><path d="M11 27h26M24 14v26M15 18l18 18M33 18L15 36M17 11l14 32"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M22 18c-2-7-5-9-9-12M26 18c2-7 5-9 9-12M21 19c-6-4-10-2-10 3M27 19c6-4 10-2 10 3"/><circle cx="17" cy="31" r="8"/><circle cx="31" cy="31" r="8"/><path d="M24 20v5"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M5 24c6-10 12-13 19-8 7-5 13-2 19 8-6 10-12 13-19 8-7 5-13 2-19-8Z"/><path d="M5 24c8 1 13 0 19-8 6 8 11 9 19 8M14 28c6-2 14-2 20 0"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 40 8 24C-1 13 14 5 24 16 34 5 49 13 40 24Z"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="m24 4 4.5 13.5L42 22l-13.5 4.5L24 40l-4.5-13.5L6 22l13.5-4.5Z"/><path d="m39 31 2.2 5.8L47 39l-5.8 2.2L39 47l-2.2-5.8L31 39l5.8-2.2Z"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 23 10 11C3 5 1 16 8 22l16 4M24 23l14-12c7-6 9 5 2 11l-16 4M24 23v17M20 24h8M18 40h12"/></svg>""",
    """<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 5c4 0 5 9 9 10s11-4 13 0-5 9-5 13 7 9 4 13-11-1-14 1-4 8-8 8-5-9-9-10-11 4-13 0 5-9 5-13-7-9-4-13 11 1 14-1 4-8 8-8Z" transform="translate(0 -3) scale(.9)"/><circle cx="24" cy="24" r="4"/></svg>""",
)

TASK_CATEGORIES = ["Study", "College", "Assignment", "Health", "Personal"]
TASK_CATEGORY_COLORS_BY_MODE = {
    ("Chic", "Light"): {
        "Study": "#7B0A1E",
        "College": "#B36B00",
        "Assignment": "#79528F",
        "Health": "#37785D",
        "Personal": "#526D91",
    },
    ("Chic", "Dark"): {
        "Study": "#F08BA1",
        "College": "#F6C177",
        "Assignment": "#C4A0E2",
        "Health": "#7FD1A5",
        "Personal": "#A7C6F2",
    },
    ("Soft", "Light"): {
        "Study": "#1F3A44",
        "College": "#8C5D00",
        "Assignment": "#724B94",
        "Health": "#28724B",
        "Personal": "#385F91",
    },
    ("Soft", "Dark"): {
        "Study": "#F9D976",
        "College": "#F5B968",
        "Assignment": "#D3A5F1",
        "Health": "#82D6A4",
        "Personal": "#8CCBFA",
    },
}
TASK_CATEGORY_COLORS = TASK_CATEGORY_COLORS_BY_MODE[(ACTIVE_THEME, ACTIVE_MODE)]
CHART_COLORS = {
    ("Chic", "Light"): ["#F4A6C1", "#B0004B"],
    ("Chic", "Dark"): ["#F7B6C7", "#F06B8A"],
    ("Soft", "Light"): ["#26708A", "#9A6211"],
    ("Soft", "Dark"): ["#8FD7E8", "#F9D976"],
}
STUDY_LOG_CATEGORIES = ["LeetCode", "Striver", "Maths practice"]
QUESTION_CATEGORIES = tuple(
    category for category, _, _, _ in db.QUESTION_PLAN_DEFAULTS
)


def _update_session(
    session: dict[str, Any], actual_minutes: int, status: str
) -> bool:
    return db.update_study_session(
        session["session_id"],
        session["subject_id"],
        session["planned_date"],
        session["planned_minutes"],
        actual_minutes,
        session["topic"],
        status,
    )


def _monday_of(day: date) -> date:
    """Return the Monday in the same week as the given date."""
    return day - timedelta(days=day.weekday())


def _render_today_task_progress(today: date) -> None:
    """Show today's completed-task percentage in a large progress ring."""
    tasks = db.list_tasks(today.isoformat())
    task_count = len(tasks)
    done_count = sum(bool(task["done"]) for task in tasks)
    percentage = round(done_count / task_count * 100) if task_count else 0
    circumference = 2 * pi * 62
    dash_length = circumference * percentage / 100

    st.markdown(
        f"""
        <div class="today-task-progress" role="img"
             aria-label="Today's tasks: {done_count} of {task_count} done, {percentage}%">
            <div class="today-task-ring">
                <svg viewBox="0 0 160 160" aria-hidden="true">
                    <circle class="today-task-ring-track" cx="80" cy="80" r="62"/>
                    <circle class="today-task-ring-value" cx="80" cy="80" r="62"
                            transform="rotate(-90 80 80)"
                            stroke-dasharray="{dash_length:.2f} {circumference:.2f}"/>
                </svg>
                <div class="today-task-ring-center">
                    <strong>{percentage}%</strong>
                    <span>done today</span>
                </div>
            </div>
            <div class="today-task-progress-copy">
                <strong>Today's task progress</strong>
                <span>{done_count} of {task_count} tasks completed</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _delete_button(container: Any, key: str) -> bool:
    """Small delete button used on every list row."""
    return container.button("✕", key=key, help="Delete")


def _render_day_items(day_key: str) -> None:
    """Render tasks, events, and deadlines for one day with quick add/delete."""
    # ---------- Tasks ----------
    st.subheader("Tasks")
    with st.form(key=f"task_form_{day_key}", clear_on_submit=True, border=False):
        add_columns = st.columns([5, 2, 1.2])
        task_title = add_columns[0].text_input(
            "New task",
            placeholder="+ New task (press Enter to add)",
            label_visibility="collapsed",
            key=f"task_title_{day_key}",
        )
        task_category = add_columns[1].selectbox(
            "Category",
            TASK_CATEGORIES,
            label_visibility="collapsed",
            key=f"task_category_{day_key}",
        )
        task_submitted = add_columns[2].form_submit_button(
            "Add", key=f"task_submit_{day_key}"
        )
    if task_submitted:
        if task_title.strip():
            db.add_task(day_key, task_title.strip(), task_category)
            st.rerun()
        else:
            st.warning("Type a task first.")

    tasks = db.list_tasks(day_key)
    for task in tasks:
        row = st.columns([0.45, 7, 0.8])
        is_done = row[0].checkbox(
            f"Mark {task['title']} done",
            value=bool(task["done"]),
            key=f"task_done_{task['task_id']}",
            label_visibility="collapsed",
        )
        if is_done != bool(task["done"]):
            if db.update_task_done(task["task_id"], is_done):
                st.rerun()
            else:
                st.error("The task could not be updated.")

        category_color = TASK_CATEGORY_COLORS.get(task["category"], "#141010")
        carried = (
            ' <span class="task-carried-over">Carried over</span>'
            if task["carried_over"]
            else ""
        )
        title_html = escape(task["title"])
        if task["done"]:
            title_html = f"<s>{title_html}</s>"
        row[1].markdown(
            f'<span style="color:{category_color};" aria-hidden="true">●</span> '
            f'{title_html} <small>({escape(task["category"])})</small>{carried}',
            unsafe_allow_html=True,
        )
        if _delete_button(row[2], f"task_delete_{task['task_id']}"):
            if db.delete_task(task["task_id"]):
                st.rerun()
            else:
                st.error("The task could not be deleted.")

    if tasks:
        done_count = sum(bool(task["done"]) for task in tasks)
        st.progress(
            done_count / len(tasks),
            text=f"{done_count} of {len(tasks)} tasks done",
        )
    else:
        st.caption("No tasks yet. Type one above.")

    # ---------- Events ----------
    st.subheader("Events")
    with st.form(key=f"event_form_{day_key}", clear_on_submit=True, border=False):
        add_columns = st.columns([2, 5, 1.2])
        event_time = add_columns[0].time_input(
            "Time",
            value=time(9, 0),
            label_visibility="collapsed",
            key=f"event_time_{day_key}",
        )
        event_title = add_columns[1].text_input(
            "New event",
            placeholder="+ New event (press Enter to add)",
            label_visibility="collapsed",
            key=f"event_title_{day_key}",
        )
        event_submitted = add_columns[2].form_submit_button(
            "Add", key=f"event_submit_{day_key}"
        )
    if event_submitted:
        if event_title.strip():
            db.add_event(day_key, event_time.strftime("%H:%M"), event_title.strip())
            st.rerun()
        else:
            st.warning("Type what the event is.")

    events = db.list_events(day_key)
    for event in events:
        row = st.columns([7, 0.8])
        row[0].markdown(f"**{event['event_time']}** — {escape(event['title'])}")
        if _delete_button(row[1], f"event_delete_{event['event_id']}"):
            if db.delete_event(event["event_id"]):
                st.rerun()
            else:
                st.error("The event could not be deleted.")
    if not events:
        st.caption("No events yet.")

    # ---------- Deadlines ----------
    st.subheader("Deadlines")
    with st.form(key=f"deadline_form_{day_key}", clear_on_submit=True, border=False):
        add_columns = st.columns([7, 1.2])
        deadline_title = add_columns[0].text_input(
            "New deadline",
            placeholder="+ New deadline (press Enter to add)",
            label_visibility="collapsed",
            key=f"deadline_title_{day_key}",
        )
        deadline_submitted = add_columns[1].form_submit_button(
            "Add", key=f"deadline_submit_{day_key}"
        )
    if deadline_submitted:
        if deadline_title.strip():
            db.add_deadline(deadline_title.strip(), day_key)
            st.rerun()
        else:
            st.warning("Type a deadline first.")

    deadlines = [
        deadline
        for deadline in db.list_deadlines()
        if deadline["due_date"] == day_key
    ]
    for deadline in deadlines:
        row = st.columns([0.45, 7, 0.8])
        is_done = row[0].checkbox(
            f"{deadline['title']} done",
            value=bool(deadline["done"]),
            key=f"deadline_done_{deadline['deadline_id']}",
            label_visibility="collapsed",
        )
        title_html = escape(deadline["title"])
        if deadline["done"]:
            title_html = f"<s>{title_html}</s>"
        row[1].markdown(title_html, unsafe_allow_html=True)
        if is_done != bool(deadline["done"]):
            if db.update_deadline(
                deadline["deadline_id"],
                deadline["title"],
                deadline["due_date"],
                is_done,
            ):
                st.rerun()
            else:
                st.error("The deadline could not be updated.")
        if _delete_button(row[2], f"deadline_delete_{deadline['deadline_id']}"):
            if db.delete_deadline(deadline["deadline_id"]):
                st.rerun()
            else:
                st.error("The deadline could not be deleted.")
    if not deadlines:
        st.caption("No deadlines yet.")


def _render_date_range_task_form(today: date) -> None:
    """Add one task for every date in an inclusive date range."""
    with st.expander(
        "Add task for date range", key="date_range_task_expander"
    ):
        with st.form(key="date_range_task_form"):
            title = st.text_input("Task title", key="date_range_task_title")
            category = st.selectbox(
                "Task category",
                TASK_CATEGORIES,
                key="date_range_task_category",
            )
            start_day = st.date_input(
                "Start date",
                value=today,
                key="date_range_task_start",
            )
            end_day = st.date_input(
                "End date",
                value=today,
                key="date_range_task_end",
            )
            submitted = st.form_submit_button(
                "Add tasks", key="date_range_task_submit"
            )

        if not submitted:
            return

        clean_title = title.strip()
        if not clean_title:
            st.error("Enter a task title.")
            return
        if end_day < start_day:
            st.error("The end date must be on or after the start date.")
            return

        added_count = 0
        for offset in range((end_day - start_day).days + 1):
            task_day = (start_day + timedelta(days=offset)).isoformat()
            existing_tasks = db.list_tasks(task_day)
            duplicate = any(
                task["title"].casefold() == clean_title.casefold()
                and task["category"].casefold() == category.casefold()
                for task in existing_tasks
            )
            if not duplicate:
                db.add_task(
                    task_day,
                    clean_title,
                    category,
                    task_source="date_range",
                )
                added_count += 1

        db.rollover_unfinished_tasks(today.isoformat())
        if added_count:
            st.session_state["task_notice"] = (
                f"Added task for {added_count} day(s)."
            )
            st.rerun()
        else:
            st.info("Matching tasks already exist for those dates.")


def _render_study_log(day_key: str, today: date) -> None:
    """Render one date's per-category practice log."""
    is_future = date.fromisoformat(day_key) > today
    saved_logs = {
        row["category"]: row
        for row in db.list_study_logs(day_key, day_key)
    }

    with st.expander("Study log", key=f"study_log_expander_{day_key}"):
        if is_future:
            st.caption("Study logging is disabled for future dates.")

        with st.form(key=f"study_log_form_{day_key}"):
            questions_by_category: dict[str, int] = {}
            notes_by_category: dict[str, str] = {}
            for index, category in enumerate(STUDY_LOG_CATEGORIES):
                saved_log = saved_logs.get(category, {})
                st.markdown(f"**{category}**")
                questions_by_category[category] = st.number_input(
                    "Questions done",
                    min_value=0,
                    value=int(saved_log.get("questions_done", 0)),
                    step=1,
                    key=f"study_log_questions_{day_key}_{index}",
                    disabled=is_future,
                )
                notes_by_category[category] = st.text_input(
                    "Note",
                    value=saved_log.get("notes", ""),
                    max_chars=120,
                    key=f"study_log_note_{day_key}_{index}",
                    disabled=is_future,
                )

            submitted = st.form_submit_button(
                "Save log",
                key=f"study_log_submit_{day_key}",
                disabled=is_future,
            )

        if submitted:
            for category in STUDY_LOG_CATEGORIES:
                db.save_study_log(
                    day_key,
                    category,
                    questions_by_category[category],
                    notes_by_category[category].strip(),
                )
            st.session_state["study_log_notice"] = "Study log saved."
            st.rerun()


def _render_weekly_item_list(
    week_start: str, list_type: str, heading: str
) -> None:
    """Render one checklist for the selected week."""
    st.subheader(heading)
    with st.form(
        key=f"weekly_item_form_{week_start}_{list_type}",
        clear_on_submit=True,
        border=False,
    ):
        add_columns = st.columns([6, 1.2])
        title = add_columns[0].text_input(
            "Item",
            placeholder="+ Add item (press Enter)",
            label_visibility="collapsed",
            key=f"weekly_item_title_{week_start}_{list_type}",
        )
        submitted = add_columns[1].form_submit_button(
            "Add", key=f"weekly_item_submit_{week_start}_{list_type}"
        )
    if submitted:
        if title.strip():
            db.add_weekly_item(week_start, list_type, title.strip())
            st.rerun()
        else:
            st.warning("Type an item first.")

    items = db.list_weekly_items(week_start, list_type)
    if not items:
        st.caption("Nothing on this list yet.")
        return

    for item in items:
        item_columns = st.columns([6, 0.8])
        is_done = item_columns[0].checkbox(
            item["title"],
            value=bool(item["done"]),
            key=f"weekly_item_done_{item['item_id']}",
        )
        if is_done != bool(item["done"]):
            if not db.update_weekly_item_done(item["item_id"], is_done):
                st.error("The weekly item could not be updated.")

        if _delete_button(
            item_columns[1], f"weekly_item_delete_{item['item_id']}"
        ):
            if db.delete_weekly_item(item["item_id"]):
                st.rerun()
            else:
                st.error("The weekly item could not be deleted.")


def _render_weekly_dashboard(week_start: date, week_days: list[date]) -> None:
    """Render the weekly habits, lists, and reflection below the calendar."""
    week_key = week_start.isoformat()
    week_end = week_days[-1].isoformat()

    with st.container(border=True, key=f"weekly-dashboard-{week_key}"):
        st.header("Weekly check-in")
        st.subheader("Habit tracker")
        st.caption("Check off each habit for every day of this week.")

        habits = db.list_habits()
        checks = {
            (row["habit_id"], row["habit_date"]): bool(row["done"])
            for row in db.list_habit_checks(week_key, week_end)
        }
        if not habits:
            st.info("No habits to track yet.")
        for habit in habits:
            st.markdown(f"**{habit['habit_name']}**")
            day_columns = st.columns(7)
            for column, day in zip(day_columns, week_days):
                day_key = day.isoformat()
                old_value = checks.get((habit["habit_id"], day_key), False)
                is_done = column.checkbox(
                    day.strftime("%a %d"),
                    value=old_value,
                    key=f"habit_check_{habit['habit_id']}_{day_key}",
                    help=f"{habit['habit_name']} on {day_key}",
                )
                if is_done != old_value:
                    db.set_habit_check(habit["habit_id"], day_key, is_done)

        notes = db.get_weekly_planner(week_key)
        st.subheader("Learning skills & big goal")
        with st.form(key=f"weekly_skills_form_{week_key}"):
            learning_skills = st.text_area(
                "Learning skills",
                value=notes["learning_skills"],
                key=f"weekly_learning_skills_{week_key}",
            )
            big_goal = st.text_input(
                "Big goal this week",
                value=notes["big_goal"],
                key=f"weekly_big_goal_{week_key}",
            )
            save_skills = st.form_submit_button(
                "Save skills and goal",
                key=f"weekly_skills_submit_{week_key}",
            )

        if save_skills:
            db.save_weekly_planner(
                week_key,
                learning_skills.strip(),
                big_goal.strip(),
                notes["intention"],
                notes["wins"],
                notes["grateful_for"],
            )
            st.success("Learning skills and goal saved.")

        errands_column, problems_column = st.columns(2)
        with errands_column:
            _render_weekly_item_list(
                week_key, "errands", "Life & errands"
            )
        with problems_column:
            _render_weekly_item_list(
                week_key, "leetcode", "LeetCode problems"
            )

        notes = db.get_weekly_planner(week_key)
        st.subheader("Weekly reflection")
        with st.form(key=f"weekly_reflection_form_{week_key}"):
            intention = st.text_area(
                "Intention",
                value=notes["intention"],
                key=f"weekly_intention_{week_key}",
            )
            wins = st.text_area(
                "Wins",
                value=notes["wins"],
                key=f"weekly_wins_{week_key}",
            )
            grateful_for = st.text_area(
                "Grateful for",
                value=notes["grateful_for"],
                key=f"weekly_grateful_{week_key}",
            )
            save_reflection = st.form_submit_button(
                "Save reflection",
                key=f"weekly_reflection_submit_{week_key}",
            )

        if save_reflection:
            db.save_weekly_planner(
                week_key,
                notes["learning_skills"],
                notes["big_goal"],
                intention.strip(),
                wins.strip(),
                grateful_for.strip(),
            )
            st.success("Weekly reflection saved.")


def _render_exam_countdown(subjects: list[dict[str, Any]], today: date) -> None:
    """Show each subject's exam date and days remaining."""
    st.header("Days remaining to each exam")

    if not subjects:
        st.info("Add a subject below to see the days remaining to its exam.")
        return

    exam_subjects = sorted(
        subjects,
        key=lambda subject: (
            date.fromisoformat(subject["exam_date"]) < today,
            abs((date.fromisoformat(subject["exam_date"]) - today).days),
        ),
    )

    for subject in exam_subjects:
        exam_day = date.fromisoformat(subject["exam_date"])
        days_left = (exam_day - today).days
        with st.container(
            border=True, key=f"exam-card-{subject['subject_id']}"
        ):
            st.subheader(subject["subject_name"])
            st.write(f"Exam date: {exam_day.isoformat()}")
            if days_left < 0:
                days_label = "Exam over"
            elif days_left == 0:
                days_label = "Exam today"
            else:
                unit = "day" if days_left == 1 else "days"
                days_label = f"{days_left} {unit} left"

            if 0 <= days_left <= 7:
                st.warning(days_label)
            else:
                st.write(days_label)


def _render_week(subjects: list[dict[str, Any]]) -> None:
    """Show focus notes and study sessions for one Monday-to-Sunday week."""
    st.header("Weekly view")
    today = date.today()
    initial_week = _monday_of(today)
    st.session_state.setdefault("week_start", initial_week)
    st.session_state.setdefault("week_jump_date", initial_week)

    previous_column, today_column, next_column, jump_column = st.columns(
        [1, 1, 1, 2]
    )
    previous_clicked = previous_column.button("Prev", key="week_prev")
    today_clicked = today_column.button("Today", key="week_today")
    next_clicked = next_column.button("Next", key="week_next")

    week_start = st.session_state["week_start"]
    if previous_clicked:
        week_start -= timedelta(days=7)
        st.session_state["week_start"] = week_start
        st.session_state["week_jump_date"] = week_start
    elif today_clicked:
        week_start = initial_week
        st.session_state["week_start"] = week_start
        st.session_state["week_jump_date"] = today
    elif next_clicked:
        week_start += timedelta(days=7)
        st.session_state["week_start"] = week_start
        st.session_state["week_jump_date"] = week_start

    selected_date = jump_column.date_input(
        "Jump to any week", key="week_jump_date"
    )
    week_start = _monday_of(selected_date)
    st.session_state["week_start"] = week_start

    week_days = [week_start + timedelta(days=offset) for offset in range(7)]
    week_end = week_days[-1]
    st.caption(f"{week_start.isoformat()} to {week_end.isoformat()}")
    exam_dates = {subject["exam_date"] for subject in subjects}
    db.ensure_default_tasks(
        week_start.isoformat(),
        week_end.isoformat(),
        today.isoformat(),
        exam_dates,
    )

    # ---------- Pick a day (left) and see only that day (right) ----------
    if st.session_state.get("week_pick_for") != week_start:
        st.session_state["week_pick_for"] = week_start
        st.session_state["week_day_pick"] = (
            today.weekday() if week_start <= today <= week_end else 0
        )

    focus_by_date = {
        row["focus_date"]: row["focus_text"]
        for row in db.list_daily_focus(
            week_start.isoformat(), week_end.isoformat()
        )
    }
    subject_names = {
        subject["subject_id"]: subject["subject_name"] for subject in subjects
    }
    sessions_by_date: dict[str, list[dict[str, Any]]] = {}
    for session in db.list_study_sessions():
        if week_start.isoformat() <= session["planned_date"] <= week_end.isoformat():
            sessions_by_date.setdefault(session["planned_date"], []).append(
                session
            )

    def _day_label(index: int) -> str:
        day = week_days[index]
        marker = " ●" if day == today else ""
        return f"{day.strftime('%a')} {day.day}{marker}"

    side_column, day_column = st.columns([1, 5])
    with side_column:
        picked_index = st.radio(
            "Day",
            list(range(7)),
            format_func=_day_label,
            key="week_day_pick",
            label_visibility="collapsed",
        )

    day = week_days[picked_index]
    day_key = day.isoformat()
    is_today = day == today
    with day_column:
        with st.container(
            border=True,
            key="week-day-today" if is_today else f"week-day-{day_key}",
        ):
            today_badge = (
                '<span class="week-today-badge">Today</span>' if is_today else ""
            )
            st.markdown(
                f"""
                <div class="week-day-title">
                    {DAY_DOODLES[day.weekday()]}
                    <h3>{day.strftime("%A, %b %d")} {today_badge}</h3>
                </div>
                """,
                unsafe_allow_html=True,
            )

            def _save_focus(key_day: str = day_key) -> None:
                db.save_daily_focus(
                    key_day,
                    st.session_state.get(f"daily_focus_{key_day}", "").strip(),
                )

            st.text_input(
                "Focus for the day",
                value=focus_by_date.get(day_key, ""),
                placeholder="What is the one thing to finish today? (saves automatically)",
                key=f"daily_focus_{day_key}",
                on_change=_save_focus,
            )

            _render_day_items(day_key)

            day_sessions = sessions_by_date.get(day_key, [])
            if day_sessions:
                st.subheader("Study sessions")
                for session in day_sessions:
                    row = st.columns([7, 0.8])
                    row[0].write(
                        f"{subject_names[session['subject_id']]} - {session['topic']} "
                        f"({session['planned_minutes']} min, {session['status']})"
                    )
                    if _delete_button(
                        row[1], f"session_delete_week_{session['session_id']}"
                    ):
                        if db.delete_study_session(session["session_id"]):
                            st.rerun()
                        else:
                            st.error("The session could not be deleted.")

            _render_study_log(day_key, today)

    # ---------- Whole-week extras ----------
    st.divider()
    _render_date_range_task_form(today)

    weekly_totals = {category: 0 for category in STUDY_LOG_CATEGORIES}
    for row in db.list_study_logs(
        week_start.isoformat(), week_end.isoformat()
    ):
        if row["category"] in weekly_totals:
            weekly_totals[row["category"]] += row["questions_done"]

    st.subheader("Weekly study totals")
    total_columns = st.columns(len(STUDY_LOG_CATEGORIES))
    for column, category in zip(total_columns, STUDY_LOG_CATEGORIES):
        column.metric(category, f"{weekly_totals[category]} questions")

    _render_weekly_dashboard(week_start, week_days)


def _render_subjects_and_sessions() -> None:
    """Render the existing subject and study-session management tools."""
    st.header("Add subjects with exam dates")

    with st.form("add_subject_form"):
        subject_name = st.text_input(
            "Subject name", key="subject_name_input"
        )
        exam_date = st.date_input("Exam date", key="subject_exam_date")
        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"],
            key="subject_priority",
        )
        submitted = st.form_submit_button(
            "Add subject", key="add_subject_submit"
        )

    if submitted:
        clean_name = subject_name.strip()
        subjects = db.list_subjects()
        errors = []

        if not clean_name:
            errors.append("Enter a subject name.")
        elif any(
            subject["subject_name"].strip().casefold() == clean_name.casefold()
            for subject in subjects
        ):
            errors.append("A subject with that name already exists.")

        if exam_date < date.today():
            errors.append("The exam date cannot be in the past.")

        if errors:
            for error in errors:
                st.error(error)
        else:
            db.add_subject(clean_name, exam_date.isoformat(), priority)
            st.session_state["subject_notice"] = f"Added {clean_name}."
            st.rerun()

    subjects = sorted(db.list_subjects(), key=lambda subject: subject["exam_date"])
    st.header("Subjects")

    if subjects:
        st.dataframe(
            [
                {
                    "Subject": subject["subject_name"],
                    "Exam date": subject["exam_date"],
                    "Priority": subject["priority"],
                }
                for subject in subjects
            ],
            hide_index=True,
            width="stretch",
            key="subjects_table",
        )

        subject_by_id = {subject["subject_id"]: subject for subject in subjects}
        subject_ids = list(subject_by_id)
        selected_subject_id = st.selectbox(
            "Choose a subject to delete",
            subject_ids,
            format_func=lambda subject_id: (
                f"{subject_by_id[subject_id]['subject_name']} "
                f"({subject_by_id[subject_id]['exam_date']})"
            ),
            key="delete_subject_picker",
        )

        if st.button("Delete subject", key="delete_subject_button"):
            st.session_state["pending_delete_subject_id"] = selected_subject_id

        pending_subject_id = st.session_state.get("pending_delete_subject_id")
        pending_subject = subject_by_id.get(pending_subject_id)
        if pending_subject is not None:
            linked_sessions = [
                session
                for session in db.list_study_sessions()
                if session["subject_id"] == pending_subject_id
            ]
            st.warning(
                f"Delete {pending_subject['subject_name']}? "
                f"This will also delete its {len(linked_sessions)} study session(s)."
            )
            confirm_column, cancel_column = st.columns(2)
            if confirm_column.button(
                "Confirm delete", key="confirm_delete_subject"
            ):
                for session in linked_sessions:
                    if not db.delete_study_session(session["session_id"]):
                        st.error(
                            "A study session could not be deleted. "
                            "The subject was not deleted."
                        )
                        st.session_state.pop("pending_delete_subject_id", None)
                        break
                else:
                    if db.delete_subject(pending_subject_id):
                        st.session_state.pop("pending_delete_subject_id", None)
                        st.session_state["subject_notice"] = (
                            "Subject and its study sessions deleted."
                        )
                        st.rerun()
                    st.error("The subject could not be deleted.")
                    st.session_state.pop("pending_delete_subject_id", None)
            if cancel_column.button("Cancel", key="cancel_delete_subject"):
                st.session_state.pop("pending_delete_subject_id", None)
                st.rerun()
    elif st.session_state.get("pending_delete_subject_id") is not None:
        st.session_state.pop("pending_delete_subject_id", None)
    else:
        st.info("No subjects yet. Add one using the form above.")

    st.header("Plan study sessions")
    if subjects:
        subject_by_id = {subject["subject_id"]: subject for subject in subjects}
        subject_ids = list(subject_by_id)

        with st.form("plan_session_form"):
            planned_subject_id = st.selectbox(
                "Subject",
                subject_ids,
                format_func=lambda subject_id: subject_by_id[subject_id][
                    "subject_name"
                ],
                key="plan_subject_picker",
            )
            planned_date = st.date_input(
                "Session date", value=date.today(), key="plan_session_date"
            )
            topic = st.text_input("Topic", key="plan_session_topic")
            planned_minutes = st.number_input(
                "Planned minutes",
                min_value=0,
                value=60,
                step=15,
                key="plan_session_minutes",
            )
            session_submitted = st.form_submit_button(
                "Plan session", key="plan_session_submit"
            )

        if session_submitted:
            clean_topic = topic.strip()
            selected_subject = subject_by_id[planned_subject_id]
            errors = []

            if not clean_topic:
                errors.append("Enter a topic for the study session.")
            if planned_minutes <= 0:
                errors.append("Planned minutes must be greater than zero.")
            if planned_date < date.today():
                errors.append("The session date cannot be in the past.")
            if planned_date > date.fromisoformat(selected_subject["exam_date"]):
                errors.append(
                    "The session date cannot be after the subject's exam date."
                )

            if errors:
                for error in errors:
                    st.error(error)
            else:
                db.add_study_session(
                    planned_subject_id,
                    planned_date.isoformat(),
                    planned_minutes,
                    0,
                    clean_topic,
                    status="Planned",
                )
                st.session_state["study_session_notice"] = (
                    "Study session planned."
                )
                st.rerun()
    else:
        st.info("Add a subject above before planning a study session.")

    sessions = db.list_study_sessions()
    st.header("Record actual study time")
    recordable_sessions = [
        session
        for session in sessions
        if date.fromisoformat(session["planned_date"]) <= date.today()
    ]

    if recordable_sessions:
        subjects_by_id = {
            subject["subject_id"]: subject["subject_name"]
            for subject in subjects
        }
        session_by_id = {
            session["session_id"]: session for session in recordable_sessions
        }
        selected_session_id = st.selectbox(
            "Choose a session",
            list(session_by_id),
            format_func=lambda session_id: (
                f"{subjects_by_id[session_by_id[session_id]['subject_id']]} "
                f"- {session_by_id[session_id]['topic']} "
                f"- {session_by_id[session_id]['planned_date']}"
            ),
            key="record_session_picker",
        )
        selected_session = session_by_id[selected_session_id]
        actual_minutes = st.number_input(
            "Actual minutes",
            value=int(selected_session["actual_minutes"]),
            step=1,
            key=f"actual_minutes_{selected_session_id}",
            disabled=selected_session["status"] == "Missed",
        )

        if selected_session["status"] == "Missed":
            st.info("Reset this session to Planned before recording study time.")

        if st.button(
            "Save time",
            key="save_actual_time",
            disabled=selected_session["status"] == "Missed",
        ):
            if selected_session["status"] == "Missed":
                st.error("Missed sessions cannot have study time recorded.")
            elif actual_minutes <= 0:
                st.error("Actual minutes must be greater than zero.")
            elif actual_minutes > 1440:
                st.error("Actual minutes cannot be more than 1440.")
            elif _update_session(
                selected_session, actual_minutes, selected_session["status"]
            ):
                st.success("Actual study time saved.")
            else:
                st.error("The study session could not be updated.")
    else:
        st.info("No sessions dated today or earlier are available to record.")

    sessions = db.list_study_sessions()
    st.header("Mark sessions Completed or Missed")
    status_sessions = [
        session
        for session in sessions
        if date.fromisoformat(session["planned_date"]) <= date.today()
    ]

    if status_sessions:
        subjects_by_id = {
            subject["subject_id"]: subject["subject_name"]
            for subject in subjects
        }
        status_session_by_id = {
            session["session_id"]: session for session in status_sessions
        }
        selected_status_session_id = st.selectbox(
            "Choose a session to update",
            list(status_session_by_id),
            format_func=lambda session_id: (
                f"{subjects_by_id[status_session_by_id[session_id]['subject_id']]} "
                f"- {status_session_by_id[session_id]['topic']} "
                f"- {status_session_by_id[session_id]['planned_date']} "
                f"- {status_session_by_id[session_id]['status']}"
            ),
            key="status_session_picker",
        )
        selected_status_session = status_session_by_id[selected_status_session_id]
        completed_column, missed_column, reset_column = st.columns(3)

        if completed_column.button(
            "Mark completed", key="mark_session_completed"
        ):
            if selected_status_session["actual_minutes"] <= 0:
                st.error(
                    "Record actual study time first. If this session is Missed, "
                    "reset it to Planned before recording time."
                )
            elif _update_session(
                selected_status_session,
                selected_status_session["actual_minutes"],
                "Completed",
            ):
                st.session_state["session_status_notice"] = (
                    "Session marked Completed."
                )
                st.rerun()
            else:
                st.error("The session status could not be updated.")

        if missed_column.button("Mark missed", key="mark_session_missed"):
            if _update_session(selected_status_session, 0, "Missed"):
                st.session_state["session_status_notice"] = (
                    "Session marked Missed; actual minutes set to 0."
                )
                st.rerun()
            else:
                st.error("The session status could not be updated.")

        if reset_column.button(
            "Reset to planned", key="reset_session_planned"
        ):
            if _update_session(
                selected_status_session,
                selected_status_session["actual_minutes"],
                "Planned",
            ):
                st.session_state["session_status_notice"] = (
                    "Session reset to Planned."
                )
                st.rerun()
            else:
                st.error("The session status could not be updated.")
    else:
        st.info("No sessions dated today or earlier are available to update.")

    sessions = db.list_study_sessions()
    if sessions:
        subject_by_id = {
            subject["subject_id"]: subject["subject_name"]
            for subject in subjects
        }
        sessions.sort(key=lambda session: session["planned_date"])
        st.dataframe(
            [
                {
                    "Subject": subject_by_id[session["subject_id"]],
                    "Date": session["planned_date"],
                    "Topic": session["topic"],
                    "Planned minutes": session["planned_minutes"],
                    "Actual minutes": session["actual_minutes"],
                    "Session status": session["status"],
                }
                for session in sessions
            ],
            hide_index=True,
            width="stretch",
            key="sessions_table",
        )
    else:
        st.info("No study sessions planned yet.")


def _daily_question_target(
    category: str,
    day: date,
    plan: dict[str, Any],
    exam_dates: set[date],
) -> int:
    """Return a category's target for a date, respecting exam restrictions."""
    if day in exam_dates:
        return 0

    exam_soon = any(
        0 < (exam_day - day).days <= 7 for exam_day in exam_dates
    )
    if exam_soon and category != "Maths practice":
        return 0

    target_key = "weekend_target" if day.weekday() >= 5 else "weekday_target"
    return int(plan[target_key])


def _question_finish_date(
    category: str,
    remaining: int,
    logged_today: int,
    plan: dict[str, Any],
    start_date: date,
    exam_dates: set[date],
) -> date | None:
    """Find the earliest finish date from weekday/weekend rates and exams."""
    if remaining <= 0:
        return start_date

    weekday_target = int(plan["weekday_target"])
    weekend_target = int(plan["weekend_target"])
    weekly_target = weekday_target * 5 + weekend_target * 2
    if weekly_target == 0:
        return None

    blocked_dates: set[date] = set()
    for exam_day in exam_dates:
        if exam_day < start_date:
            continue
        blocked_dates.add(exam_day)
        if category != "Maths practice":
            blocked_dates.update(
                exam_day - timedelta(days=offset)
                for offset in range(1, 8)
                if exam_day - timedelta(days=offset) >= start_date
            )

    def base_target(day: date) -> int:
        return weekend_target if day.weekday() >= 5 else weekday_target

    lost_to_exams = sum(base_target(day) for day in blocked_dates)
    remaining_today_target = _daily_question_target(
        category, start_date, plan, exam_dates
    )
    today_already_counted = min(logged_today, remaining_today_target)
    lost_questions = lost_to_exams + today_already_counted

    def scheduled_total(day_count: int) -> int:
        full_weeks, extra_days = divmod(day_count, 7)
        total = full_weeks * weekly_target
        for offset in range(extra_days):
            total += base_target(
                start_date + timedelta(days=full_weeks * 7 + offset)
            )

        last_day = start_date + timedelta(days=day_count - 1)
        total -= sum(
            base_target(day)
            for day in blocked_dates
            if day <= last_day
        )
        if day_count:
            total -= today_already_counted
        return total

    max_days = (date.max - start_date).days + 1
    high = max(
        1,
        ((remaining + lost_questions + weekly_target - 1) // weekly_target)
        * 7,
    )
    high = min(high, max_days)
    if scheduled_total(high) < remaining:
        return None

    low = 1
    while low < high:
        middle = (low + high) // 2
        if scheduled_total(middle) >= remaining:
            high = middle
        else:
            low = middle + 1

    return start_date + timedelta(days=low - 1)


def _render_question_countdown(subjects: list[dict[str, Any]]) -> None:
    """Show remaining questions, today's target, and estimated finish dates."""
    st.header("Question countdown")
    plans = {
        plan["category"]: plan for plan in db.list_question_plans()
    }

    with st.expander("Edit question plan", key="question_plan_expander"):
        with st.form(key="question_plan_form"):
            edited_plans: dict[str, dict[str, int]] = {}
            for index, category in enumerate(QUESTION_CATEGORIES):
                plan = plans[category]
                st.markdown(f"**{category}**")
                columns = st.columns(3)
                edited_plans[category] = {
                    "questions_left": columns[0].number_input(
                        "Starting questions left",
                        min_value=0,
                        value=int(plan["questions_left"]),
                        key=f"question_plan_left_{index}",
                    ),
                    "weekday_target": columns[1].number_input(
                        "Per weekday",
                        min_value=0,
                        value=int(plan["weekday_target"]),
                        key=f"question_plan_weekday_{index}",
                    ),
                    "weekend_target": columns[2].number_input(
                        "Per weekend day",
                        min_value=0,
                        value=int(plan["weekend_target"]),
                        key=f"question_plan_weekend_{index}",
                    ),
                }

            submitted = st.form_submit_button(
                "Save question plan", key="save_question_plan"
            )

        if submitted:
            all_updated = True
            for category, values in edited_plans.items():
                if not db.update_question_plan(
                    category,
                    values["questions_left"],
                    values["weekday_target"],
                    values["weekend_target"],
                ):
                    all_updated = False
                    st.error(f"Could not update the {category} plan.")
            if all_updated:
                st.success("Question plan saved.")
            plans = {
                plan["category"]: plan for plan in db.list_question_plans()
            }

    today = date.today()
    exam_dates = {
        date.fromisoformat(subject["exam_date"])
        for subject in subjects
    }
    logged_totals = {category: 0 for category in QUESTION_CATEGORIES}
    logged_today = {category: 0 for category in QUESTION_CATEGORIES}
    for row in db.list_study_logs("0001-01-01", "9999-12-31"):
        category = row["category"]
        if category in logged_totals:
            logged_totals[category] += row["questions_done"]
            if row["log_date"] == today.isoformat():
                logged_today[category] += row["questions_done"]

    rows = []
    for category in QUESTION_CATEGORIES:
        plan = plans[category]
        remaining = max(
            0, int(plan["questions_left"]) - logged_totals[category]
        )
        today_target = _daily_question_target(
            category, today, plan, exam_dates
        )
        today_target = min(
            remaining,
            max(0, today_target - logged_today[category]),
        )
        if remaining == 0:
            finish_label = "Complete"
        elif (
            int(plan["weekday_target"]) == 0
            and int(plan["weekend_target"]) == 0
        ):
            finish_label = "No daily target"
        else:
            finish_date = _question_finish_date(
                category,
                remaining,
                logged_today[category],
                plan,
                today,
                exam_dates,
            )
            finish_label = (
                finish_date.isoformat()
                if finish_date is not None
                else "Beyond date range"
            )

        rows.append(
            {
                "Category": category,
                "Remaining": remaining,
                "Today's target": today_target,
                "Finish date": finish_label,
            }
        )

    st.dataframe(
        rows,
        hide_index=True,
        width="stretch",
        key="question_countdown_table",
    )


def _render_progress(subjects: list[dict[str, Any]]) -> None:
    """Show planned/actual study totals and question countdown."""
    st.header("Planned vs actual study time")
    sessions = db.list_study_sessions()

    if not sessions:
        st.info("Add a study session to compare planned and actual study time.")
        _render_question_countdown(subjects)
        return

    totals_by_subject = {
        subject["subject_id"]: {
            "Subject": subject["subject_name"],
            "Planned minutes": 0,
            "Actual minutes": 0,
        }
        for subject in subjects
    }

    for session in sessions:
        totals = totals_by_subject[session["subject_id"]]
        totals["Planned minutes"] += session["planned_minutes"]
        totals["Actual minutes"] += session["actual_minutes"] or 0

    chart_data = list(totals_by_subject.values())
    st.bar_chart(
        chart_data,
        x="Subject",
        y=["Planned minutes", "Actual minutes"],
        color=CHART_COLORS[(ACTIVE_THEME, ACTIVE_MODE)],
        stack=False,
    )

    total_planned = sum(row["Planned minutes"] for row in chart_data)
    total_actual = sum(row["Actual minutes"] for row in chart_data)
    percentage = (
        f"{total_actual / total_planned * 100:.1f}%"
        if total_planned > 0
        else "N/A (no planned minutes)"
    )
    planned_column, actual_column, percentage_column = st.columns(3)
    planned_column.metric("Total planned", f"{total_planned} min")
    actual_column.metric("Total actual", f"{total_actual} min")
    percentage_column.metric("Percentage achieved", percentage)
    _render_question_countdown(subjects)


db.ensure_question_plan_defaults()
db.ensure_default_habits()
today = date.today()
db.rollover_unfinished_tasks(today.isoformat())
subjects = db.list_subjects()
current_week_end = _monday_of(today) + timedelta(days=6)
db.ensure_default_tasks(
    today.isoformat(),
    current_week_end.isoformat(),
    today.isoformat(),
    {subject["exam_date"] for subject in subjects},
)

theme_column, mode_column = st.columns(2)
next_theme = "Soft" if ACTIVE_THEME == "Chic" else "Chic"
next_mode = "Dark" if ACTIVE_MODE == "Light" else "Light"
if theme_column.button(
    f"Switch theme: {next_theme}",
    key="switch_visual_theme",
):
    db.save_ui_preference("theme", next_theme)
    st.rerun()
if mode_column.button(
    f"Switch to {next_mode.lower()} mode",
    key="switch_color_mode",
):
    db.save_ui_preference("mode", next_mode)
    st.rerun()

st.title("My Study Planner")
_render_today_task_progress(today)
for notice_key in (
    "session_status_notice",
    "subject_notice",
    "study_session_notice",
    "study_log_notice",
    "task_notice",
):
    notice = st.session_state.pop(notice_key, None)
    if notice:
        st.success(notice)

_render_exam_countdown(subjects, today)

week_tab, subjects_tab, progress_tab = st.tabs(
    ["Week", "Subjects & sessions", "Progress"],
    key="planner_tabs",
)

with week_tab:
    _render_week(subjects)

with subjects_tab:
    _render_subjects_and_sessions()

with progress_tab:
    _render_progress(subjects)
