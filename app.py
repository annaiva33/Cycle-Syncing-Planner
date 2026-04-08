from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
import os
from dotenv import load_dotenv

from database.models import db, User, CycleData, GoogleCalendarAuth, CalendarEvent
from modules.cycle_calculator import get_current_phase, predict_next_phases
from modules.recommendations import get_phase_recommendations
from modules.calendar_service import (
    get_month_calendar, get_week_calendar, get_year_calendar,
    get_week_start_from_date, navigate_week, compute_phase_for_date
)
from modules.google_calendar_service import (
    get_authorization_url, exchange_code_for_tokens,
    sync_events_from_google, sync_events_to_google
)

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cycles.db'
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-key-change-this')
app.config['SESSION_PERMANENT'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# ROUTES
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        confirm = data.get('confirmation')

        if not email or not password or not confirm:
            return jsonify({'error': 'All fields required'}), 400
        if password != confirm:
            return jsonify({'error': 'Passwords do not match'}), 400
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 400

        user = User(email=email, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()

        session['user_id'] = user.id
        return jsonify({'success': True}), 201

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            return jsonify({'success': True}), 200

        return jsonify({'error': 'Invalid credentials'}), 401

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/onboarding', methods=['GET', 'POST'])
def onboarding():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    if request.method == 'POST':
        data = request.get_json()
        cycle_data = CycleData.query.filter_by(user_id=user_id).first()

        if cycle_data:
            cycle_data.cycle_start_date = datetime.strptime(data['cycle_start_date'], '%Y-%m-%d')
            cycle_data.cycle_length = int(data['cycle_length'])
            cycle_data.pms_severity = int(data['pms_severity'])
            cycle_data.sleep_quality = int(data['sleep_quality'])
            cycle_data.stress_level = int(data['stress_level'])
            cycle_data.work_life_balance = int(data['work_life_balance'])
            cycle_data.medication = data.get('medication', False)
        else:
            cycle_data = CycleData(
                user_id=user_id,
                cycle_start_date=datetime.strptime(data['cycle_start_date'], '%Y-%m-%d'),
                cycle_length=int(data['cycle_length']),
                pms_severity=int(data['pms_severity']),
                sleep_quality=int(data['sleep_quality']),
                stress_level=int(data['stress_level']),
                work_life_balance=int(data['work_life_balance']),
                medication=data.get('medication', False)
            )
            db.session.add(cycle_data)

        db.session.commit()
        return jsonify({'success': True}), 200

    return render_template('onboarding.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    user = User.query.get(user_id)
    cycle_data = CycleData.query.filter_by(user_id=user_id).first()

    if not cycle_data:
        return redirect(url_for('onboarding'))

    current_phase, day_in_cycle = get_current_phase(cycle_data.cycle_start_date, cycle_data.cycle_length)
    phase_info = get_phase_recommendations(current_phase)
    next_phases = predict_next_phases(cycle_data.cycle_start_date, cycle_data.cycle_length, days_ahead=60)

    # Get upcoming events (next 7 days)
    from datetime import timedelta
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    week_end = today + timedelta(days=7)

    upcoming_events = CalendarEvent.query.filter(
        CalendarEvent.user_id == user_id,
        CalendarEvent.start_datetime >= today,
        CalendarEvent.start_datetime < week_end
    ).order_by(CalendarEvent.start_datetime).limit(10).all()

    # Get today's events
    today_end = today + timedelta(days=1)
    today_events = CalendarEvent.query.filter(
        CalendarEvent.user_id == user_id,
        CalendarEvent.start_datetime >= today,
        CalendarEvent.start_datetime < today_end
    ).order_by(CalendarEvent.start_datetime).all()

    return render_template('dashboard.html',
                         user=user,
                         current_phase=current_phase,
                         day_in_cycle=day_in_cycle,
                         phase_info=phase_info,
                         cycle_data=cycle_data,
                         next_phases=next_phases,
                         upcoming_events=upcoming_events,
                         today_events=today_events)



from calendar import monthrange

@app.route('/calendar')
def calendar():
    """Multi-view calendar: month, week, or year."""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    cycle_data = CycleData.query.filter_by(user_id=user_id).first()
    if not cycle_data:
        return redirect(url_for('onboarding'))

    today = date.today()
    view = request.args.get("view", "month")

    # Get year/month parameters
    year_param = request.args.get("year", type=int)
    month_param = request.args.get("month", type=int)

    # Default to current year/month
    current_year = year_param if year_param else today.year
    current_month = month_param if month_param else today.month

    # MONTH VIEW
    if view == "month":
        calendar_data = get_month_calendar(
            current_year,
            current_month,
            cycle_data.cycle_start_date,
            cycle_data.cycle_length
        )

        # Calculate prev/next month
        prev_month = current_month - 1
        prev_year = current_year
        if prev_month < 1:
            prev_month = 12
            prev_year -= 1

        next_month = current_month + 1
        next_year = current_year
        if next_month > 12:
            next_month = 1
            next_year += 1

        return render_template(
            "calendar.html",
            view="month",
            calendar_data=calendar_data,
            today=today,
            current_year=current_year,
            current_month=current_month,
            prev_year=prev_year,
            prev_month=prev_month,
            next_year=next_year,
            next_month=next_month
        )

    # WEEK VIEW
    elif view == "week":
        # Get week_start parameter or calculate from today
        week_start_param = request.args.get("week_start")
        if week_start_param:
            try:
                week_start = datetime.strptime(week_start_param, "%Y-%m-%d").date()
            except ValueError:
                week_start = get_week_start_from_date(today)
        else:
            week_start = get_week_start_from_date(today)

        calendar_data = get_week_calendar(
            week_start,
            cycle_data.cycle_start_date,
            cycle_data.cycle_length
        )

        # Calculate prev/next week
        prev_week_start = navigate_week(week_start, "prev")
        next_week_start = navigate_week(week_start, "next")

        return render_template(
            "calendar.html",
            view="week",
            calendar_data=calendar_data,
            today=today,
            current_year=current_year,
            current_month=current_month,
            week_start=week_start,
            prev_week_start=prev_week_start,
            next_week_start=next_week_start
        )

    # YEAR VIEW
    elif view == "year":
        calendar_data = get_year_calendar(
            current_year,
            cycle_data.cycle_start_date,
            cycle_data.cycle_length
        )

        return render_template(
            "calendar.html",
            view="year",
            calendar_data=calendar_data,
            today=today,
            current_year=current_year,
            current_month=current_month,
            prev_year=current_year - 1,
            next_year=current_year + 1
        )

    # DAY VIEW
    elif view == "day":
        # Get date parameter
        date_param = request.args.get("date")
        if date_param:
            try:
                selected_date = datetime.strptime(date_param, "%Y-%m-%d").date()
            except ValueError:
                selected_date = today
        else:
            selected_date = today

        # Calculate phase for this day
        phase, day_in_cycle = compute_phase_for_date(
            cycle_data.cycle_start_date,
            cycle_data.cycle_length,
            selected_date
        )

        # Get phase class
        phase_class = f"phase-{phase.lower()}"

        calendar_data = {
            'date': selected_date,
            'phase': phase.title(),
            'phase_class': phase_class,
            'day_in_cycle': day_in_cycle
        }

        # Calculate prev/next day
        prev_date = selected_date - timedelta(days=1)
        next_date = selected_date + timedelta(days=1)

        return render_template(
            "calendar.html",
            view="day",
            calendar_data=calendar_data,
            today=today,
            current_year=selected_date.year,
            current_month=selected_date.month,
            selected_date=selected_date,
            prev_date=prev_date,
            next_date=next_date
        )

    # Default fallback
    return redirect(url_for('calendar', view='month'))







@app.route('/settings')
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    user = User.query.get(user_id)
    cycle_data = CycleData.query.filter_by(user_id=user_id).first()
    google_auth = GoogleCalendarAuth.query.filter_by(user_id=user_id).first()

    return render_template('settings.html', user=user, cycle_data=cycle_data, google_auth=google_auth)


# ===== GOOGLE CALENDAR INTEGRATION =====

@app.route('/google-calendar/connect')
def google_calendar_connect():
    """Initiate Google Calendar OAuth flow"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    try:
        # Generate state token for CSRF protection
        import secrets
        state = secrets.token_urlsafe(32)
        session['oauth_state'] = state

        # Get authorization URL
        auth_url = get_authorization_url(state=state)

        return redirect(auth_url)
    except ValueError as e:
        # Credentials not configured
        error_msg = str(e)
        return render_template('error.html',
            message=error_msg,
            help_text='Please configure your Google OAuth credentials in the .env file. See GOOGLE_OAUTH_SETUP.md for instructions.'
        ), 400
    except Exception as e:
        return render_template('error.html',
            message=f'Error connecting to Google: {str(e)}'
        ), 500


@app.route('/oauth2callback')
def oauth2callback():
    """Handle Google OAuth callback"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # Verify state to prevent CSRF
    state = request.args.get('state')
    if state != session.get('oauth_state'):
        return render_template('error.html', message='Invalid OAuth state'), 400

    # Get authorization code
    code = request.args.get('code')
    if not code:
        error = request.args.get('error', 'Unknown error')
        return render_template('error.html', message=f'OAuth error: {error}'), 400

    try:
        # Exchange code for tokens
        tokens = exchange_code_for_tokens(code)

        user_id = session['user_id']
        user = User.query.get(user_id)

        # Store or update Google auth
        google_auth = GoogleCalendarAuth.query.filter_by(user_id=user_id).first()

        if google_auth:
            # Update existing
            google_auth.set_access_token(tokens['access_token'])
            google_auth.set_refresh_token(tokens['refresh_token'])
            google_auth.token_expiry = tokens['expiry']
        else:
            # Create new
            google_auth = GoogleCalendarAuth(user_id=user_id)
            google_auth.set_access_token(tokens['access_token'])
            google_auth.set_refresh_token(tokens['refresh_token'])
            google_auth.token_expiry = tokens['expiry']
            db.session.add(google_auth)

        db.session.commit()

        # Initial sync from Google Calendar
        start_date = datetime.now() - timedelta(days=30)
        end_date = datetime.now() + timedelta(days=90)
        created, updated = sync_events_from_google(user, start_date, end_date)

        session['sync_message'] = f'Connected! Synced {created} new events and updated {updated} existing events.'

        return redirect(url_for('settings'))

    except Exception as e:
        return render_template('error.html', message=f'Error connecting to Google Calendar: {str(e)}'), 500


@app.route('/google-calendar/disconnect', methods=['POST'])
def google_calendar_disconnect():
    """Disconnect Google Calendar integration"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    google_auth = GoogleCalendarAuth.query.filter_by(user_id=user_id).first()

    if google_auth:
        db.session.delete(google_auth)
        db.session.commit()

    return redirect(url_for('settings'))


@app.route('/google-calendar/sync', methods=['POST'])
def google_calendar_sync():
    """Manually trigger sync with Google Calendar"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)

    if not user.google_auth:
        return jsonify({'error': 'Google Calendar not connected'}), 400

    try:
        # Sync from Google (pull)
        start_date = datetime.now() - timedelta(days=30)
        end_date = datetime.now() + timedelta(days=90)
        created, updated = sync_events_from_google(user, start_date, end_date)

        # Sync to Google (push)
        pushed = sync_events_to_google(user)

        return jsonify({
            'success': True,
            'pulled': {'created': created, 'updated': updated},
            'pushed': pushed
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===== EVENT API ENDPOINTS =====

@app.route('/api/events', methods=['GET'])
def api_get_events():
    """Get events for a date range"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']

    # Get date range from query parameters
    start_param = request.args.get('start')
    end_param = request.args.get('end')

    if not start_param or not end_param:
        return jsonify({'error': 'Start and end dates required'}), 400

    try:
        start_date = datetime.fromisoformat(start_param)
        end_date = datetime.fromisoformat(end_param)
    except ValueError:
        return jsonify({'error': 'Invalid date format'}), 400

    # Query events
    events = CalendarEvent.query.filter(
        CalendarEvent.user_id == user_id,
        CalendarEvent.start_datetime >= start_date,
        CalendarEvent.start_datetime <= end_date
    ).order_by(CalendarEvent.start_datetime).all()

    return jsonify({
        'events': [event.to_dict() for event in events]
    })


@app.route('/api/events', methods=['POST'])
def api_create_event():
    """Create a new event"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)
    cycle_data = user.cycle_data

    data = request.get_json()

    # Validate required fields
    if not data.get('title') or not data.get('start'):
        return jsonify({'error': 'Title and start time required'}), 400

    try:
        start_datetime = datetime.fromisoformat(data['start'])
        end_datetime = datetime.fromisoformat(data['end']) if data.get('end') else None

        # Calculate phase for this event
        actual_phase = None
        if cycle_data:
            phase, day_in_cycle = compute_phase_for_date(
                cycle_data.cycle_start_date,
                cycle_data.cycle_length,
                start_datetime.date()
            )
            actual_phase = phase

        # Create event
        event = CalendarEvent(
            user_id=user_id,
            title=data['title'],
            description=data.get('description', ''),
            location=data.get('location', ''),
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            all_day=data.get('all_day', False),
            event_type=data.get('event_type', 'task'),
            color=data.get('color'),
            actual_phase=actual_phase,
            needs_sync=True if user.google_auth else False
        )

        db.session.add(event)
        db.session.commit()

        # Push to Google Calendar if connected
        if user.google_auth:
            sync_events_to_google(user)

        return jsonify({
            'success': True,
            'event': event.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/events/<int:event_id>', methods=['PUT'])
def api_update_event(event_id):
    """Update an existing event"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)

    event = CalendarEvent.query.filter_by(id=event_id, user_id=user_id).first()
    if not event:
        return jsonify({'error': 'Event not found'}), 404

    data = request.get_json()

    try:
        # Update fields
        if 'title' in data:
            event.title = data['title']
        if 'description' in data:
            event.description = data['description']
        if 'location' in data:
            event.location = data['location']
        if 'start' in data:
            event.start_datetime = datetime.fromisoformat(data['start'])
        if 'end' in data:
            event.end_datetime = datetime.fromisoformat(data['end']) if data['end'] else None
        if 'all_day' in data:
            event.all_day = data['all_day']
        if 'event_type' in data:
            event.event_type = data['event_type']
        if 'color' in data:
            event.color = data['color']
        if 'completed' in data:
            event.completed = data['completed']
            if event.completed:
                event.completed_at = datetime.utcnow()

        event.needs_sync = True if user.google_auth else False
        event.updated_at = datetime.utcnow()

        db.session.commit()

        # Push to Google Calendar if connected
        if user.google_auth:
            sync_events_to_google(user)

        return jsonify({
            'success': True,
            'event': event.to_dict()
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/events/<int:event_id>', methods=['DELETE'])
def api_delete_event(event_id):
    """Delete an event"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']
    user = User.query.get(user_id)

    event = CalendarEvent.query.filter_by(id=event_id, user_id=user_id).first()
    if not event:
        return jsonify({'error': 'Event not found'}), 404

    try:
        # Delete from Google Calendar if synced
        if event.google_event_id and user.google_auth:
            from modules.google_calendar_service import delete_google_calendar_event
            delete_google_calendar_event(user.google_auth, event.google_event_id)

        db.session.delete(event)
        db.session.commit()

        return jsonify({'success': True})

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', message='Page not found'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('error.html', message='Server error'), 500

if __name__ == '__main__':
    app.run(host='localhost', port=5000, debug=True)
