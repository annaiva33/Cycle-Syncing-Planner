"""
Quick tests for the calendar service module.
Run with: python -m pytest test_calendar_service.py -v
Or simply: python test_calendar_service.py
"""

from datetime import date, datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules.calendar_service import (
    compute_phase_for_date,
    get_month_calendar,
    get_week_calendar,
    get_year_calendar,
    get_week_start_from_date,
    navigate_week
)


def test_compute_phase_for_date():
    """Test basic phase calculation."""
    cycle_start = date(2024, 1, 1)
    cycle_length = 28

    # Day 1 should be Menstrual
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 1))
    assert phase == "Menstrual", f"Expected Menstrual, got {phase}"
    assert day == 1, f"Expected day 1, got {day}"

    # Day 8 should be Follicular
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 8))
    assert phase == "Follicular", f"Expected Follicular, got {phase}"
    assert day == 8, f"Expected day 8, got {day}"

    # Day 15 should be Ovulatory
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 15))
    assert phase == "Ovulatory", f"Expected Ovulatory, got {phase}"
    assert day == 15, f"Expected day 15, got {day}"

    # Day 20 should be Luteal
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 20))
    assert phase == "Luteal", f"Expected Luteal, got {phase}"
    assert day == 20, f"Expected day 20, got {day}"

    # Day 29 should wrap to day 1
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 29))
    assert day == 1, f"Expected day 1 (wrapped), got {day}"

    print("✓ test_compute_phase_for_date passed")


def test_get_month_calendar():
    """Test month calendar generation."""
    cycle_start = date(2024, 1, 1)
    cycle_length = 28

    cal = get_month_calendar(2024, 1, cycle_start, cycle_length)

    assert cal["year"] == 2024
    assert cal["month"] == 1
    assert cal["month_name"] == "January 2024"
    assert len(cal["weeks"]) >= 4  # At least 4 weeks
    assert len(cal["weeks"]) <= 6  # At most 6 weeks

    # Check first week has 7 cells
    assert len(cal["weeks"][0]) == 7

    # Count non-None cells (actual days)
    total_days = sum(1 for week in cal["weeks"] for cell in week if cell is not None)
    assert total_days == 31, f"January should have 31 days, got {total_days}"

    print("✓ test_get_month_calendar passed")


def test_get_week_calendar():
    """Test week calendar generation."""
    cycle_start = date(2024, 1, 1)
    cycle_length = 28
    week_start = date(2024, 1, 1)  # Monday

    cal = get_week_calendar(week_start, cycle_start, cycle_length)

    assert len(cal["days"]) == 7, "Week should have 7 days"
    assert cal["days"][0]["weekday"] == "Monday"
    assert cal["days"][6]["weekday"] == "Sunday"
    assert cal["week_start"] == week_start

    # Check phase data is present
    for day in cal["days"]:
        assert "phase" in day
        assert "day_in_cycle" in day
        assert day["phase"] in ["Menstrual", "Follicular", "Ovulatory", "Luteal"]

    print("✓ test_get_week_calendar passed")


def test_get_year_calendar():
    """Test year calendar generation."""
    cycle_start = date(2024, 1, 1)
    cycle_length = 28

    cal = get_year_calendar(2024, cycle_start, cycle_length)

    assert cal["year"] == 2024
    assert len(cal["months"]) == 12, "Year should have 12 months"

    # Check January
    jan = cal["months"][0]
    assert jan["month"] == 1
    assert jan["month_name"] == "January"
    assert "weeks" in jan

    # Check December
    dec = cal["months"][11]
    assert dec["month"] == 12
    assert dec["month_name"] == "December"

    print("✓ test_get_year_calendar passed")


def test_get_week_start_from_date():
    """Test finding Monday of a week."""
    # Wednesday Jan 3, 2024 -> should return Monday Jan 1
    monday = get_week_start_from_date(date(2024, 1, 3))
    assert monday == date(2024, 1, 1), f"Expected 2024-01-01, got {monday}"
    assert monday.weekday() == 0, "Result should be a Monday"

    # Sunday Jan 7, 2024 -> should return Monday Jan 1
    monday = get_week_start_from_date(date(2024, 1, 7))
    assert monday == date(2024, 1, 1), f"Expected 2024-01-01, got {monday}"

    print("✓ test_get_week_start_from_date passed")


def test_navigate_week():
    """Test week navigation."""
    current = date(2024, 1, 1)  # Monday

    # Next week
    next_week = navigate_week(current, "next")
    assert next_week == date(2024, 1, 8), f"Expected 2024-01-08, got {next_week}"

    # Previous week
    prev_week = navigate_week(current, "prev")
    assert prev_week == date(2023, 12, 25), f"Expected 2023-12-25, got {prev_week}"

    print("✓ test_navigate_week passed")


def test_cycle_wrapping():
    """Test that cycles wrap correctly after 28 days."""
    cycle_start = date(2024, 1, 1)
    cycle_length = 28

    # Day 1 of next cycle (Jan 29)
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 1, 29))
    assert day == 1, f"Expected day 1, got {day}"

    # Day 1 of cycle after that (Feb 26)
    phase, day = compute_phase_for_date(cycle_start, cycle_length, date(2024, 2, 26))
    assert day == 1, f"Expected day 1, got {day}"

    print("✓ test_cycle_wrapping passed")


def run_all_tests():
    """Run all tests."""
    print("\n" + "="*50)
    print("Running Calendar Service Tests")
    print("="*50 + "\n")

    try:
        test_compute_phase_for_date()
        test_get_month_calendar()
        test_get_week_calendar()
        test_get_year_calendar()
        test_get_week_start_from_date()
        test_navigate_week()
        test_cycle_wrapping()

        print("\n" + "="*50)
        print("✅ All tests passed!")
        print("="*50 + "\n")
        return True
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}\n")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}\n")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
