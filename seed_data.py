"""Seed the study planner with subjects and IA exam events."""

import db


SUBJECT_EXAM_DATE = "2027-01-11"
SUBJECTS = ("Maths", "C++", "DBMS", "OS", "DSA")
EVENTS = (
    ("2027-01-04", "09:30-11:00", "Maths (IA2)"),
    ("2027-01-04", "14:30-16:00", "C++ (IA2)"),
    ("2027-01-05", "09:30-11:00", "DBMS (IA2)"),
    ("2027-01-05", "14:30-16:00", "OS (IA2)"),
    ("2027-01-06", "09:30-11:00", "DSA (IA2)"),
    ("2027-01-11", "09:30-11:00", "Maths (IA3)"),
    ("2027-01-11", "14:30-16:00", "C++ (IA3)"),
    ("2027-01-12", "09:30-11:00", "DBMS (IA3)"),
    ("2027-01-12", "14:30-16:00", "OS (IA3)"),
    ("2027-01-13", "09:30-11:00", "DSA (IA3)"),
)


def seed_data() -> None:
    """Create missing subjects and events without duplicating existing rows."""
    db.create_tables()

    subject_names = {
        subject["subject_name"].casefold()
        for subject in db.list_subjects()
    }
    for subject_name in SUBJECTS:
        normalized_name = subject_name.casefold()
        if normalized_name not in subject_names:
            db.add_subject(subject_name, SUBJECT_EXAM_DATE, "High")
            subject_names.add(normalized_name)

    events_by_date: dict[str, list[dict[str, object]]] = {}
    for event_date, event_time, title in EVENTS:
        if event_date not in events_by_date:
            events_by_date[event_date] = db.list_events(event_date)

        already_exists = any(
            event["event_time"] == event_time and event["title"] == title
            for event in events_by_date[event_date]
        )
        if not already_exists:
            db.add_event(event_date, event_time, title)
            events_by_date[event_date].append(
                {
                    "event_time": event_time,
                    "title": title,
                }
            )


if __name__ == "__main__":
    seed_data()
    print("Seed data is ready.")
