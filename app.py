from datetime import date, timedelta
from math import pi
from typing import Any

import streamlit as st

import clock
import db
import style
import timer
from common import _monday_of, active_look
from progress_view import _render_progress
from subjects_view import _render_subjects_and_sessions
from week_view import _render_week


st.set_page_config(page_title="My Study Planner", layout="wide")
db.create_tables()
ACTIVE_THEME, ACTIVE_MODE = active_look()
style.apply_styles(ACTIVE_THEME, ACTIVE_MODE)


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


def _render_exam_countdown(subjects: list[dict[str, Any]], today: date) -> None:
    """Show each subject's exam date and days remaining."""
    st.subheader("Days to each exam")

    if not subjects:
        st.info("Add a subject below to see the days remaining to its exam.")
        return

    def next_exam(subject: dict) -> date:
        upcoming = db.next_exam_date(subject["subject_name"], today.isoformat())
        return date.fromisoformat(upcoming or subject["exam_date"])

    exam_subjects = sorted(
        subjects,
        key=lambda subject: (
            next_exam(subject) < today,
            abs((next_exam(subject) - today).days),
        ),
    )

    columns_per_row = 4
    for start in range(0, len(exam_subjects), columns_per_row):
        row_subjects = exam_subjects[start:start + columns_per_row]
        columns = st.columns(columns_per_row)
        for column, subject in zip(columns, row_subjects):
            exam_day = next_exam(subject)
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


db.ensure_default_habits()
today = clock.today()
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
