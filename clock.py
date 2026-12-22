"""Today's date in the planner's time zone, wherever the server runs."""

from datetime import date, datetime
from zoneinfo import ZoneInfo


def today() -> date:
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()
