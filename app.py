from datetime import date

import streamlit as st

import db


db.create_tables()

st.title("My Study Planner")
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
        st.success(f"Added {clean_name}.")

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
                "Status": session["status"],
            }
            for session in sessions
        ],
        hide_index=True,
        width="stretch",
    )
else:
    st.info("No study sessions planned yet.")
