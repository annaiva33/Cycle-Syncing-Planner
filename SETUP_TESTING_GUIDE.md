# 🚀 Setup & Testing Guide

## Quick Start

### 1. Install Dependencies

```bash
cd /workspaces/228561755/cycle-syncing-planner
pip install -r requirements.txt
```

### 2. Setup Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
SQLALCHEMY_DATABASE_URI=sqlite:///instance/cycle_planner.db

# Google Calendar Integration (Optional - can skip for basic testing)
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_OAUTH_REDIRECT_URI=http://localhost:5000/oauth2callback
GOOGLE_TOKEN_ENCRYPTION_KEY=generate-with-command-below
```

**Generate encryption key:**
```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

### 3. Initialize Database

```bash
python init_db.py
```

Expected output:
```
Creating database tables...
✓ Database tables created successfully!

Tables created:
  - users
  - cycle_data
  - google_calendar_auth
  - calendar_events

Database is ready to use!
```

### 4. Run the Application

```bash
python app.py
```

Or with Flask CLI:
```bash
flask run
```

The app will be available at: **http://localhost:5000**

---

## Testing the Event System

### Test 1: User Registration & Login

1. Navigate to http://localhost:5000
2. Click "Register" and create an account
3. Complete the onboarding form with your cycle data:
   - Cycle start date
   - Average cycle length (typically 28 days)
4. You should be redirected to the dashboard

### Test 2: View Calendar

1. Click "Calendar" in the navigation
2. You should see the month view with phase colors
3. Try switching views:
   - **Week View**: Click "Week" button
   - **Year View**: Click "Year" button
4. Navigate between months/weeks using arrow buttons

### Test 3: Create an Event

**Method 1: Click on a day**
1. In month or week view, click on any day cell
2. The event modal should appear
3. Fill in event details:
   - Title: "Team Meeting"
   - Date: (pre-filled with clicked date)
   - Time: "10:00"
   - Duration: "1 hour"
   - Type: "Meeting"
   - Location: "Office"
4. Click "Save Event"
5. You should see a success notification
6. The event should appear as a colored bar on the calendar

**Method 2: Quick add**
1. Double-click a day for quick event creation

### Test 4: Edit an Event

1. Click on an existing event bar
2. The modal opens with event details pre-filled
3. Modify any field (e.g., change time to "14:00")
4. Click "Save Event"
5. Changes should be reflected immediately

### Test 5: Delete an Event

1. Click on an event to open edit modal
2. Click the red "Delete" button
3. Confirm the deletion
4. Event should disappear from calendar

### Test 6: All-Day Events

1. Create a new event
2. Check the "All day event" checkbox
3. Notice time field becomes optional
4. Save and verify it appears without time label

### Test 7: Different Event Types

Create events with different types to see color coding:
- **Task** (blue): "Finish report"
- **Appointment** (purple): "Doctor visit"
- **Meeting** (pink): "Team standup"
- **Social** (orange): "Dinner with friends"
- **Wellness** (green): "Yoga class"
- **Work** (indigo): "Project deadline"
- **Personal** (cyan): "Read book"

### Test 8: Google Calendar Sync (Optional)

**Prerequisites:**
- Complete Google Cloud Console setup (see GOOGLE_CALENDAR_SETUP.md)
- Add test email to OAuth consent screen test users

**Testing steps:**
1. Go to Settings page
2. Click "Connect Google Calendar"
3. Authorize with Google account
4. Click "Sync Now"
5. Check that Google events appear in your calendar
6. Create a new event locally
7. Sync again - event should appear in Google Calendar

---

## Browser Testing Checklist

### ✅ Desktop (Chrome, Firefox, Safari)
- [ ] Calendar displays correctly in all views
- [ ] Modal opens and closes smoothly
- [ ] Events are clickable and editable
- [ ] Responsive design works on smaller windows

### ✅ Tablet (iPad, Android Tablet)
- [ ] Touch interactions work (tap to create event)
- [ ] Modal is properly sized
- [ ] Calendar cells are touch-friendly
- [ ] Navigation buttons are accessible

### ✅ Mobile (iPhone, Android)
- [ ] Single-column layout on small screens
- [ ] Modal takes full width
- [ ] Form inputs are easily tappable
- [ ] No horizontal scrolling

---

## Common Issues & Solutions

### Issue: "Module not found" error
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Database doesn't exist
**Solution:**
```bash
python init_db.py
```

### Issue: Events not appearing
**Solution:**
1. Open browser console (F12)
2. Check for JavaScript errors
3. Verify API is returning data:
   ```
   Open: http://localhost:5000/api/events?start=2025-01-01&end=2025-01-31
   ```
4. Should return JSON with events array

### Issue: Can't create events
**Solution:**
1. Verify you're logged in
2. Check browser console for errors
3. Test API directly with curl:
   ```bash
   curl -X POST http://localhost:5000/api/events \
     -H "Content-Type: application/json" \
     -d '{"title":"Test","start":"2025-01-15T10:00:00","event_type":"task"}'
   ```

### Issue: Modal doesn't open
**Solution:**
1. Check that `events.js` is loaded:
   - Open browser dev tools
   - Go to Sources tab
   - Look for `static/js/events.js`
2. Verify `data-date` attributes on calendar cells
3. Check console for JavaScript errors

### Issue: Google Calendar sync fails
**Solution:**
1. Run verification script:
   ```bash
   python test_google_setup.py
   ```
2. Check all environment variables are set
3. Verify redirect URI matches Google Console exactly
4. Ensure test email is added to OAuth consent screen

---

## Development Tips

### Enable Debug Mode

In `app.py`, set:
```python
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
```

### View Database Contents

```bash
sqlite3 instance/cycle_planner.db
sqlite> SELECT * FROM calendar_events;
sqlite> .exit
```

### Clear All Events (for testing)

```bash
sqlite3 instance/cycle_planner.db "DELETE FROM calendar_events;"
```

### Test API Endpoints

```bash
# Get events
curl http://localhost:5000/api/events?start=2025-01-01&end=2025-12-31

# Create event
curl -X POST http://localhost:5000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Event",
    "start": "2025-01-20T14:00:00",
    "end": "2025-01-20T15:00:00",
    "event_type": "task"
  }'

# Update event (replace 1 with actual event ID)
curl -X PUT http://localhost:5000/api/events/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'

# Delete event
curl -X DELETE http://localhost:5000/api/events/1
```

### Monitor Logs

Add logging for debugging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## Feature Testing Matrix

| Feature | Month View | Week View | Year View | Status |
|---------|-----------|-----------|-----------|--------|
| View phase colors | ✅ | ✅ | ✅ | Ready |
| Display events | ✅ | ✅ | ⚠️ | In Progress |
| Create event by clicking | ✅ | ✅ | ❌ | Not Implemented |
| Edit event | ✅ | ✅ | N/A | Ready |
| Delete event | ✅ | ✅ | N/A | Ready |
| All-day events | ✅ | ✅ | N/A | Ready |
| Event type colors | ✅ | ✅ | ⚠️ | Ready |
| Google Calendar sync | ✅ | ✅ | ✅ | Ready |

Legend:
- ✅ Fully implemented
- ⚠️ Partially implemented
- ❌ Not yet implemented

---

## Next Steps After Testing

1. **Add Phase-Aware Recommendations**
   - Show scheduling suggestions based on cycle phase
   - "Best time for this activity: Follicular phase"

2. **Implement Recurring Events**
   - Weekly, monthly patterns
   - "Every Tuesday at 10 AM"

3. **Add Event Categories**
   - Custom tags and filters
   - "Work", "Personal", "Health"

4. **Enhance Year View**
   - Show event count dots on days
   - Mini calendar with indicators

5. **Drag-and-Drop Rescheduling**
   - Drag events to different days
   - Especially useful in week view

6. **Event Reminders**
   - Email/push notifications
   - Configurable reminder times

---

## Performance Testing

### Load Test (optional)

Create many events for testing:
```python
# Run in Python console
from app import app, db
from database.models import CalendarEvent, User
from datetime import datetime, timedelta

with app.app_context():
    user = User.query.first()
    for i in range(100):
        event = CalendarEvent(
            user_id=user.id,
            title=f"Test Event {i}",
            start=datetime.now() + timedelta(days=i),
            event_type='task'
        )
        db.session.add(event)
    db.session.commit()
    print("Created 100 test events")
```

### Check Performance

- Monitor page load times
- Check API response times (should be < 200ms)
- Verify smooth scrolling with many events
- Test with 100+ events in a month

---

## Success Criteria

Your app is working correctly when:

✅ **Basic Functionality**
- [ ] Users can register and login
- [ ] Calendar displays with correct phase colors
- [ ] Can switch between month/week/year views
- [ ] Navigation arrows work correctly

✅ **Event Management**
- [ ] Click day to create event
- [ ] Modal opens with correct date pre-filled
- [ ] Can save events successfully
- [ ] Events appear on calendar immediately
- [ ] Can click event to edit
- [ ] Can delete events
- [ ] Changes sync to database

✅ **User Experience**
- [ ] Responsive design works on all devices
- [ ] Smooth animations and transitions
- [ ] No console errors
- [ ] Intuitive UI/UX
- [ ] Fast page loads (< 2 seconds)

✅ **Google Integration** (if configured)
- [ ] Can connect Google Calendar
- [ ] Events sync bidirectionally
- [ ] Sync status shows correctly
- [ ] Can disconnect safely

---

## Getting Help

If you encounter issues:

1. **Check the logs** - Look for error messages in terminal
2. **Browser console** - Press F12 and check Console tab
3. **Verify setup** - Run `python test_google_setup.py`
4. **Review documentation**:
   - IMPLEMENTATION_SUMMARY.md
   - GOOGLE_INTEGRATION_SUMMARY.md
   - EVENTS_ARCHITECTURE.md

Happy testing! 🎉
