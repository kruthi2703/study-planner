"""The Progress tab: planned against actual study time."""

from typing import Any

import streamlit as st

import db
from common import CHART_COLORS, active_look


def _render_progress(subjects: list[dict[str, Any]]) -> None:
    """Show planned/actual study totals and question countdown."""
    st.header("Planned vs actual study time")
    sessions = db.list_study_sessions()

    if not sessions:
        st.info("Add a study session to compare planned and actual study time.")
        return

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
        color=CHART_COLORS[active_look()],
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
