from datetime import datetime, timedelta

def get_current_phase(cycle_start_date, cycle_length=28):
    """Calculate current cycle phase based on start date and cycle length."""
    today = datetime.now().date()
    start = cycle_start_date.date() if isinstance(cycle_start_date, datetime) else cycle_start_date

    days_since_start = (today - start).days
    day_in_cycle = (days_since_start % cycle_length) + 1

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


def predict_next_phases(cycle_start_date, cycle_length=28, days_ahead=180):
    """Predict upcoming cycle phases."""
    predictions = []
    today = datetime.now().date()
    start = cycle_start_date.date() if isinstance(cycle_start_date, datetime) else cycle_start_date

    for i in range(days_ahead):
        current_date = today + timedelta(days=i)
        days_since_cycle_start = (current_date - start).days
        day_in_cycle = (days_since_cycle_start % cycle_length) + 1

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

        predictions.append({
            'date': current_date.isoformat(),
            'phase': phase,
            'day_in_cycle': day_in_cycle
        })

    return predictions
