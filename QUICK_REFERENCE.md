# 📋 Quick Reference - Event System

## File Structure

```
cycle-syncing-planner/
├── app.py                          # Main Flask app with event API routes
├── init_db.py                      # Database initialization script
├── requirements.txt                # Python dependencies
│
├── database/
│   └── models.py                   # CalendarEvent, GoogleCalendarAuth models
│
├── modules/
│   ├── calendar_service.py         # Phase calculation functions
│   ├── google_calendar_service.py  # Google Calendar API wrapper
│   ├── cycle_calculator.py         # Cycle math utilities
│   └── recommendations.py          # Phase-based recommendations
│
├── static/
│   ├── css/
│   │   └── style.css              # Main styles + event UI styles
│   └── js/
│       └── events.js              # Event management JavaScript
│
├── templates/
│   ├── base.html                  # Base template
│   ├── calendar.html              # Calendar page (includes views)
│   ├── calendar_month.html        # Month view grid
│   ├── calendar_week.html         # Week view columns
│   ├── calendar_year.html         # Year view overview
│   ├── event_modal.html           # Event creation/edit modal
│   └── settings.html              # Google Calendar connection UI
│
└── instance/
    └── cycle_planner.db           # SQLite database
```

---

## Key Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database (creates tables)
python init_db.py

# Run app
python app.py
# or
flask run
```

### Testing
```bash
# Verify Google setup
python test_google_setup.py

# Run calendar service tests
python test_calendar_service.py

# View database
sqlite3 instance/cycle_planner.db
sqlite> SELECT * FROM calendar_events;
sqlite> .exit
```

### Development
```bash
# Enable debug mode (in app.py)
app.run(debug=True)

# Clear all events
sqlite3 instance/cycle_planner.db "DELETE FROM calendar_events;"

# Generate encryption key
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

## API Endpoints

### Events API

**GET /api/events**
```bash
curl "http://localhost:5000/api/events?start=2025-01-01&end=2025-01-31"
```
Response:
```json
{
  "events": [
    {
      "id": 1,
      "title": "Team Meeting",
      "start": "2025-01-15T10:00:00",
      "end": "2025-01-15T11:00:00",
      "event_type": "meeting",
      "location": "Conference Room",
      "description": "Q1 Planning",
      "all_day": false,
      "phase": "follicular",
      "completed": false
    }
  ]
}
```

**POST /api/events**
```bash
curl -X POST http://localhost:5000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Yoga Class",
    "start": "2025-01-20T07:00:00",
    "end": "2025-01-20T08:00:00",
    "event_type": "wellness",
    "all_day": false
  }'
```

**PUT /api/events/:id**
```bash
curl -X PUT http://localhost:5000/api/events/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title", "location": "New Location"}'
```

**DELETE /api/events/:id**
```bash
curl -X DELETE http://localhost:5000/api/events/1
```

### Google Calendar API

**GET /google-calendar/connect**
- Initiates OAuth flow
- Redirects to Google authorization

**GET /oauth2callback**
- Handles OAuth callback
- Exchanges code for tokens
- Triggers initial sync

**POST /google-calendar/sync**
- Manual sync trigger
- Returns sync statistics

**POST /google-calendar/disconnect**
- Removes Google connection
- Deletes stored tokens

---

## Database Schema

### calendar_events
```sql
CREATE TABLE calendar_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    start DATETIME NOT NULL,
    end DATETIME,
    event_type VARCHAR(50),
    location VARCHAR(200),
    all_day BOOLEAN DEFAULT 0,
    phase VARCHAR(20),
    completed BOOLEAN DEFAULT 0,
    google_event_id VARCHAR(200),
    needs_sync BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```

### google_calendar_auth
```sql
CREATE TABLE google_calendar_auth (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    google_email VARCHAR(200),
    encrypted_access_token TEXT,
    encrypted_refresh_token TEXT,
    token_expiry DATETIME,
    last_synced_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);
```

---

## JavaScript API

### EventManager Class

**Initialize:**
```javascript
const eventManager = new EventManager();
```

**Load Events:**
```javascript
await eventManager.loadEvents();
```

**Create Event:**
```javascript
eventManager.openCreateModal(new Date('2025-01-20'));
```

**Edit Event:**
```javascript
eventManager.openEditModal(eventObject);
```

**Delete Event:**
```javascript
await eventManager.deleteEvent();
```

**Notifications:**
```javascript
eventManager.showNotification('Success!', 'success');
eventManager.showNotification('Error!', 'error');
```

---

## CSS Classes

### Calendar Elements
```css
.calendar-cell              /* Day cell in month view */
.calendar-cell-empty        /* Empty cells (other month) */
.calendar-cell-date         /* Date number */
.calendar-cell-events       /* Event container in cell */
.week-day-column           /* Day column in week view */
.week-day-events           /* Event container in week */
```

### Event Display
```css
.event-bar                 /* Event visual element */
.event-bar-title           /* Event title text */
.event-bar-time            /* Time label */
.event-completed           /* Completed event styling */
```

### Phase Classes
```css
.phase-menstrual           /* Red tones */
.phase-follicular          /* Green tones */
.phase-ovulatory           /* Pink tones */
.phase-luteal              /* Purple tones */
```

### Modal
```css
.event-modal               /* Modal overlay */
.event-modal-content       /* Modal container */
.event-form                /* Form inside modal */
.form-group                /* Form field container */
.form-actions              /* Button container */
```

---

## Event Types & Colors

| Type | Color | Hex | Use Case |
|------|-------|-----|----------|
| task | Blue | #3b82f6 | To-dos, errands |
| appointment | Purple | #8b5cf6 | Doctor, salon |
| meeting | Pink | #ec4899 | Work meetings |
| social | Orange | #f59e0b | Social events |
| wellness | Green | #10b981 | Exercise, yoga |
| work | Indigo | #6366f1 | Work tasks |
| personal | Cyan | #06b6d4 | Personal time |

---

## Phase Calculation

```python
from modules.calendar_service import compute_phase_for_date

phase, day_in_cycle = compute_phase_for_date(
    cycle_start_date=user.cycle_data.cycle_start_date,
    cycle_length=user.cycle_data.cycle_length,
    target_date=event_date
)
```

**Returns:**
- `phase`: "menstrual", "follicular", "ovulatory", "luteal"
- `day_in_cycle`: Integer (1-28 typically)

---

## Common Code Snippets

### Create Event (Python)
```python
from database.models import CalendarEvent
from modules.calendar_service import compute_phase_for_date

event = CalendarEvent(
    user_id=current_user.id,
    title="Team Meeting",
    start=datetime(2025, 1, 20, 10, 0),
    end=datetime(2025, 1, 20, 11, 0),
    event_type='meeting',
    location='Conference Room'
)

# Calculate phase
phase, _ = compute_phase_for_date(
    user.cycle_data.cycle_start_date,
    user.cycle_data.cycle_length,
    event.start.date()
)
event.phase = phase

db.session.add(event)
db.session.commit()
```

### Query Events (Python)
```python
from datetime import datetime
from database.models import CalendarEvent

# Get events for date range
events = CalendarEvent.query.filter(
    CalendarEvent.user_id == user_id,
    CalendarEvent.start >= start_date,
    CalendarEvent.start <= end_date
).order_by(CalendarEvent.start).all()
```

### Render Events (JavaScript)
```javascript
events.forEach(event => {
    const cell = document.querySelector(`[data-date="${event.start}"]`);
    if (cell) {
        const eventBar = document.createElement('div');
        eventBar.className = 'event-bar';
        eventBar.style.backgroundColor = getEventColor(event.event_type);
        eventBar.textContent = event.title;
        cell.querySelector('.calendar-cell-events').appendChild(eventBar);
    }
});
```

---

## Environment Variables

```env
# Required
SECRET_KEY=your-secret-key-here
SQLALCHEMY_DATABASE_URI=sqlite:///instance/cycle_planner.db

# Optional (for Google Calendar)
GOOGLE_CLIENT_ID=xxx.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=xxx
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:5000/oauth2callback
GOOGLE_TOKEN_ENCRYPTION_KEY=xxx (Fernet key)
```

---

## Debugging Tips

### Enable Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Check JavaScript Console
- Press F12 in browser
- Look for red errors
- Check Network tab for failed API calls

### Verify Data Flow
1. Check frontend: Browser console logs
2. Check backend: Flask terminal logs
3. Check database: SQLite queries
4. Check API: curl commands

### Common Issues

**Events not showing:**
- Check date range in API call
- Verify `data-date` attributes exist
- Check JavaScript console for errors

**Modal not opening:**
- Verify events.js is loaded
- Check for JavaScript errors
- Ensure event listeners attached

**Sync failures:**
- Run `python test_google_setup.py`
- Check Google credentials
- Verify OAuth redirect URI

---

## Quick Testing Workflow

1. **Start Fresh:**
   ```bash
   rm instance/cycle_planner.db
   python init_db.py
   python app.py
   ```

2. **Register & Onboard:**
   - Create test account
   - Enter cycle data

3. **Test Events:**
   - Create event in month view
   - Edit event
   - Delete event
   - Test week view
   - Test quick add button

4. **Test Sync (if configured):**
   - Connect Google Calendar
   - Click "Sync Now"
   - Verify events appear

5. **Check Mobile:**
   - Open on phone
   - Test touch interactions
   - Verify responsive layout

---

## Documentation Index

- **SETUP_TESTING_GUIDE.md**: Complete setup instructions
- **EVENT_MANAGEMENT_GUIDE.md**: Feature documentation
- **GOOGLE_INTEGRATION_SUMMARY.md**: Google Calendar details
- **IMPLEMENTATION_SUMMARY.md**: Project overview
- **EVENTS_ARCHITECTURE.md**: Technical design

---

## Next Steps

1. ✅ Setup environment
2. ✅ Initialize database
3. ✅ Run application
4. ✅ Test basic features
5. ⏭️ Configure Google Calendar (optional)
6. ⏭️ Test sync functionality
7. ⏭️ Deploy to production
8. ⏭️ Add advanced features

---

## Support

For issues or questions:
1. Check documentation files
2. Review browser console
3. Check Flask logs
4. Verify database state
5. Test with curl commands

Happy coding! 🚀
