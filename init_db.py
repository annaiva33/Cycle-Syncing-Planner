"""
Database Initialization Script
Creates all tables including new Google Calendar and Event tables
"""

from app import app, db
from database.models import User, CycleData, GoogleCalendarAuth, CalendarEvent

def init_database():
    """Initialize database with all tables"""
    with app.app_context():
        print("Creating database tables...")

        # Create all tables
        db.create_all()

        print("✓ Database tables created successfully!")
        print("\nTables created:")
        print("  - users")
        print("  - cycle_data")
        print("  - google_calendar_auth")
        print("  - calendar_events")
        print("\nDatabase is ready to use!")

if __name__ == '__main__':
    init_database()
