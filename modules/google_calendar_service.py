"""
Google Calendar Integration Service

Handles OAuth2 authentication and two-way sync with Google Calendar API.
"""

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import os


# Google OAuth scopes
SCOPES = ['https://www.googleapis.com/auth/calendar']

# OAuth redirect URI (must match Google Cloud Console settings)
REDIRECT_URI = os.getenv('GOOGLE_OAUTH_REDIRECT_URI', 'http://localhost:5000/oauth2callback')


def get_oauth_flow():
    """Create OAuth flow for Google Calendar authentication"""
    client_id = os.getenv('GOOGLE_CLIENT_ID')
    client_secret = os.getenv('GOOGLE_CLIENT_SECRET')

    # Validate credentials are configured
    if not client_id or client_id == 'your-google-client-id-here':
        raise ValueError('GOOGLE_CLIENT_ID not configured in .env file. Please see GOOGLE_OAUTH_SETUP.md')
    if not client_secret or client_secret == 'your-google-client-secret-here':
        raise ValueError('GOOGLE_CLIENT_SECRET not configured in .env file. Please see GOOGLE_OAUTH_SETUP.md')

    client_secrets = {
        "web": {
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uris": [REDIRECT_URI],
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token"
        }
    }

    flow = Flow.from_client_config(
        client_secrets,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

    return flow


def get_authorization_url(state: str = None) -> str:
    """
    Generate Google OAuth authorization URL

    Args:
        state: Optional state parameter for CSRF protection

    Returns:
        Authorization URL to redirect user to
    """
    flow = get_oauth_flow()

    authorization_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        state=state,
        prompt='consent'  # Force consent to get refresh token
    )

    return authorization_url


def exchange_code_for_tokens(code: str) -> Dict:
    """
    Exchange authorization code for access and refresh tokens

    Args:
        code: Authorization code from OAuth callback

    Returns:
        Dictionary with token information
    """
    flow = get_oauth_flow()
    flow.fetch_token(code=code)

    creds = flow.credentials

    return {
        'access_token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'client_secret': creds.client_secret,
        'scopes': creds.scopes,
        'expiry': creds.expiry
    }


def get_credentials_from_auth(google_auth) -> Credentials:
    """
    Create Credentials object from GoogleCalendarAuth model

    Args:
        google_auth: GoogleCalendarAuth database model instance

    Returns:
        Google Credentials object
    """
    creds = Credentials(
        token=google_auth.get_access_token(),
        refresh_token=google_auth.get_refresh_token(),
        token_uri='https://oauth2.googleapis.com/token',
        client_id=os.getenv('GOOGLE_CLIENT_ID'),
        client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
        scopes=SCOPES
    )

    # Refresh token if expired
    if google_auth.is_token_expired():
        from google.auth.transport.requests import Request
        creds.refresh(Request())

        # Update stored tokens
        google_auth.set_access_token(creds.token)
        google_auth.token_expiry = creds.expiry

    return creds


def fetch_google_calendar_events(
    google_auth,
    start_date: datetime,
    end_date: datetime,
    calendar_id: str = 'primary'
) -> List[Dict]:
    """
    Fetch events from Google Calendar

    Args:
        google_auth: GoogleCalendarAuth instance
        start_date: Start of date range
        end_date: End of date range
        calendar_id: Google Calendar ID (default: 'primary')

    Returns:
        List of event dictionaries
    """
    try:
        creds = get_credentials_from_auth(google_auth)
        service = build('calendar', 'v3', credentials=creds)

        # Format dates for API
        time_min = start_date.isoformat() + 'Z'
        time_max = end_date.isoformat() + 'Z'

        events_result = service.events().list(
            calendarId=calendar_id,
            timeMin=time_min,
            timeMax=time_max,
            maxResults=2500,  # Google's max
            singleEvents=True,
            orderBy='startTime'
        ).execute()

        return events_result.get('items', [])

    except HttpError as error:
        print(f'An error occurred: {error}')
        return []


def create_google_calendar_event(
    google_auth,
    event_data: Dict,
    calendar_id: str = 'primary'
) -> Optional[str]:
    """
    Create event in Google Calendar

    Args:
        google_auth: GoogleCalendarAuth instance
        event_data: Event data in Google Calendar format
        calendar_id: Google Calendar ID

    Returns:
        Google event ID or None if failed
    """
    try:
        creds = get_credentials_from_auth(google_auth)
        service = build('calendar', 'v3', credentials=creds)

        event = service.events().insert(
            calendarId=calendar_id,
            body=event_data
        ).execute()

        return event.get('id')

    except HttpError as error:
        print(f'Error creating event: {error}')
        return None


def update_google_calendar_event(
    google_auth,
    event_id: str,
    event_data: Dict,
    calendar_id: str = 'primary'
) -> bool:
    """
    Update event in Google Calendar

    Args:
        google_auth: GoogleCalendarAuth instance
        event_id: Google Calendar event ID
        event_data: Updated event data
        calendar_id: Google Calendar ID

    Returns:
        True if successful, False otherwise
    """
    try:
        creds = get_credentials_from_auth(google_auth)
        service = build('calendar', 'v3', credentials=creds)

        service.events().update(
            calendarId=calendar_id,
            eventId=event_id,
            body=event_data
        ).execute()

        return True

    except HttpError as error:
        print(f'Error updating event: {error}')
        return False


def delete_google_calendar_event(
    google_auth,
    event_id: str,
    calendar_id: str = 'primary'
) -> bool:
    """
    Delete event from Google Calendar

    Args:
        google_auth: GoogleCalendarAuth instance
        event_id: Google Calendar event ID
        calendar_id: Google Calendar ID

    Returns:
        True if successful, False otherwise
    """
    try:
        creds = get_credentials_from_auth(google_auth)
        service = build('calendar', 'v3', credentials=creds)

        service.events().delete(
            calendarId=calendar_id,
            eventId=event_id
        ).execute()

        return True

    except HttpError as error:
        print(f'Error deleting event: {error}')
        return False


def sync_events_from_google(user, start_date: datetime, end_date: datetime):
    """
    Sync events from Google Calendar to local database

    Args:
        user: User instance
        start_date: Start of sync range
        end_date: End of sync range

    Returns:
        Tuple of (created_count, updated_count)
    """
    from database.models import db, CalendarEvent

    if not user.google_auth:
        return 0, 0

    google_events = fetch_google_calendar_events(
        user.google_auth,
        start_date,
        end_date
    )

    created_count = 0
    updated_count = 0

    for g_event in google_events:
        # Check if event already exists
        existing = CalendarEvent.query.filter_by(
            user_id=user.id,
            google_event_id=g_event['id']
        ).first()

        if existing:
            # Update existing event
            updated_event = CalendarEvent.from_google_calendar_event(g_event, user.id)
            existing.title = updated_event.title
            existing.description = updated_event.description
            existing.location = updated_event.location
            existing.start_datetime = updated_event.start_datetime
            existing.end_datetime = updated_event.end_datetime
            existing.all_day = updated_event.all_day
            existing.last_synced_at = datetime.utcnow()
            updated_count += 1
        else:
            # Create new event
            new_event = CalendarEvent.from_google_calendar_event(g_event, user.id)
            db.session.add(new_event)
            created_count += 1

    db.session.commit()

    # Update last sync time
    user.google_auth.last_synced_at = datetime.utcnow()
    db.session.commit()

    return created_count, updated_count


def sync_events_to_google(user):
    """
    Push local events to Google Calendar

    Args:
        user: User instance

    Returns:
        Number of events synced
    """
    from database.models import db, CalendarEvent

    if not user.google_auth:
        return 0

    # Get events that need syncing
    events_to_sync = CalendarEvent.query.filter_by(
        user_id=user.id,
        needs_sync=True,
        is_from_google=False
    ).all()

    synced_count = 0

    for event in events_to_sync:
        google_event_data = event.to_google_calendar_event()

        if event.google_event_id:
            # Update existing Google event
            success = update_google_calendar_event(
                user.google_auth,
                event.google_event_id,
                google_event_data
            )
        else:
            # Create new Google event
            google_event_id = create_google_calendar_event(
                user.google_auth,
                google_event_data
            )
            if google_event_id:
                event.google_event_id = google_event_id
                success = True
            else:
                success = False

        if success:
            event.needs_sync = False
            event.last_synced_at = datetime.utcnow()
            synced_count += 1

    db.session.commit()
    return synced_count


def get_user_google_email(google_auth) -> Optional[str]:
    """
    Get user's Google email address

    Args:
        google_auth: GoogleCalendarAuth instance

    Returns:
        Email address or None
    """
    try:
        creds = get_credentials_from_auth(google_auth)
        service = build('calendar', 'v3', credentials=creds)

        settings = service.settings().get(setting='timezone').execute()
        # Note: Email is typically in the credentials, not settings
        # This is a placeholder - actual implementation may vary

        return google_auth.google_email

    except HttpError:
        return None
