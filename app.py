import json
import uuid
from datetime import date, time, timedelta
from html import escape
from math import pi
from typing import Any

import streamlit as st

import db
import style
import timer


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


SESSION_STATUSES = ["Planned", "Completed", "Missed"]


def _render_session_editor(
    session: dict[str, Any], exam_date: str, scope: str
) -> None:
    """Edit form for one study session (date, topic, minutes, status)."""
    session_id = session["session_id"]
    tag = f"{scope}_{session_id}"
    with st.form(f"session_edit_form_{tag}", border=False):
        top_columns = st.columns([2.5, 4, 1.6, 1.6])
        new_date = top_columns[0].date_input(
            "Date",
            value=date.fromisoformat(session["planned_date"]),
            key=f"session_edit_date_{tag}",
        )
        new_topic = top_columns[1].text_input(
            "Topic", value=session["topic"], key=f"session_edit_topic_{tag}"
        )
        new_planned = top_columns[2].number_input(
            "Planned min",
            min_value=0,
            value=int(session["planned_minutes"]),
            step=15,
            key=f"session_edit_planned_{tag}",
        )
        new_actual = top_columns[3].number_input(
            "Actual min",
            min_value=0,
            max_value=1440,
            value=int(session["actual_minutes"] or 0),
            step=5,
            key=f"session_edit_actual_{tag}",
        )
        new_status = st.selectbox(
            "Status",
            SESSION_STATUSES,
            index=SESSION_STATUSES.index(session["status"]),
            key=f"session_edit_status_{tag}",
        )
        save_column, cancel_column, _ = st.columns([1, 1, 6])
        saved = save_column.form_submit_button(
            "Save", key=f"session_edit_save_{tag}"
        )
        cancelled = cancel_column.form_submit_button(
            "Cancel", key=f"session_edit_cancel_{tag}"
        )

    if cancelled:
        st.session_state.pop("editing_session", None)
        st.rerun()
    if saved:
        if not new_topic.strip():
            st.error("Enter a topic.")
        elif new_planned <= 0:
            st.error("Planned minutes must be greater than zero.")
        elif new_date > date.fromisoformat(exam_date):
            st.error("The session date cannot be after the exam date.")
        else:
            if new_status == "Missed":
                new_actual = 0
            elif new_status == "Completed" and new_actual <= 0:
                new_actual = new_planned
            if db.update_study_session(
                session_id,
                session["subject_id"],
                new_date.isoformat(),
                new_planned,
                new_actual,
                new_topic.strip(),
                new_status,
            ):
                st.session_state.pop("editing_session", None)
                st.toast("Study session updated.", icon="✅")
                st.rerun()
            else:
                st.error("The session could not be updated.")


def _render_day_sessions(
    day_key: str,
    today: date,
    subjects: list[dict[str, Any]],
    day_sessions: list[dict[str, Any]],
) -> None:
    """Study sessions for one day: quick add, edit, delete."""
    st.subheader("Study sessions")
    subject_by_id = {subject["subject_id"]: subject for subject in subjects}

    if subjects:
        with st.form(
            f"day_session_form_{day_key}", clear_on_submit=True, border=False
        ):
            add_columns = st.columns([3, 4, 1.6, 1.2])
            subject_id = add_columns[0].selectbox(
                "Subject",
                list(subject_by_id),
                format_func=lambda sid: subject_by_id[sid]["subject_name"],
                label_visibility="collapsed",
                key=f"day_session_subject_{day_key}",
            )
            topic = add_columns[1].text_input(
                "Topic",
                placeholder="+ New study session (topic)",
                label_visibility="collapsed",
                key=f"day_session_topic_{day_key}",
            )
            minutes = add_columns[2].number_input(
                "Minutes",
                min_value=0,
                value=60,
                step=15,
                label_visibility="collapsed",
                key=f"day_session_minutes_{day_key}",
            )
            submitted = add_columns[3].form_submit_button(
                "Add", key=f"day_session_submit_{day_key}"
            )
        if submitted:
            exam_date = subject_by_id[subject_id]["exam_date"]
            if not topic.strip():
                st.warning("Type a topic first.")
            elif minutes <= 0:
                st.warning("Minutes must be greater than zero.")
            elif day_key < today.isoformat():
                st.warning("You can't plan a session on a past day.")
            elif day_key > exam_date:
                st.warning("That day is after this subject's exam date.")
            else:
                db.add_study_session(
                    subject_id, day_key, minutes, 0, topic.strip(), status="Planned"
                )
                st.rerun()
    else:
        st.caption("Add a subject in the Subjects tab to plan sessions.")

    for session in day_sessions:
        subject = subject_by_id.get(session["subject_id"])
        subject_name = subject["subject_name"] if subject else "Subject"
        row = st.columns([7, 0.8, 0.8])
        row[0].markdown(
            f"**{escape(subject_name)}** · {escape(session['topic'])} "
            f"<small>({session['planned_minutes']} min planned, "
            f"{session['actual_minutes'] or 0} done, {session['status']})</small>",
            unsafe_allow_html=True,
        )
        if row[1].button("✎", key=f"session_edit_{session['session_id']}", help="Edit"):
            st.session_state["editing_session"] = session["session_id"]
            st.rerun()
        if _delete_button(row[2], f"session_delete_week_{session['session_id']}"):
            if db.delete_study_session(session["session_id"]):
                st.rerun()
            else:
                st.error("The session could not be deleted.")
        if st.session_state.get("editing_session") == session["session_id"] and subject:
            _render_session_editor(session, subject["exam_date"], "day")
    if not day_sessions:
        st.caption("No study sessions yet.")


DEFAULT_WEEK_LISTS = [
    {"id": "errands", "title": "Life & errands"},
    {"id": "leetcode", "title": "LeetCode problems"},
]


def _load_week_lists() -> list[dict[str, str]]:
    """Return the customizable weekly lists (name + id)."""
    try:
        saved = json.loads(db.get_ui_preference("week_lists", ""))
        lists = [
            {"id": str(item["id"]), "title": str(item["title"])}
            for item in saved
        ]
        return lists
    except (ValueError, TypeError, KeyError):
        return [dict(item) for item in DEFAULT_WEEK_LISTS]


def _save_week_lists(lists: list[dict[str, str]]) -> None:
    db.save_ui_preference("week_lists", json.dumps(lists))


def _render_weekly_item_list(
    week_start: str,
    list_type: str,
    heading: str,
    editing: bool = False,
) -> None:
    """Render one checklist for the selected week."""
    if editing:
        title_columns = st.columns([6, 0.8], vertical_alignment="center")
        new_title = title_columns[0].text_input(
            "List name",
            value=heading,
            key=f"week_list_title_{list_type}_{heading}",
            label_visibility="collapsed",
        )
        if new_title.strip() and new_title.strip() != heading:
            lists = _load_week_lists()
            for item in lists:
                if item["id"] == list_type:
                    item["title"] = new_title.strip()
            _save_week_lists(lists)
            st.toast("List renamed.", icon="✅")
            st.rerun()
        if _delete_button(title_columns[1], f"week_list_delete_{list_type}"):
            st.session_state["pending_delete_list"] = list_type
        if st.session_state.get("pending_delete_list") == list_type:
            st.warning(f"Delete '{heading}' and all its items?")
            yes_column, no_column = st.columns(2)
            if yes_column.button("Yes, delete", key=f"week_list_confirm_{list_type}"):
                _save_week_lists(
                    [item for item in _load_week_lists() if item["id"] != list_type]
                )
                db.delete_weekly_items_by_type(list_type)
                st.session_state.pop("pending_delete_list", None)
                st.toast("List deleted.", icon="🗑️")
                st.rerun()
            if no_column.button("Cancel", key=f"week_list_cancel_{list_type}"):
                st.session_state.pop("pending_delete_list", None)
                st.rerun()
    else:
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


def _render_day_habits(day_key: str) -> None:
    """Habit checkboxes for the selected day, with add / rename / delete."""
    habits = db.list_habits()
    head_columns = st.columns([6, 2], vertical_alignment="center")
    head_columns[0].subheader("Habits")
    editing = head_columns[1].toggle("Edit", key="habit_edit_mode")

    if editing:
        for habit in habits:
            row = st.columns([7, 0.8])
            new_name = row[0].text_input(
                "Habit name",
                value=habit["habit_name"],
                key=f"habit_name_{habit['habit_id']}",
                label_visibility="collapsed",
            )
            clean_name = new_name.strip()
            if clean_name and clean_name != habit["habit_name"]:
                if db.rename_habit(habit["habit_id"], clean_name):
                    st.toast("Habit renamed.", icon="✅")
                    st.rerun()
                else:
                    st.error(f"A habit named '{clean_name}' already exists.")
            if _delete_button(row[1], f"habit_delete_{habit['habit_id']}"):
                db.delete_habit(habit["habit_id"])
                st.toast("Habit deleted.", icon="🗑️")
                st.rerun()
        with st.form("habit_add_form", clear_on_submit=True, border=False):
            add_columns = st.columns([7, 1.2])
            new_habit = add_columns[0].text_input(
                "New habit",
                placeholder="+ New habit (press Enter to add)",
                label_visibility="collapsed",
                key="habit_new_name",
            )
            habit_submitted = add_columns[1].form_submit_button(
                "Add", key="habit_add_submit"
            )
        if habit_submitted:
            if not new_habit.strip():
                st.warning("Type a habit first.")
            elif db.add_habit(new_habit.strip()):
                st.rerun()
            else:
                st.warning("That habit already exists.")
        return

    if not habits:
        st.caption("No habits yet. Turn on Edit to add one.")
        return
    checks = {
        (row["habit_id"], row["habit_date"]): bool(row["done"])
        for row in db.list_habit_checks(day_key, day_key)
    }
    for habit in habits:
        old_value = checks.get((habit["habit_id"], day_key), False)
        is_done = st.checkbox(
            habit["habit_name"],
            value=old_value,
            key=f"habit_check_{habit['habit_id']}_{day_key}",
        )
        if is_done != old_value:
            db.set_habit_check(habit["habit_id"], day_key, is_done)


def _render_weekly_dashboard(week_start: date, week_days: list[date]) -> None:
    """Customizable weekly lists and reflection below the selected day."""
    week_key = week_start.isoformat()

    head_columns = st.columns([6, 2], vertical_alignment="center")
    head_columns[0].header("This week")
    editing = head_columns[1].toggle("Customize", key="week_lists_edit_mode")

    lists = _load_week_lists()
    if not lists:
        st.caption("No lists yet. Turn on Customize to add one.")
    for start in range(0, len(lists), 2):
        columns = st.columns(2)
        for column, week_list in zip(columns, lists[start:start + 2]):
            with column:
                _render_weekly_item_list(
                    week_key, week_list["id"], week_list["title"], editing
                )

    if editing:
        with st.form("week_list_add_form", clear_on_submit=True, border=False):
            add_columns = st.columns([7, 1.4])
            list_name = add_columns[0].text_input(
                "New list",
                placeholder="+ New list name (e.g. Reading, Gym, Projects)",
                label_visibility="collapsed",
                key="week_list_new_name",
            )
            list_submitted = add_columns[1].form_submit_button(
                "Add list", key="week_list_add_submit"
            )
        if list_submitted:
            if list_name.strip():
                _save_week_lists(
                    lists
                    + [{"id": f"list-{uuid.uuid4().hex[:8]}", "title": list_name.strip()}]
                )
                st.rerun()
            else:
                st.warning("Type a list name first.")

    notes = db.get_weekly_planner(week_key)
    edit_key = f"reflection_editing_{week_key}"
    fields = (
        ("Intention", "intention"),
        ("Wins", "wins"),
        ("Grateful for", "grateful_for"),
    )
    has_notes = any((notes[field] or "").strip() for _, field in fields)

    st.subheader("Weekly reflection")
    if has_notes and not st.session_state.get(edit_key):
        for label, field in fields:
            st.markdown(f"**{label}**")
            st.markdown(escape(notes[field] or "—").replace("\n", "  \n"))
        edit_column, clear_column, _ = st.columns([1, 1, 6])
        if edit_column.button("Edit", key=f"reflection_edit_{week_key}"):
            st.session_state[edit_key] = True
            st.rerun()
        if clear_column.button("Clear", key=f"reflection_clear_{week_key}"):
            db.save_weekly_planner(
                week_key, notes["learning_skills"], notes["big_goal"], "", "", ""
            )
            st.toast("Weekly reflection cleared.", icon="🗑️")
            st.rerun()
    else:
        with st.form(key=f"weekly_reflection_form_{week_key}", border=False):
            values = {
                field: st.text_area(
                    label,
                    value=notes[field],
                    key=f"weekly_{field}_{week_key}",
                )
                for label, field in fields
            }
            save_reflection = st.form_submit_button(
                "Save reflection", key=f"weekly_reflection_submit_{week_key}"
            )
        if save_reflection:
            db.save_weekly_planner(
                week_key,
                notes["learning_skills"],
                notes["big_goal"],
                values["intention"].strip(),
                values["wins"].strip(),
                values["grateful_for"].strip(),
            )
            st.session_state[edit_key] = False
            st.toast("Weekly reflection saved.", icon="✅")
            st.rerun()


def _render_exam_countdown(subjects: list[dict[str, Any]], today: date) -> None:
    """Show each subject's exam date and days remaining."""
    st.subheader("Days to each exam")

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

    columns_per_row = 4
    for start in range(0, len(exam_subjects), columns_per_row):
        row_subjects = exam_subjects[start:start + columns_per_row]
        columns = st.columns(columns_per_row)
        for column, subject in zip(columns, row_subjects):
            exam_day = date.fromisoformat(subject["exam_date"])
            days_left = (exam_day - today).days
            if days_left < 0:
                days_label = "Exam over"
            elif days_left == 0:
                days_label = "Today!"
            else:
                days_label = f"{days_left} {'day' if days_left == 1 else 'days'}"
            column.metric(
                f"{subject['subject_name']} · {exam_day.strftime('%d %b')}",
                days_label,
            )


def _render_week(subjects: list[dict[str, Any]]) -> None:
    """Show focus notes and study sessions for one Monday-to-Sunday week."""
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

            _render_day_items(day_key)

            _render_day_sessions(
                day_key, today, subjects, sessions_by_date.get(day_key, [])
            )

            _render_day_habits(day_key)

    # ---------- Whole-week extras ----------
    st.divider()
    _render_weekly_dashboard(week_start, week_days)


def _render_subjects_and_sessions() -> None:
    """One card per subject, with its study sessions inside."""
    today = date.today()

    with st.form("add_subject_form", clear_on_submit=True, border=False):
        add_columns = st.columns([4, 2.5, 2, 1.3], vertical_alignment="bottom")
        subject_name = add_columns[0].text_input(
            "New subject",
            placeholder="+ New subject (press Enter to add)",
            key="subject_name_input",
        )
        exam_date = add_columns[1].date_input(
            "Exam date", value=today, key="subject_exam_date"
        )
        priority = add_columns[2].selectbox(
            "Priority", ["High", "Medium", "Low"], key="subject_priority"
        )
        submitted = add_columns[3].form_submit_button(
            "Add", key="add_subject_submit"
        )

    if submitted:
        clean_name = subject_name.strip()
        existing = db.list_subjects()
        if not clean_name:
            st.error("Enter a subject name.")
        elif any(
            subject["subject_name"].strip().casefold() == clean_name.casefold()
            for subject in existing
        ):
            st.error("A subject with that name already exists.")
        elif exam_date < today:
            st.error("The exam date cannot be in the past.")
        else:
            db.add_subject(clean_name, exam_date.isoformat(), priority)
            st.session_state["subject_notice"] = f"Added {clean_name}."
            st.rerun()

    subjects = sorted(db.list_subjects(), key=lambda subject: subject["exam_date"])
    if not subjects:
        st.info("No subjects yet. Add your first one above.")
        return

    sessions_by_subject: dict[int, list[dict[str, Any]]] = {}
    for session in sorted(
        db.list_study_sessions(), key=lambda row: row["planned_date"]
    ):
        sessions_by_subject.setdefault(session["subject_id"], []).append(session)

    for subject in subjects:
        subject_id = subject["subject_id"]
        exam_day = date.fromisoformat(subject["exam_date"])
        days_left = (exam_day - today).days
        subject_sessions = sessions_by_subject.get(subject_id, [])

        with st.container(border=True, key=f"subject-card-{subject_id}"):
            head_columns = st.columns([8, 0.8])
            head_columns[0].subheader(subject["subject_name"])
            head_columns[0].caption(
                f"Exam {subject['exam_date']} · "
                f"{max(days_left, 0)} day(s) left · {subject['priority']} priority"
            )
            if _delete_button(head_columns[1], f"subject_delete_{subject_id}"):
                st.session_state["pending_delete_subject_id"] = subject_id

            if st.session_state.get("pending_delete_subject_id") == subject_id:
                st.warning(
                    f"Delete {subject['subject_name']} and its "
                    f"{len(subject_sessions)} study session(s)?"
                )
                confirm_column, cancel_column = st.columns(2)
                if confirm_column.button(
                    "Yes, delete", key=f"confirm_delete_subject_{subject_id}"
                ):
                    failed = False
                    for session in subject_sessions:
                        if not db.delete_study_session(session["session_id"]):
                            failed = True
                            break
                    st.session_state.pop("pending_delete_subject_id", None)
                    if failed or not db.delete_subject(subject_id):
                        st.error("The subject could not be deleted.")
                    else:
                        st.session_state["subject_notice"] = "Subject deleted."
                        st.rerun()
                if cancel_column.button(
                    "Cancel", key=f"cancel_delete_subject_{subject_id}"
                ):
                    st.session_state.pop("pending_delete_subject_id", None)
                    st.rerun()

            # ----- quick add a session -----
            with st.form(
                f"plan_session_form_{subject_id}",
                clear_on_submit=True,
                border=False,
            ):
                plan_columns = st.columns([2.5, 4, 1.6, 1.2], vertical_alignment="bottom")
                planned_date = plan_columns[0].date_input(
                    "Session date",
                    value=today,
                    key=f"plan_session_date_{subject_id}",
                )
                topic = plan_columns[1].text_input(
                    "Topic",
                    placeholder="+ New study session (topic)",
                    key=f"plan_session_topic_{subject_id}",
                )
                planned_minutes = plan_columns[2].number_input(
                    "Minutes",
                    min_value=0,
                    value=60,
                    step=15,
                    key=f"plan_session_minutes_{subject_id}",
                )
                session_submitted = plan_columns[3].form_submit_button(
                    "Add", key=f"plan_session_submit_{subject_id}"
                )
            if session_submitted:
                if not topic.strip():
                    st.error("Enter a topic for the session.")
                elif planned_minutes <= 0:
                    st.error("Minutes must be greater than zero.")
                elif planned_date < today:
                    st.error("The session date cannot be in the past.")
                elif planned_date > exam_day:
                    st.error("The session date cannot be after the exam date.")
                else:
                    db.add_study_session(
                        subject_id,
                        planned_date.isoformat(),
                        planned_minutes,
                        0,
                        topic.strip(),
                        status="Planned",
                    )
                    st.rerun()

            # ----- session rows -----
            if not subject_sessions:
                st.caption("No study sessions yet.")
            for session in subject_sessions:
                session_id = session["session_id"]
                stored_actual = int(session["actual_minutes"] or 0)
                stored_status = session["status"]
                can_update = date.fromisoformat(session["planned_date"]) <= today
                row = st.columns([4, 1.4, 2, 0.7, 0.7], vertical_alignment="center")
                row[0].markdown(
                    f"**{session['planned_date']}** · {escape(session['topic'])} "
                    f"<small>({session['planned_minutes']} min planned)</small>",
                    unsafe_allow_html=True,
                )
                state_tag = f"{session_id}_{stored_status}_{stored_actual}"
                actual_input = row[1].number_input(
                    "Actual minutes",
                    min_value=0,
                    max_value=1440,
                    value=stored_actual,
                    step=5,
                    key=f"actual_{state_tag}",
                    label_visibility="collapsed",
                    disabled=(not can_update) or stored_status == "Missed",
                    help="Actual minutes studied",
                )
                status_input = row[2].selectbox(
                    "Status",
                    ["Planned", "Completed", "Missed"],
                    index=["Planned", "Completed", "Missed"].index(stored_status),
                    key=f"status_{state_tag}",
                    label_visibility="collapsed",
                    disabled=not can_update,
                )
                if (status_input, actual_input) != (stored_status, stored_actual):
                    new_actual = actual_input
                    if status_input == "Missed":
                        new_actual = 0
                    elif status_input == "Completed" and new_actual <= 0:
                        new_actual = int(session["planned_minutes"])
                    if _update_session(session, new_actual, status_input):
                        st.rerun()
                    else:
                        st.error("The session could not be updated.")
                if row[3].button("✎", key=f"session_edit_subj_{session_id}", help="Edit"):
                    st.session_state["editing_session"] = session_id
                    st.rerun()
                if _delete_button(row[4], f"session_delete_{session_id}"):
                    if db.delete_study_session(session_id):
                        st.rerun()
                    else:
                        st.error("The session could not be deleted.")
                if st.session_state.get("editing_session") == session_id:
                    _render_session_editor(session, subject["exam_date"], "subj")


def _render_progress(subjects: list[dict[str, Any]]) -> None:
    """Show planned/actual study totals and question countdown."""
    st.header("Planned vs actual study time")
    sessions = db.list_study_sessions()

    if not sessions:
        st.info("Add a study session to compare planned and actual study time.")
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
    "task_notice",
    "timer_notice",
):
    notice = st.session_state.pop(notice_key, None)
    if notice:
        st.toast(notice, icon="✅")

_render_exam_countdown(subjects, today)

week_tab, timer_tab, subjects_tab, progress_tab = st.tabs(
    ["Week", "Timer", "Subjects", "Progress"],
    key="planner_tabs",
)

with week_tab:
    _render_week(subjects)

with timer_tab:
    timer.render(subjects)

with subjects_tab:
    _render_subjects_and_sessions()

with progress_tab:
    _render_progress(subjects)
