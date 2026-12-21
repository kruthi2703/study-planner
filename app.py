from datetime import date
from typing import Any

import streamlit as st

import db
import style


st.set_page_config(page_title="My Study Planner", layout="wide")
style.apply_styles()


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


db.create_tables()

st.title("My Study Planner")
status_notice = st.session_state.pop("session_status_notice", None)
if status_notice:
    st.success(status_notice)

subject_notice = st.session_state.pop("subject_notice", None)
if subject_notice:
    st.success(subject_notice)

subjects = db.list_subjects()
today = date.today()
st.header("Days remaining to each exam")

if subjects:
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
        with st.container(border=True):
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
else:
    st.info("Add a subject below to see the days remaining to its exam.")

st.header("Add subjects with exam dates")

with st.form("add_subject_form"):
    subject_name = st.text_input("Subject name")
    exam_date = st.date_input("Exam date")
    priority = st.selectbox("Priority", ["High", "Medium", "Low"])
    submitted = st.form_submit_button("Add subject")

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
    )

    if st.button("Delete subject"):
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
        if confirm_column.button("Confirm delete"):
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
                    st.success("Subject and its study sessions deleted.")
                    st.rerun()
                st.error("The subject could not be deleted.")
                st.session_state.pop("pending_delete_subject_id", None)
        if cancel_column.button("Cancel"):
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
            format_func=lambda subject_id: subject_by_id[subject_id]["subject_name"],
        )
        planned_date = st.date_input("Session date", value=date.today())
        topic = st.text_input("Topic")
        planned_minutes = st.number_input(
            "Planned minutes", min_value=0, value=60, step=15
        )
        session_submitted = st.form_submit_button("Plan session")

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
            errors.append("The session date cannot be after the subject's exam date.")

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
            st.success("Study session planned.")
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
    subjects_by_id = {subject["subject_id"]: subject for subject in subjects}
    session_by_id = {
        session["session_id"]: session for session in recordable_sessions
    }
    session_ids = list(session_by_id)
    selected_session_id = st.selectbox(
        "Choose a session",
        session_ids,
        format_func=lambda session_id: (
            f"{subjects_by_id[session_by_id[session_id]['subject_id']]['subject_name']} "
            f"- {session_by_id[session_id]['topic']} "
            f"- {session_by_id[session_id]['planned_date']}"
        ),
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

    if st.button("Save time", disabled=selected_session["status"] == "Missed"):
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
    subjects_by_id = {subject["subject_id"]: subject for subject in subjects}
    status_session_by_id = {
        session["session_id"]: session for session in status_sessions
    }
    selected_status_session_id = st.selectbox(
        "Choose a session to update",
        list(status_session_by_id),
        format_func=lambda session_id: (
            f"{subjects_by_id[status_session_by_id[session_id]['subject_id']]['subject_name']} "
            f"- {status_session_by_id[session_id]['topic']} "
            f"- {status_session_by_id[session_id]['planned_date']} "
            f"- {status_session_by_id[session_id]['status']}"
        ),
    )
    selected_status_session = status_session_by_id[selected_status_session_id]
    completed_column, missed_column, reset_column = st.columns(3)

    if completed_column.button("Mark completed"):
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
            st.session_state["session_status_notice"] = "Session marked Completed."
            st.rerun()
        else:
            st.error("The session status could not be updated.")

    if missed_column.button("Mark missed"):
        if _update_session(selected_status_session, 0, "Missed"):
            st.session_state["session_status_notice"] = (
                "Session marked Missed; actual minutes set to 0."
            )
            st.rerun()
        else:
            st.error("The session status could not be updated.")

    if reset_column.button("Reset to planned"):
        if _update_session(
            selected_status_session,
            selected_status_session["actual_minutes"],
            "Planned",
        ):
            st.session_state["session_status_notice"] = "Session reset to Planned."
            st.rerun()
        else:
            st.error("The session status could not be updated.")
else:
    st.info("No sessions dated today or earlier are available to update.")

sessions = db.list_study_sessions()
if sessions:
    subject_by_id = {subject["subject_id"]: subject for subject in subjects}
    sessions.sort(key=lambda session: session["planned_date"])
    st.dataframe(
        [
            {
                "Subject": subject_by_id[session["subject_id"]]["subject_name"],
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
    )
else:
    st.info("No study sessions planned yet.")

st.header("Planned vs actual study time")
if sessions:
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
        color=["#F4A6C1", "#B0004B"],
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
else:
    st.info("Add a study session to compare planned and actual study time.")
