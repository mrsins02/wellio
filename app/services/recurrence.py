"""Recurrence engine: expand a reminder schedule into concrete fire times.

Pure, side-effect-free functions used by the reminder service and (later) the
scheduler worker. All returned datetimes are timezone-aware UTC.

Monthly/yearly steps are computed in the reminder's *local* timezone so the
wall-clock time is preserved across DST transitions, then converted back to UTC.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.constants import ScheduleType
from app.core.exceptions import ValidationError

# Guard against pathological schedules producing unbounded work.
_MAX_STEPS = 10_000


def resolve_timezone(name: str) -> ZoneInfo:
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValidationError(
            f"Unknown timezone: {name!r}.", details={"field": "timezone"}
        ) from exc


def _add_months(local_dt: datetime, months: int) -> datetime:
    """Add ``months`` calendar months, clamping the day to the month's length."""
    month_index = local_dt.month - 1 + months
    year = local_dt.year + month_index // 12
    month = month_index % 12 + 1
    day = min(local_dt.day, _days_in_month(year, month))
    return local_dt.replace(year=year, month=month, day=day)


def _days_in_month(year: int, month: int) -> int:
    if month == 12:
        next_month = datetime(year + 1, 1, 1)
    else:
        next_month = datetime(year, month + 1, 1)
    return (next_month - timedelta(days=1)).day


def _step(
    local_dt: datetime, schedule: ScheduleType, index: int, interval_seconds: int
) -> datetime:
    """Return the ``index``-th fire (0-based) relative to ``local_dt``."""
    match schedule:
        case ScheduleType.HOURLY:
            return local_dt + timedelta(hours=index)
        case ScheduleType.DAILY:
            return local_dt + timedelta(days=index)
        case ScheduleType.WEEKLY:
            return local_dt + timedelta(weeks=index)
        case ScheduleType.MONTHLY:
            return _add_months(local_dt, index)
        case ScheduleType.YEARLY:
            return _add_months(local_dt, index * 12)
        case ScheduleType.CUSTOM_INTERVAL:
            return local_dt + timedelta(seconds=interval_seconds * index)
        case _:  # ONE_TIME
            return local_dt


def occurrences(
    *,
    schedule_type: ScheduleType,
    start_at: datetime,
    timezone: str,
    interval_seconds: int | None = None,
    since: datetime | None = None,
    until: datetime | None = None,
    count: int = 10,
) -> list[datetime]:
    """Return up to ``count`` fire times at or after ``since`` (UTC, ascending).

    Args:
        schedule_type: Recurrence pattern.
        start_at: The first (anchor) fire time; must be timezone-aware.
        timezone: IANA name used for month/year arithmetic and DST handling.
        interval_seconds: Required for ``CUSTOM_INTERVAL``.
        since: Lower bound (inclusive); defaults to ``start_at``.
        until: Upper bound (inclusive); typically the reminder's ``end_at``.
        count: Maximum number of occurrences to return.
    """
    if start_at.tzinfo is None:
        raise ValidationError("start_at must be timezone-aware.", details={"field": "start_at"})
    if schedule_type is ScheduleType.CUSTOM_INTERVAL and not interval_seconds:
        raise ValidationError(
            "interval_seconds is required for a custom_interval schedule.",
            details={"field": "interval_seconds"},
        )

    tz = resolve_timezone(timezone)
    since = since or start_at
    anchor_local = start_at.astimezone(tz)
    interval = interval_seconds or 0

    if schedule_type is ScheduleType.ONE_TIME:
        fire = start_at.astimezone(UTC)
        within = fire >= since and (until is None or fire <= until)
        return [fire] if within else []

    results: list[datetime] = []
    for index in range(_MAX_STEPS):
        fire = _step(anchor_local, schedule_type, index, interval).astimezone(UTC)
        if until is not None and fire > until:
            break
        if fire >= since:
            results.append(fire)
            if len(results) >= count:
                break
    return results
