"""Seed the study planner with subjects and IA exam events."""

import db


OLD_SHARED_DATE = "2027-01-11"
# Each subject's last (IA3) paper.
SUBJECTS = {
    "Maths": "2027-01-11",
    "C++": "2027-01-11",
    "DBMS": "2027-01-12",
    "OS": "2027-01-12",
    "DSA": "2027-01-13",
}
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

    existing = {
        subject["subject_name"].casefold(): subject
        for subject in db.list_subjects()
    }
    for subject_name, exam_date in SUBJECTS.items():
        subject = existing.get(subject_name.casefold())
        if subject is None:
            db.add_subject(subject_name, exam_date, "High")
        elif subject["exam_date"] == OLD_SHARED_DATE:
            # Correct rows made by the old seed; keep dates you edited.
            db.update_subject(
                subject["subject_id"],
                subject["subject_name"],
                exam_date,
                subject["priority"],
            )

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
