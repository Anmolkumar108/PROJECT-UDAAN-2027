"""Asia/Kolkata timezone utilities.

Timestamps stored in SQLite are naive datetimes representing Asia/Kolkata (IST) local time
so that SQLite's timezone stripping never corrupts day-boundary comparisons or display.
"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.config import get_settings


def get_tz() -> ZoneInfo:
    return ZoneInfo(get_settings().APP_TIMEZONE)


def now_ist() -> datetime:
    """Return current local time in Asia/Kolkata as a naive datetime."""
    return datetime.now(get_tz()).replace(tzinfo=None)


def today_ist() -> date:
    """Return current local date in Asia/Kolkata."""
    return datetime.now(get_tz()).date()


def to_ist_iso(dt: datetime | None) -> str | None:
    """Format a naive IST datetime with explicit +05:30 offset for API responses."""
    if dt is None:
        return None
    tz = get_tz()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    else:
        dt = dt.astimezone(tz)
    return dt.isoformat()


def day_of_year_2027(target_date: date) -> int:
    """Return 1..365 for dates in 2027 (clamped for edge comparisons)."""
    year_start = date(2027, 1, 1)
    return (target_date - year_start).days + 1


def days_remaining_in_2027(ref_date: date | None = None) -> int:
    """Days remaining in 2027 after ref_date (inclusive of Dec 31)."""
    d = ref_date or today_ist()
    year_end = date(2027, 12, 31)
    if d < date(2027, 1, 1):
        return 365
    if d >= year_end:
        return 0
    return (year_end - d).days


def week_date_range(week_number: int, year: int = 2027) -> tuple[date, date]:
    """Return (start_date, end_date) for sequential 7-day planner week 1..52 of 2027.

    Week 1 starts Jan 1, 2027; Week 52 extends through Dec 31, 2027 (8 days) so every
    single day from Jan 1 to Dec 31 belongs to exactly one planner week.
    """
    start = date(year, 1, 1) + timedelta(days=(week_number - 1) * 7)
    if week_number >= 52:
        end = date(year, 12, 31)
    else:
        end = start + timedelta(days=6)
    return start, end


def week_number_for_date(target_date: date, year: int = 2027) -> int:
    """Return planner week number 1..52 for a date in 2027."""
    if target_date <= date(year, 1, 1):
        return 1
    if target_date >= date(year, 12, 31):
        return 52
    delta = (target_date - date(year, 1, 1)).days
    wk = (delta // 7) + 1
    return min(max(wk, 1), 52)
