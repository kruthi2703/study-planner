"""The Subjects tab: subject cards and their study sessions."""

from datetime import date
from html import escape
from typing import Any

import streamlit as st

import clock
import db
from common import _delete_button, _render_session_editor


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


def _render_subjects_and_sessions() -> None:
    """One card per subject, with its study sessions inside."""
    today = clock.today()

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

            with st.expander("Edit subject"):
                with st.form(f"subject_edit_form_{subject_id}", border=False):
                    new_name = st.text_input(
                        "Name",
                        value=subject["subject_name"],
                        key=f"subject_edit_name_{subject_id}",
                    )
                    new_date = st.date_input(
                        "Exam date",
                        value=exam_day,
                        key=f"subject_edit_date_{subject_id}",
                    )
                    priorities = ["High", "Medium", "Low"]
                    new_priority = st.selectbox(
                        "Priority",
                        priorities,
                        index=priorities.index(subject["priority"]),
                        key=f"subject_edit_priority_{subject_id}",
                    )
                    saved = st.form_submit_button(
                        "Save", key=f"subject_edit_save_{subject_id}"
                    )
                if saved:
                    name = new_name.strip()
                    if not name:
                        st.error("Enter a subject name.")
                    elif any(
                        other["subject_id"] != subject_id
                        and other["subject_name"].casefold() == name.casefold()
                        for other in subjects
                    ):
                        st.error("A subject with that name already exists.")
                    elif any(
                        row["planned_date"] > new_date.isoformat()
                        for row in subject_sessions
                    ):
                        st.error("Some sessions are after that date. Move them first.")
                    else:
                        db.update_subject(
                            subject_id, name, new_date.isoformat(), new_priority
                        )
                        st.session_state["subject_notice"] = f"Updated {name}."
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
