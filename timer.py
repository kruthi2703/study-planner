"""Study timer: start, pause, stop, and save the minutes to a study session."""

import json
import time
from typing import Any

import streamlit as st

import clock
import db


# The timer is saved in the database, so a page refresh does not reset it.
IDLE = {"started_at": None, "saved_seconds": 0.0, "target": "", "lost": False}


def _load() -> dict[str, Any]:
    try:
        return {**IDLE, **json.loads(db.get_ui_preference("timer", "{}"))}
    except (ValueError, TypeError):
        return dict(IDLE)


def _save(state: dict[str, Any]) -> None:
    db.save_ui_preference("timer", json.dumps(state))


def _elapsed(state: dict[str, Any]) -> float:
    running = time.time() - state["started_at"] if state["started_at"] else 0
    return state["saved_seconds"] + running


def _targets(subjects: list[dict[str, Any]], today: str) -> dict[str, str]:
    """Return the places the studied time can be saved, as id -> label."""
    names = {s["subject_id"]: s["subject_name"] for s in subjects}
    targets = {"": "Don't save, just time me"}
    for session in db.list_study_sessions():
        if session["planned_date"] <= today and session["status"] != "Missed":
            targets[f"session:{session['session_id']}"] = (
                f"{names.get(session['subject_id'], 'Subject')}: "
                f"{session['topic']} ({session['planned_date']})"
            )
    for subject in subjects:
        if subject["exam_date"] >= today:
            targets[f"subject:{subject['subject_id']}"] = (
                f"{subject['subject_name']}: new session for today"
            )
    return targets


def _log_minutes(target: str, minutes: int, today: str) -> None:
    kind, _, raw_id = target.partition(":")
    if kind == "subject":
        db.add_study_session(
            int(raw_id), today, minutes, minutes, "Timed study", status="Completed"
        )
        return
    session = next(
        s for s in db.list_study_sessions() if s["session_id"] == int(raw_id)
    )
    actual = min((session["actual_minutes"] or 0) + minutes, 1440)
    status = "Completed" if actual >= session["planned_minutes"] else session["status"]
    db.update_study_session(
        session["session_id"],
        session["subject_id"],
        session["planned_date"],
        session["planned_minutes"],
        actual,
        session["topic"],
        status,
    )


def _clock() -> None:
    state = _load()
    hours, rest = divmod(int(_elapsed(state)), 3600)
    minutes, seconds = divmod(rest, 60)
    if state["started_at"]:
        label = "Studying"
    elif state["saved_seconds"]:
        label = "Paused"
    else:
        label = "Ready when you are"
    st.markdown(
        f'<div class="study-clock" role="timer">'
        f"<strong>{hours:02}:{minutes:02}:{seconds:02}</strong>"
        f"<span>{label}</span></div>",
        unsafe_allow_html=True,
    )


def render(subjects: list[dict[str, Any]]) -> None:
    today = clock.today().isoformat()
    state = _load()
    targets = _targets(subjects, today)

    # The session or subject being timed is gone: pause and keep the time.
    if state["target"] not in targets and (
        state["started_at"] or state["saved_seconds"]
    ):
        state.update(
            saved_seconds=_elapsed(state), started_at=None, target="", lost=True
        )
        _save(state)
        st.session_state["timer_target"] = ""

    if st.session_state.get("timer_target") not in targets:
        st.session_state["timer_target"] = (
            state["target"] if state["target"] in targets else ""
        )
    target = st.selectbox(
        "Save time to", list(targets), format_func=targets.get, key="timer_target"
    )
    if target != state["target"]:
        state["target"] = target
        state["lost"] = False
        _save(state)
    if state["lost"]:
        st.warning(
            "What you were timing is no longer available. Your time is kept: "
            "choose where to save it, then press Stop, or press Discard."
        )

    running = state["started_at"] is not None
    started = running or state["saved_seconds"] > 0

    # Only the clock refreshes each second, and only while it is running.
    st.fragment(_clock, run_every=1 if running else None)()

    first, second, third = st.columns(3)
    if running:
        if first.button("Pause", key="timer_pause"):
            _save({**state, "saved_seconds": _elapsed(state), "started_at": None})
            st.rerun()
    elif first.button("Resume" if started else "Start", key="timer_start"):
        _save({**state, "started_at": time.time()})
        st.rerun()

    if not started:
        return

    if second.button("Stop", key="timer_stop", disabled=state["lost"]):
        minutes = min(int((_elapsed(state) + 30) // 60), 1440)
        if not target:
            notice = f"Timer stopped at {minutes} min. Nothing was saved."
        elif minutes == 0:
            notice = "Timer stopped. Under 30 seconds, so nothing was saved."
        else:
            _log_minutes(target, minutes, today)
            notice = f"Saved {minutes} min of study time."
        _save({**IDLE, "target": target})
        st.session_state["timer_notice"] = notice
        st.rerun()

    if third.button("Discard", key="timer_discard"):
        _save({**IDLE, "target": target})
        st.rerun()
