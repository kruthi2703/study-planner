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
