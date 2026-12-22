"""Helpers shared by the planner views."""

from datetime import date, timedelta
from typing import Any

import streamlit as st

import db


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


CHART_COLORS = {
    ("Chic", "Light"): ["#F4A6C1", "#B0004B"],
    ("Chic", "Dark"): ["#F7B6C7", "#F06B8A"],
    ("Soft", "Light"): ["#26708A", "#9A6211"],
    ("Soft", "Dark"): ["#8FD7E8", "#F9D976"],
}


def active_look() -> tuple[str, str]:
    """Return the saved (theme, mode), falling back to the defaults."""
    theme = db.get_ui_preference("theme", "Chic")
    mode = db.get_ui_preference("mode", "Light")
    return (
        theme if theme in {"Chic", "Soft"} else "Chic",
        mode if mode in {"Light", "Dark"} else "Light",
    )


SESSION_STATUSES = ["Planned", "Completed", "Missed"]


def _delete_button(container: Any, key: str) -> bool:
    """Small delete button used on every list row."""
    return container.button("✕", key=key, help="Delete")


def _monday_of(day: date) -> date:
    """Return the Monday in the same week as the given date."""
    return day - timedelta(days=day.weekday())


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
