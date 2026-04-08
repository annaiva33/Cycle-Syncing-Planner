# Google Calendar Integration - Complete Implementation Guide

## Overview

This guide walks through implementing **two-way Google Calendar sync** with the Cycle Syncing Planner. Users will be able to:
- ✅ View their Google Calendar events in the cycle calendar
- ✅ Create events in the app that sync to Google Calendar
- ✅ Edit and delete events (bidirectional sync)
- ✅ Get phase-aware scheduling recommendations

---

## Part 1: Google Cloud Setup (Prerequisites)

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name: `cycle-syncing-planner`
4. Click "Create"
5. Wait for project creation (30 seconds)

### Step 2: Enable Google Calendar API

1. In Cloud Console, select your project
2. Navigate to "APIs & Services" → "Library"
3. Search for "Google Calendar API"
4. Click on it → Click "Enable"
5. Wait for activation

### Step 3: Configure OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen"
2. Select **"External"** (unless you have Google Workspace)
3. Click "Create"

**App Information**:
- **App name**: Cycle Syncing Planner
- **User support email**: Your email
- **App logo**: (Optional, skip for now)
- **Developer contact**: Your email

**Scopes**: Click "Add or Remove Scopes"
- Search and add: `https://www.googleapis.com/auth/calendar`
- This allows full read/write access to calendars

**Test Users** (while in development):
- Add your Google email address
- Click "Save and Continue"

### Step 4: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Application type: **"Web application"**
4. Name: `Cycle Syncing Planner Web Client`

**Authorized redirect URIs**:
```
Development:
http://localhost:5000/oauth2callback
http://127.0.0.1:5000/oauth2callback

Production (replace with your domain):
https://yourdomain.com/oauth2callback
```

5. Click "Create"
6. **Download JSON** → Save as `client_secret.json`
7. **IMPORTANT**: Never commit this file to Git!

### Step 5: Get Your Credentials

From the downloaded `client_secret.json`:
```json
{
  "web": {
    "client_id": "YOUR_CLIENT_ID.apps.googleusercontent.com",
    "client_secret": "YOUR_CLIENT_SECRET",
    "redirect_uris": ["http://localhost:5000/oauth2callback"],
    ...
  }
}
```

---

## Part 2: Environment Setup

### Step 1: Update `.env` File

Create/update `.env` in project root:

```bash
# Existing
SECRET_KEY=your-secret-key-here

# Google Calendar API
GOOGLE_CLIENT_ID=your_client_id_from_json.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret_from_json
GOOGLE_REDIRECT_URI=http://localhost:5000/oauth2callback

# Encryption key for token storage (generate a new one)
GOOGLE_TOKEN_ENCRYPTION_KEY=your-32-byte-encryption-key-here
```

**Generate encryption key** (run in Python terminal):
```python
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
# Copy the output to GOOGLE_TOKEN_ENCRYPTION_KEY
```

### Step 2: Update `.gitignore`

Add to `.gitignore`:
```
# Google Calendar credentials
client_secret.json
token.json
.env

# Encryption keys
*.key
```

### Step 3: Install Required Packages

Update `requirements.txt`:
```
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
python-dotenv==1.0.0
Werkzeug==3.0.0

# Google Calendar Integration
google-auth==2.25.2
google-auth-oauthlib==1.2.0
google-auth-httplib2==0.2.0
google-api-python-client==2.110.0

# Token encryption
cryptography==41.0.7
```

Install:
```bash
pip install -r requirements.txt
```

---

## Part 3: Security Considerations

### Token Storage Security

**⚠️ CRITICAL**: Google OAuth tokens must be encrypted at rest.

**Why?**
- Access tokens grant full calendar access
- Refresh tokens are long-lived
- Compromise = unauthorized calendar access

**How we handle it:**
1. Encrypt tokens before storing in database
2. Use Fernet symmetric encryption (from `cryptography` library)
3. Store encryption key in environment variables (never in code)
4. Decrypt only when making API calls

### User Privacy

**Data we store:**
- Encrypted OAuth tokens
- Basic event data (title, time, description)
- User's Google email (for identification)

**Data we DON'T store:**
- Calendar contents permanently
- Event details after disconnection
- Any data from non-synced calendars

**GDPR Compliance:**
- Users can disconnect at any time
- Deleting connection removes all tokens
- Clear consent screen before OAuth flow

---

## Part 4: OAuth Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  Step 1: User clicks "Connect Google Calendar"             │
│  /settings → Button                                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 2: Redirect to Google OAuth                           │
│  GET /connect-google                                         │
│  → Generates authorization URL                               │
│  → Redirects to accounts.google.com                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 3: User logs in to Google & grants permissions        │
│  Google shows: "Cycle Syncing Planner wants to access       │
│                 your Google Calendar"                        │
│  User clicks "Allow"                                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 4: Google redirects back with authorization code      │
│  GET /oauth2callback?code=AUTH_CODE&state=STATE             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 5: Exchange code for tokens                           │
│  - Send code to Google token endpoint                       │
│  - Receive: access_token, refresh_token, expires_in         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 6: Encrypt and store tokens in database               │
│  - Encrypt using Fernet                                      │
│  - Store in GoogleCalendarAuth table                         │
│  - Link to user_id                                           │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 7: Fetch user's events from Google Calendar           │
│  - Use access token                                          │
│  - Fetch next 90 days of events                              │
│  - Store in local database                                   │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 8: Redirect to calendar with success message          │
│  - Show "Google Calendar connected!"                         │
│  - Display events in calendar views                          │
└─────────────────────────────────────────────────────────────┘
```

---

## Part 5: Token Refresh Flow

Access tokens expire after 1 hour. Here's how refresh works:

```
┌─────────────────────────────────────────────────────────────┐
│  User views calendar                                         │
│  → App attempts to fetch Google events                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│  Check if access token is expired                            │
│  - Compare stored expiry time with current time              │
└────────────────────────┬────────────────────────────────────┘
                         │
           ┌─────────────┴──────────────┐
           │                            │
           ▼                            ▼
    Token Valid                  Token Expired
           │                            │
           │                            ▼
           │              ┌────────────────────────────────┐
           │              │ Use refresh token to get new   │
           │              │ access token from Google       │
           │              └──────────────┬─────────────────┘
           │                            │
           │                            ▼
           │              ┌────────────────────────────────┐
           │              │ Update stored tokens           │
           │              │ (new access token + expiry)    │
           │              └──────────────┬─────────────────┘
           │                            │
           └────────────────┬───────────┘
                            │
                            ▼
           ┌────────────────────────────────┐
           │ Make API call with valid token │
           └────────────────────────────────┘
```

---

## Part 6: Event Sync Strategy

### Fetch Strategy (Read from Google)

**When to fetch:**
- ✅ On OAuth connection
- ✅ When user views calendar
- ✅ Every 15 minutes (background job, optional)
- ✅ When user manually clicks "Sync Now"

**What to fetch:**
- Next 90 days of events
- Only from primary calendar (configurable)
- Single events + recurring event instances

**Where to store:**
```
CalendarEvent table:
- event_id (Google's event ID)
- user_id
- google_event_id (for sync tracking)
- title, description
- start_datetime, end_datetime
- is_from_google (True)
- last_synced_at
```

### Push Strategy (Write to Google)

**When to push:**
- ✅ User creates event in our app
- ✅ User edits event in our app
- ✅ User deletes event in our app

**What to push:**
```python
Google Calendar Event format:
{
  'summary': 'Event title',
  'description': 'Event description + phase info',
  'start': {'dateTime': '2025-01-15T14:00:00Z'},
  'end': {'dateTime': '2025-01-15T15:00:00Z'},
  'colorId': '9',  # Phase-based color
  'extendedProperties': {
    'private': {
      'phase': 'Follicular',
      'day_in_cycle': '8',
      'created_in_app': 'true'
    }
  }
}
```

### Conflict Resolution

**If event modified in both places:**
1. Compare `updated` timestamps
2. Last modified wins
3. Show user notification: "Event updated in Google Calendar"

---

## Part 7: Database Schema

### New Tables

```sql
-- OAuth tokens (encrypted)
CREATE TABLE google_calendar_auth (
    id INTEGER PRIMARY KEY,
    user_id INTEGER UNIQUE NOT NULL,
    encrypted_access_token TEXT NOT NULL,
    encrypted_refresh_token TEXT NOT NULL,
    token_expiry DATETIME NOT NULL,
    google_email VARCHAR(255),
    connected_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_synced_at DATETIME,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Synced events
CREATE TABLE calendar_events (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    google_event_id VARCHAR(255),  -- NULL if created locally, not yet synced

    -- Event details
    title VARCHAR(255) NOT NULL,
    description TEXT,
    location VARCHAR(255),

    -- Timing
    start_datetime DATETIME NOT NULL,
    end_datetime DATETIME,
    all_day BOOLEAN DEFAULT FALSE,
    timezone VARCHAR(50) DEFAULT 'UTC',

    -- Categorization
    event_type VARCHAR(50) DEFAULT 'task',
    color VARCHAR(7),  -- Hex color

    -- Phase recommendation
    recommended_phase VARCHAR(20),
    actual_phase VARCHAR(20),  -- Phase when event occurs

    -- Sync tracking
    is_from_google BOOLEAN DEFAULT FALSE,
    last_synced_at DATETIME,
    needs_sync BOOLEAN DEFAULT FALSE,  -- Pending changes to push

    -- Task-specific
    completed BOOLEAN DEFAULT FALSE,
    completed_at DATETIME,

    -- Metadata
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_events_user_date ON calendar_events(user_id, start_datetime);
CREATE INDEX idx_events_google_id ON calendar_events(google_event_id);
```

---

## Part 8: API Rate Limits & Quotas

### Google Calendar API Limits

**Free tier (per project):**
- 1,000,000 requests/day
- 10 requests/second/user

**Typical usage per user:**
- Initial sync: ~10 requests
- Daily usage: ~20-50 requests
- **Supports ~20,000 active users comfortably**

### Best Practices

1. **Cache events locally** (don't fetch on every page load)
2. **Batch requests** when possible
3. **Use exponential backoff** on errors
4. **Implement rate limiting** in your code
5. **Sync only when needed** (not every minute)

---

## Part 9: Error Handling

### Common Errors

**1. Invalid Grant (401)**
- Cause: Refresh token expired or revoked
- Solution: Re-authenticate user, show "Reconnect Google Calendar" message

**2. Rate Limit Exceeded (429)**
- Cause: Too many requests
- Solution: Exponential backoff, retry after 60 seconds

**3. Token Expired (401)**
- Cause: Access token expired
- Solution: Auto-refresh using refresh token

**4. Forbidden (403)**
- Cause: User revoked permissions
- Solution: Prompt re-authentication

### Error Response Strategy

```python
try:
    # Make API call
    events = service.events().list(...).execute()
except HttpError as error:
    if error.resp.status == 401:
        # Try refresh token
        refresh_access_token(user_id)
        # Retry once
    elif error.resp.status == 429:
        # Rate limited
        time.sleep(60)
        # Log and notify user
    elif error.resp.status == 403:
        # Permission denied
        flash("Please reconnect Google Calendar")
    else:
        # Generic error
        log_error(error)
        flash("Calendar sync failed, try again later")
```

---

## Part 10: Testing

### Local Testing

**1. Test OAuth flow:**
```bash
# Start app
python app.py

# Open browser
http://localhost:5000/settings

# Click "Connect Google Calendar"
# Complete OAuth flow
# Verify tokens stored in database
```

**2. Test event fetch:**
```python
# In Python shell
from modules.google_calendar_service import fetch_google_events
events = fetch_google_events(user_id)
print(f"Fetched {len(events)} events")
```

**3. Test event creation:**
- Create event in app
- Check if it appears in Google Calendar
- Verify event_id is stored

**4. Test two-way sync:**
- Create event in Google Calendar
- Refresh app
- Verify event appears in app
- Edit in app
- Verify change in Google Calendar

### Production Checklist

- [ ] Use HTTPS (required by Google)
- [ ] Update redirect URI in Google Console
- [ ] Set proper environment variables
- [ ] Enable production consent screen
- [ ] Monitor API quota usage
- [ ] Set up error logging
- [ ] Implement sync status monitoring

---

## Part 11: Phase-Aware Features

### Smart Scheduling

When user creates an event, show recommendation:

```
Creating event: "Intense Workout"

🌼 Recommended phases: Follicular, Ovulatory
📅 Suggested dates:
   - Jan 8 (Follicular, Day 8) ✨ Optimal
   - Jan 15 (Ovulatory, Day 15) ✨ Optimal
   - Jan 22 (Luteal, Day 22) ⚠️ Low energy

Current selection: Jan 22
💡 Tip: Consider rescheduling to Jan 8 for better energy alignment
```

### Color Coding in Google Calendar

Map phases to Google Calendar colors:

```python
GOOGLE_CALENDAR_COLORS = {
    'Menstrual': '4',   # Flamingo (pink-red)
    'Follicular': '9',  # Blueberry (blue)
    'Ovulatory': '10',  # Basil (green)
    'Luteal': '5'       # Banana (yellow)
}
```

Events created in app automatically use phase colors in Google Calendar!

---

## Part 12: User Experience Flow

### Connection Flow

**Settings Page:**
```
┌──────────────────────────────────────┐
│ Google Calendar Integration          │
├──────────────────────────────────────┤
│                                      │
│ Status: Not Connected                │
│                                      │
│ [Connect Google Calendar]            │
│                                      │
│ ℹ️ Your calendar events will appear  │
│   alongside your cycle phases.       │
│   Events created here will sync to   │
│   Google Calendar automatically.     │
└──────────────────────────────────────┘
```

**After Connection:**
```
┌──────────────────────────────────────┐
│ Google Calendar Integration          │
├──────────────────────────────────────┤
│ Status: ✅ Connected                 │
│ Email: user@gmail.com                │
│ Last synced: 2 minutes ago           │
│                                      │
│ [Sync Now]  [Disconnect]             │
│                                      │
│ 📊 Statistics:                       │
│   • 45 events synced                 │
│   • 12 created in app                │
│   • 33 from Google Calendar          │
└──────────────────────────────────────┘
```

### Calendar View with Events

**Month View:**
```
┌─────────────────────────┐
│ 25  FOLLICULAR         │ ← Phase background (blue)
│                         │
│ 🔵 Team Meeting 2pm    │ ← From Google (blue dot)
│ ⚪ Gym Session 6pm     │ ← Created in app (white dot)
└─────────────────────────┘
```

**Week View:**
```
┌────────────────────────┐
│      Wednesday         │
│        25              │
│    FOLLICULAR          │
├────────────────────────┤
│ 09:00 ┌──────────────┐ │
│       │ Stand-up     │ │ ← Google event
│ 10:00 └──────────────┘ │
│       ┌──────────────┐ │
│ 14:00 │ Team Meeting │ │ ← Google event
│       └──────────────┘ │
│ 18:00 ┌──────────────┐ │
│       │ Gym Session  │ │ ← App event
│       └──────────────┘ │
└────────────────────────┘
```

---

## Summary

This guide covers:
- ✅ Complete Google Cloud setup
- ✅ OAuth 2.0 flow implementation
- ✅ Secure token storage with encryption
- ✅ Two-way sync architecture
- ✅ Error handling and rate limiting
- ✅ Phase-aware scheduling
- ✅ User experience flows

**Next steps:**
1. Set up Google Cloud project (15 minutes)
2. Implement database models (see next file)
3. Build OAuth routes (see integration code)
4. Create Google Calendar service
5. Integrate with calendar views
6. Test thoroughly

This provides a production-ready foundation for Google Calendar integration! 🚀
