"""
Calendar service for phase calculation and multi-view calendar generation.

This module provides a clean abstraction for computing menstrual cycle phases
and generating calendar data structures for month, week, and year views.
"""

from datetime import datetime, date, timedelta
from calendar import monthrange
from typing import Dict, List, Optional, Tuple


def compute_phase_for_date(
    cycle_start_date: datetime | date,
    cycle_length: int,
    target_date: date
) -> Tuple[str, int]:
    """
    Calculate the cycle phase and day number for a specific date.

    Args:
        cycle_start_date: The start date of the user's cycle
        cycle_length: Total cycle length in days (default 28)
        target_date: The date to calculate phase for

    Returns:
        Tuple of (phase_name, day_in_cycle)
        Phase names: "Menstrual", "Follicular", "Ovulatory", "Luteal"
    """
    start = cycle_start_date.date() if isinstance(cycle_start_date, datetime) else cycle_start_date

    days_since_start = (target_date - start).days
    day_in_cycle = (days_since_start % cycle_length) + 1

    # Calculate phase boundaries (proportional to cycle length)
    menstrual_days = max(1, int(5 * (cycle_length / 28)))
    follicular_end = menstrual_days + max(1, int(9 * (cycle_length / 28)))
    ovulatory_end = follicular_end + max(1, int(4 * (cycle_length / 28)))

    if day_in_cycle <= menstrual_days:
        phase = "Menstrual"
    elif day_in_cycle <= follicular_end:
        phase = "Follicular"
    elif day_in_cycle <= ovulatory_end:
        phase = "Ovulatory"
    else:
        phase = "Luteal"

    return phase, day_in_cycle


def get_phase_class(phase_name: str) -> str:
    """Convert phase name to CSS class name."""
    return f"phase-{phase_name.lower()}"


def get_month_calendar(
    year: int,
    month: int,
    cycle_start_date: datetime | date,
    cycle_length: int
) -> Dict:
    """
    Generate calendar data for a full month view.

    Args:
        year: Target year
        month: Target month (1-12)
        cycle_start_date: User's cycle start date
        cycle_length: User's cycle length in days

    Returns:
        Dictionary with:
            - weeks: List of week lists, each containing day cells or None
            - month_name: Formatted month name (e.g., "January 2024")
            - year: Year number
            - month: Month number
    """
    first_of_month = date(year, month, 1)
    days_in_month = monthrange(year, month)[1]
    first_weekday = first_of_month.weekday()  # 0 = Monday

    weeks: List[List[Optional[Dict]]] = []
    current_week: List[Optional[Dict]] = []

    # Leading empty cells
    for _ in range(first_weekday):
        current_week.append(None)

    # Fill in days
    for day in range(1, days_in_month + 1):
        current_date = date(year, month, day)
        phase, day_in_cycle = compute_phase_for_date(
            cycle_start_date, cycle_length, current_date
        )

        cell = {
            "date": current_date,
            "phase": phase,
            "day_in_cycle": day_in_cycle,
            "phase_class": get_phase_class(phase)
        }

        current_week.append(cell)

        if len(current_week) == 7:
            weeks.append(current_week)
            current_week = []

    # Trailing empty cells
    if current_week:
        while len(current_week) < 7:
            current_week.append(None)
        weeks.append(current_week)

    month_name = first_of_month.strftime("%B %Y")

    return {
        "weeks": weeks,
        "month_name": month_name,
        "year": year,
        "month": month
    }


def get_week_calendar(
    week_start_date: date,
    cycle_start_date: datetime | date,
    cycle_length: int
) -> Dict:
    """
    Generate calendar data for a week view (7 days).

    Args:
        week_start_date: Monday of the target week
        cycle_start_date: User's cycle start date
        cycle_length: User's cycle length in days

    Returns:
        Dictionary with:
            - days: List of 7 day dictionaries (Mon-Sun)
            - week_start: The Monday date
            - week_end: The Sunday date
            - week_label: Formatted label (e.g., "Dec 23 - 29, 2024")
    """
    # Ensure week_start_date is a Monday
    days_to_monday = week_start_date.weekday()
    if days_to_monday != 0:
        week_start_date = week_start_date - timedelta(days=days_to_monday)

    days = []
    for i in range(7):
        current_date = week_start_date + timedelta(days=i)
        phase, day_in_cycle = compute_phase_for_date(
            cycle_start_date, cycle_length, current_date
        )

        day_data = {
            "date": current_date,
            "weekday": current_date.strftime("%A"),
            "weekday_short": current_date.strftime("%a"),
            "day_number": current_date.day,
            "month_name": current_date.strftime("%B"),
            "phase": phase,
            "day_in_cycle": day_in_cycle,
            "phase_class": get_phase_class(phase)
        }
        days.append(day_data)

    week_end = week_start_date + timedelta(days=6)

    # Format label
    if week_start_date.month == week_end.month:
        week_label = f"{week_start_date.strftime('%b %d')} - {week_end.day}, {week_start_date.year}"
    else:
        week_label = f"{week_start_date.strftime('%b %d')} - {week_end.strftime('%b %d')}, {week_start_date.year}"

    return {
        "days": days,
        "week_start": week_start_date,
        "week_end": week_end,
        "week_label": week_label
    }


def get_year_calendar(
    year: int,
    cycle_start_date: datetime | date,
    cycle_length: int
) -> Dict:
    """
    Generate calendar data for a full year overview (12 mini-months).

    Args:
        year: Target year
        cycle_start_date: User's cycle start date
        cycle_length: User's cycle length in days

    Returns:
        Dictionary with:
            - year: Year number
            - months: List of 12 month dictionaries, each containing:
                - month: Month number
                - month_name: Month name
                - weeks: List of week lists with day cells
    """
    months = []

    for month in range(1, 13):
        month_data = get_month_calendar(year, month, cycle_start_date, cycle_length)
        months.append({
            "month": month,
            "month_name": date(year, month, 1).strftime("%B"),
            "month_short": date(year, month, 1).strftime("%b"),
            "weeks": month_data["weeks"]
        })

    return {
        "year": year,
        "months": months
    }


def get_week_start_from_date(target_date: date) -> date:
    """
    Get the Monday of the week containing the target date.

    Args:
        target_date: Any date within the desired week

    Returns:
        The Monday of that week
    """
    days_since_monday = target_date.weekday()
    return target_date - timedelta(days=days_since_monday)


def navigate_week(current_week_start: date, direction: str) -> date:
    """
    Navigate to previous or next week.

    Args:
        current_week_start: Current Monday
        direction: 'prev' or 'next'

    Returns:
        The Monday of the previous or next week
    """
    if direction == "prev":
        return current_week_start - timedelta(days=7)
    elif direction == "next":
        return current_week_start + timedelta(days=7)
    return current_week_start
