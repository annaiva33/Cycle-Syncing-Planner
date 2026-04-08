from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from cryptography.fernet import Fernet
import os

# создаём объект db здесь
db = SQLAlchemy()

class User(db.Model):
    """User model for authentication and profile"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    cycle_data = db.relationship(
        'CycleData',
        uselist=False,
        backref='user',
        cascade='all, delete-orphan'
    )
    google_auth = db.relationship(
        'GoogleCalendarAuth',
        uselist=False,
        backref='user',
        cascade='all, delete-orphan'
    )
    events = db.relationship(
        'CalendarEvent',
        backref='user',
        cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<User {self.email}>'


class CycleData(db.Model):
    """User's cycle information and preferences"""
    __tablename__ = 'cycle_data'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Cycle information
    cycle_start_date = db.Column(db.DateTime, nullable=False)
    cycle_length = db.Column(db.Integer, default=28)  # days

    # Health tracking
    pms_severity = db.Column(db.Integer, default=5)        # 1–10
    sleep_quality = db.Column(db.Integer, default=5)       # 1–10
    stress_level = db.Column(db.Integer, default=5)        # 1–10
    work_life_balance = db.Column(db.Integer, default=5)   # 1–10

    # Medical info
    medication = db.Column(db.Boolean, default=False)
    medication_type = db.Column(db.String(255), nullable=True)

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    def __repr__(self):
        return f'<CycleData user_id={self.user_id}>'


class GoogleCalendarAuth(db.Model):
    """Store encrypted Google Calendar OAuth tokens"""
    __tablename__ = 'google_calendar_auth'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)

    # Encrypted OAuth tokens
    encrypted_access_token = db.Column(db.Text, nullable=False)
    encrypted_refresh_token = db.Column(db.Text, nullable=False)
    token_expiry = db.Column(db.DateTime, nullable=False)

    # User info from Google
    google_email = db.Column(db.String(255), nullable=True)
    google_user_id = db.Column(db.String(255), nullable=True)

    # Sync metadata
    connected_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_synced_at = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<GoogleCalendarAuth user_id={self.user_id} email={self.google_email}>'

    @staticmethod
    def _get_cipher():
        """Get Fernet cipher for encryption/decryption"""
        key = os.getenv('GOOGLE_TOKEN_ENCRYPTION_KEY')
        if not key:
            raise ValueError("GOOGLE_TOKEN_ENCRYPTION_KEY not set in environment")
        return Fernet(key.encode())

    def set_access_token(self, token: str):
        """Encrypt and store access token"""
        cipher = self._get_cipher()
        self.encrypted_access_token = cipher.encrypt(token.encode()).decode()

    def get_access_token(self) -> str:
        """Decrypt and return access token"""
        cipher = self._get_cipher()
        return cipher.decrypt(self.encrypted_access_token.encode()).decode()

    def set_refresh_token(self, token: str):
        """Encrypt and store refresh token"""
        cipher = self._get_cipher()
        self.encrypted_refresh_token = cipher.encrypt(token.encode()).decode()

    def get_refresh_token(self) -> str:
        """Decrypt and return refresh token"""
        cipher = self._get_cipher()
        return cipher.decrypt(self.encrypted_refresh_token.encode()).decode()

    def is_token_expired(self) -> bool:
        """Check if access token is expired"""
        return datetime.utcnow() >= self.token_expiry


class CalendarEvent(db.Model):
    """Calendar events from Google Calendar or created in app"""
    __tablename__ = 'calendar_events'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Google Calendar sync
    google_event_id = db.Column(db.String(255), nullable=True, index=True)
    google_calendar_id = db.Column(db.String(255), default='primary')
    is_from_google = db.Column(db.Boolean, default=False)
    needs_sync = db.Column(db.Boolean, default=False)  # Pending changes to push

    # Event details
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(255), nullable=True)

    # Timing
    start_datetime = db.Column(db.DateTime, nullable=False, index=True)
    end_datetime = db.Column(db.DateTime, nullable=True)
    all_day = db.Column(db.Boolean, default=False)
    timezone = db.Column(db.String(50), default='UTC')

    # Categorization
    event_type = db.Column(db.String(50), default='task')
    # Types: 'task', 'appointment', 'meeting', 'social', 'wellness', 'work', 'personal'

    color = db.Column(db.String(7), nullable=True)  # Hex color

    # Phase awareness
    recommended_phase = db.Column(db.String(20), nullable=True)
    # Phase when event occurs (calculated at display time)
    actual_phase = db.Column(db.String(20), nullable=True)

    # Task-specific fields
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    # Recurrence (basic support)
    is_recurring = db.Column(db.Boolean, default=False)
    recurrence_rule = db.Column(db.String(255), nullable=True)  # iCalendar RRULE

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_synced_at = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<CalendarEvent "{self.title}" on {self.start_datetime.date()}>'

    def to_dict(self):
        """Convert event to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'location': self.location,
            'start': self.start_datetime.isoformat() if self.start_datetime else None,
            'end': self.end_datetime.isoformat() if self.end_datetime else None,
            'all_day': self.all_day,
            'event_type': self.event_type,
            'color': self.color,
            'completed': self.completed,
            'is_from_google': self.is_from_google,
            'google_event_id': self.google_event_id
        }

    def to_google_calendar_event(self):
        """Convert to Google Calendar API event format"""
        event = {
            'summary': self.title,
            'location': self.location or '',
            'description': self.description or '',
        }

        # Handle all-day vs timed events
        if self.all_day:
            event['start'] = {'date': self.start_datetime.date().isoformat()}
            if self.end_datetime:
                event['end'] = {'date': self.end_datetime.date().isoformat()}
            else:
                event['end'] = {'date': self.start_datetime.date().isoformat()}
        else:
            event['start'] = {
                'dateTime': self.start_datetime.isoformat(),
                'timeZone': self.timezone
            }
            if self.end_datetime:
                event['end'] = {
                    'dateTime': self.end_datetime.isoformat(),
                    'timeZone': self.timezone
                }

        # Add phase information in extended properties
        if self.actual_phase:
            event['extendedProperties'] = {
                'private': {
                    'phase': self.actual_phase,
                    'created_in_app': 'true',
                    'event_type': self.event_type
                }
            }

        # Add color based on phase
        if self.actual_phase:
            phase_color_map = {
                'Menstrual': '4',   # Flamingo
                'Follicular': '9',  # Blueberry
                'Ovulatory': '10',  # Basil
                'Luteal': '5'       # Banana
            }
            event['colorId'] = phase_color_map.get(self.actual_phase, '1')

        return event

    @staticmethod
    def from_google_calendar_event(google_event, user_id):
        """Create CalendarEvent from Google Calendar API event"""
        # Extract start/end times
        start = google_event.get('start', {})
        end = google_event.get('end', {})

        if 'dateTime' in start:
            # Timed event
            start_datetime = datetime.fromisoformat(start['dateTime'].replace('Z', '+00:00'))
            end_datetime = datetime.fromisoformat(end['dateTime'].replace('Z', '+00:00')) if 'dateTime' in end else None
            all_day = False
            timezone = start.get('timeZone', 'UTC')
        else:
            # All-day event
            from datetime import datetime as dt
            start_datetime = dt.fromisoformat(start['date'])
            end_datetime = dt.fromisoformat(end['date']) if 'date' in end else None
            all_day = True
            timezone = 'UTC'

        # Extract phase info if exists
        ext_props = google_event.get('extendedProperties', {}).get('private', {})

        event = CalendarEvent(
            user_id=user_id,
            google_event_id=google_event['id'],
            is_from_google=True,
            title=google_event.get('summary', 'Untitled Event'),
            description=google_event.get('description', ''),
            location=google_event.get('location', ''),
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            all_day=all_day,
            timezone=timezone,
            event_type=ext_props.get('event_type', 'appointment'),
            actual_phase=ext_props.get('phase'),
            last_synced_at=datetime.utcnow()
        )

        return event

