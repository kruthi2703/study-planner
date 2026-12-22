"""The Week tab: one day at a time, plus weekly lists and reflection."""

import json
import uuid
from datetime import date, time, timedelta
from html import escape
from typing import Any

import streamlit as st

import clock
import db
from common import (
    TASK_CATEGORY_COLORS_BY_MODE,
    _delete_button,
    _monday_of,
    _render_session_editor,
    active_look,
)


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

        category_color = TASK_CATEGORY_COLORS_BY_MODE[active_look()].get(task["category"], "#141010")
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


def _render_week(subjects: list[dict[str, Any]]) -> None:
    """Show focus notes and study sessions for one Monday-to-Sunday week."""
    today = clock.today()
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
