"""Cron expression parser, next-run simulator, and plain-English explainer."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Set

_MACROS: Dict[str, str] = {
    "@yearly": "0 0 1 1 *",
    "@annually": "0 0 1 1 *",
    "@monthly": "0 0 1 * *",
    "@weekly": "0 0 * * 0",
    "@daily": "0 0 * * *",
    "@midnight": "0 0 * * *",
    "@hourly": "0 * * * *",
}

_MONTH_ALIASES: Dict[str, int] = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_DOW_ALIASES: Dict[str, int] = {
    "sun": 0, "mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6,
}


@dataclass
class CronSchedule:
    expression: str
    minutes: Set[int]
    hours: Set[int]
    days: Set[int]
    months: Set[int]
    weekdays: Set[int]  # 0=Sunday .. 6=Saturday


def _resolve_value(token: str, min_val: int, max_val: int, aliases: Dict[str, int] | None) -> int:
    low = token.strip().lower()
    if aliases and low in aliases:
        return aliases[low]
    val = int(low)
    if val == 7 and max_val == 6:
        return 0
    if val < min_val or val > max_val:
        raise ValueError(f"Value {val} out of range [{min_val}, {max_val}]")
    return val


def parse_field(
    field_expr: str,
    min_val: int,
    max_val: int,
    aliases: Dict[str, int] | None = None,
) -> Set[int]:
    result: Set[int] = set()
    for part in field_expr.split(","):
        part = part.strip()
        if not part:
            raise ValueError("Empty cron field segment")

        step = 1
        if "/" in part:
            base, step_str = part.split("/", 1)
            step = int(step_str)
            if step <= 0:
                raise ValueError(f"Step must be > 0, got {step}")
        else:
            base = part

        if base == "*":
            start, end = min_val, max_val
        elif "-" in base:
            s_str, e_str = base.split("-", 1)
            start = _resolve_value(s_str, min_val, max_val, aliases)
            end = _resolve_value(e_str, min_val, max_val, aliases)
            if start > end:
                raise ValueError(f"Range start {start} > end {end}")
        else:
            val = _resolve_value(base, min_val, max_val, aliases)
            if "/" in part:
                start, end = val, max_val
            else:
                result.add(val)
                continue

        for v in range(start, end + 1, step):
            result.add(0 if (max_val == 6 and v == 7) else v)

    if not result:
        raise ValueError(f"Field '{field_expr}' produced no valid values")
    return result


def parse_cron(expr: str) -> CronSchedule:
    raw = expr.strip()
    expanded = _MACROS.get(raw.lower(), raw)
    fields = expanded.split()
    if len(fields) != 5:
        raise ValueError(f"Expected 5 cron fields, got {len(fields)}: '{expr}'")

    minutes = parse_field(fields[0], 0, 59)
    hours = parse_field(fields[1], 0, 23)
    days = parse_field(fields[2], 1, 31)
    months = parse_field(fields[3], 1, 12, _MONTH_ALIASES)
    weekdays = parse_field(fields[4], 0, 6, _DOW_ALIASES)

    return CronSchedule(
        expression=expanded,
        minutes=minutes,
        hours=hours,
        days=days,
        months=months,
        weekdays=weekdays,
    )


def _python_weekday_to_cron(dt: datetime) -> int:
    # Python Monday=0..Sunday=6 -> Cron Sunday=0..Saturday=6
    return (dt.weekday() + 1) % 7


def next_runs(expr: str, count: int = 5, start_from: datetime | None = None) -> List[datetime]:
    sched = parse_cron(expr)
    cur = (start_from or datetime.now(timezone.utc)).astimezone(timezone.utc).replace(second=0, microsecond=0)
    cur += timedelta(minutes=1)

    runs: List[datetime] = []
    # Cap search at 2 years of minutes (~1,051,200) to avoid infinite loops on impossible dates (e.g. Feb 31)
    max_steps = 366 * 24 * 60 * 2
    for _ in range(max_steps):
        if (
            cur.minute in sched.minutes
            and cur.hour in sched.hours
            and cur.day in sched.days
            and cur.month in sched.months
            and _python_weekday_to_cron(cur) in sched.weekdays
        ):
            runs.append(cur)
            if len(runs) >= count:
                return runs
        cur += timedelta(minutes=1)
    return runs


def explain_cron(expr: str) -> str:
    sched = parse_cron(expr)
    mins = "every minute" if len(sched.minutes) == 60 else f"minute(s) {sorted(sched.minutes)}"
    hrs = "every hour" if len(sched.hours) == 24 else f"hour(s) {sorted(sched.hours)}"
    days = "every day of month" if len(sched.days) == 31 else f"day(s) {sorted(sched.days)}"
    months = "every month" if len(sched.months) == 12 else f"month(s) {sorted(sched.months)}"
    dows = "every weekday" if len(sched.weekdays) == 7 else f"weekday(s) {sorted(sched.weekdays)} (0=Sun)"
    return f"Runs at {mins}, {hrs}, on {days}, in {months}, {dows}."
