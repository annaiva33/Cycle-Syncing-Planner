# 🎯 Event Management System - Feature Guide

## Overview

The Cycle Syncing Planner now includes a complete event management system that allows users to:
- Create, edit, and delete events
- View events overlaid on phase-colored calendar
- Sync with Google Calendar (bidirectional)
- Manage different event types with color coding
- Switch between month, week, and year views

---

## 📅 Features

### 1. Event Creation

**Three Ways to Create Events:**

#### A. Click on a Calendar Day
- In month or week view, click any day cell
- Event modal opens with date pre-filled
- Fill in event details and save

#### B. Quick Add Button
- Click "+ Event" button in toolbar
- Opens modal for today's date
- Fast way to add events on the fly

#### C. Double-Click (Coming Soon)
- Double-click a day for instant event creation

### 2. Event Types & Colors

Each event type has a distinct color for visual organization:

| Type | Color | Use Case |
|------|-------|----------|
| **Task** | Blue (#3b82f6) | To-dos, errands, tasks |
| **Appointment** | Purple (#8b5cf6) | Doctor, dentist, salon |
| **Meeting** | Pink (#ec4899) | Work meetings, conferences |
| **Social** | Orange (#f59e0b) | Dinner, parties, hangouts |
| **Wellness** | Green (#10b981) | Yoga, gym, meditation |
| **Work** | Indigo (#6366f1) | Work deadlines, projects |
| **Personal** | Cyan (#06b6d4) | Hobbies, personal time |

### 3. Event Properties

**Required Fields:**
- **Title**: Brief description (max 200 characters)
- **Date**: When the event occurs

**Optional Fields:**
- **Time**: Start time (if not all-day)
- **Duration**: Length in minutes (15min - 4hrs)
- **Location**: Where event takes place
- **Description**: Additional details (max 1000 characters)
- **All Day**: Toggle for full-day events

### 4. Calendar Views

#### Month View
- Grid layout with 7 columns (Mon-Sun)
- Phase colors as background
- Events appear as compact bars below date
- Click day to create event
- Click event bar to edit

#### Week View
- 7-day detailed view
- Larger space for each day
- Events listed vertically
- Shows phase info for each day
- Better for planning detailed schedules

#### Year View
- 12-month overview
- Phase patterns visible
- Event count indicators (coming soon)
- Great for long-term planning

### 5. Event Management

#### Viewing Events
- Events display as colored bars on calendar
- Hover for slight animation effect
- Time shown for timed events
- Checkmark for completed events

#### Editing Events
1. Click event bar
2. Modal opens with current details
3. Modify any field
4. Click "Save Event"
5. Changes reflect immediately

#### Deleting Events
1. Open event in edit modal
2. Click red "Delete" button
3. Confirm deletion
4. Event removed from calendar and database

### 6. Google Calendar Integration

#### Connection
1. Go to Settings page
2. Click "Connect Google Calendar"
3. Authorize with Google account
4. Automatic initial sync

#### Two-Way Sync
- **Pull from Google**: Import Google events to local calendar
- **Push to Google**: Export local events to Google Calendar
- **Automatic**: Events sync on connection and manual trigger

#### Sync Features
- Preserves event details (time, location, description)
- Maintains event relationships (no duplicates)
- Shows last sync time
- Manual "Sync Now" button
- Tracks sync status

#### Phase Information in Google
- Local app phases shown as event colors in Google
- Extended properties store phase data
- Visible across all devices

---

## 🎨 User Interface

### Calendar Toolbar

```
[Today] [◄] [►] [+ Event]          [Week] [Month] [Year]
```

- **Today**: Jump to current date
- **◄ ►**: Navigate previous/next period
- **+ Event**: Quick add event (opens modal for today)
- **Week/Month/Year**: Switch view modes

### Event Modal

**Header:**
- Title: "Create Event" or "Edit Event"
- Close button (×)

**Form Sections:**
1. **Basic Info**: Title (required)
2. **Date & Time**: Date, time, duration
3. **Type & Options**: Event type, all-day toggle
4. **Location**: Optional address/place
5. **Description**: Optional details
6. **Phase Insight**: Shows phase-specific recommendations (when available)

**Actions:**
- Cancel (close without saving)
- Delete (only in edit mode, red button)
- Save Event (primary action, pink button)

### Visual Feedback

**Notifications:**
- Success: Green background, "Event saved successfully!"
- Error: Red background, error message
- Auto-dismiss after 3 seconds
- Slide-in animation from right

**Event Bars:**
- Colored background by type
- Title text (truncated if long)
- Time label (for timed events)
- Checkmark (for completed)
- Hover effect (slight movement + shadow)

---

## 🔧 Technical Details

### Frontend Architecture

**JavaScript (events.js):**
- `EventManager` class handles all event operations
- Singleton pattern (one instance per page)
- Event-driven architecture
- Async API calls with fetch

**Key Methods:**
- `loadEvents()`: Fetch events for current view
- `renderEvents()`: Display events on calendar
- `openCreateModal()`: Show modal for new event
- `openEditModal()`: Show modal with event data
- `saveEvent()`: Create or update event
- `deleteEvent()`: Remove event

**State Management:**
- `events`: Array of all loaded events
- `selectedDate`: Currently selected date
- `editingEvent`: Event being edited (null for new)

### Backend API

**Endpoints:**

```
GET /api/events?start=YYYY-MM-DD&end=YYYY-MM-DD
- Returns: { events: [...] }
- Filters events by date range

POST /api/events
- Body: { title, start, end, event_type, ... }
- Returns: { event: {...} }
- Creates new event

PUT /api/events/<id>
- Body: { title, start, ... }
- Returns: { event: {...} }
- Updates existing event

DELETE /api/events/<id>
- Returns: { message: "deleted" }
- Removes event
```

**Authentication:**
- Session-based (Flask sessions)
- All endpoints require login
- User ID from `session['user_id']`

### Database Schema

**calendar_events table:**
```sql
id              INTEGER PRIMARY KEY
user_id         INTEGER (foreign key)
title           VARCHAR(200) NOT NULL
description     TEXT
start           DATETIME NOT NULL
end             DATETIME
event_type      VARCHAR(50)
location        VARCHAR(200)
all_day         BOOLEAN
phase           VARCHAR(20)
completed       BOOLEAN
google_event_id VARCHAR(200)
needs_sync      BOOLEAN
created_at      DATETIME
updated_at      DATETIME
```

**Relationships:**
- User ↔ CalendarEvent (one-to-many)
- GoogleCalendarAuth ↔ User (one-to-one)

### Phase Calculation

When events are created:
1. Extract event start date
2. Retrieve user's cycle data
3. Call `compute_phase_for_date()`
4. Store phase name in event record
5. Use for color coding in Google Calendar

---

## 🚀 Usage Examples

### Example 1: Morning Routine

**Scenario:** Schedule daily morning yoga

```
Title: Morning Yoga
Date: 2025-01-20
Time: 07:00
Duration: 60 minutes
Type: Wellness
All Day: No
```

**Result:** Green event bar appears at 7:00 AM in week view

### Example 2: Work Meeting

**Scenario:** Quarterly review meeting

```
Title: Q1 Review Meeting
Date: 2025-02-15
Time: 14:00
Duration: 2 hours
Type: Meeting
Location: Conference Room B
Description: Discuss Q1 results and Q2 planning
```

**Result:** Pink event bar with time, syncs to Google Calendar

### Example 3: All-Day Event

**Scenario:** Birthday celebration

```
Title: Sarah's Birthday 🎉
Date: 2025-03-10
All Day: Yes
Type: Social
```

**Result:** Orange event bar without time label

### Example 4: Phase-Aware Planning

**Scenario:** Schedule intense workout during follicular phase

**System shows:**
> 💡 **Phase Insight:** Follicular phase - Your energy is rising! Great time for challenging workouts and new activities.

### Example 5: Bulk Import

**Scenario:** Connect Google Calendar with 50 existing events

**Process:**
1. Click "Connect Google Calendar"
2. Authorize
3. System pulls all events from Google
4. Events appear on cycle-synced calendar
5. Can edit locally and sync back

---

## 📱 Responsive Design

### Desktop (> 1024px)
- Full calendar grid
- Sidebar legends
- Wide modal (600px)
- Multiple events visible per day

### Tablet (768px - 1024px)
- Adjusted grid sizing
- Stacked legends
- Medium modal (90% width)
- Touch-optimized buttons

### Mobile (< 768px)
- Single column layout
- Week view shows 3-4 days
- Full-width modal (95%)
- Large touch targets
- Hamburger menu navigation

---

## 🎯 Best Practices

### Event Organization

**Use Types Effectively:**
- Color code by life area (work, personal, health)
- Consistent naming conventions
- Add locations for appointments
- Include descriptions for complex events

**Plan with Phases:**
- Schedule intense activities in follicular/ovulatory
- Rest and reflection in menstrual
- Important meetings in follicular (high energy)
- Creative work in luteal (introspective)

### Google Calendar Sync

**Best Practices:**
- Sync regularly (daily or after major changes)
- Don't create duplicate events
- Use Google Calendar for reminders
- Local app for phase-aware planning
- Review sync status before important events

**What Syncs:**
✅ Title, date, time, duration
✅ Location, description
✅ Event type (as color in Google)
✅ Phase information (extended properties)

**What Doesn't Sync:**
❌ Recurring patterns (coming soon)
❌ Attachments
❌ Guest lists
❌ Completed status

---

## 🐛 Troubleshooting

### Events Not Appearing

**Check:**
1. Browser console for JavaScript errors
2. API response: `/api/events?start=...&end=...`
3. Date range includes event date
4. User is logged in
5. Events exist in database

**Fix:**
```bash
# Check database
sqlite3 instance/cycle_planner.db "SELECT * FROM calendar_events;"

# Restart Flask app
flask run
```

### Modal Not Opening

**Check:**
1. `events.js` loaded in browser
2. Calendar cells have `data-date` attribute
3. No JavaScript errors in console
4. Event listeners attached

**Fix:**
- Hard refresh (Ctrl+Shift+R)
- Clear browser cache
- Check browser compatibility

### Sync Failures

**Check:**
1. Google credentials valid
2. Token not expired
3. Internet connection
4. OAuth redirect URI matches

**Fix:**
```bash
# Run verification
python test_google_setup.py

# Reconnect if needed
# Go to Settings → Disconnect → Reconnect
```

---

## 🔮 Future Enhancements

### Coming Soon

1. **Recurring Events**
   - Weekly, monthly patterns
   - "Every Tuesday at 10 AM"
   - Edit series or single occurrence

2. **Event Reminders**
   - Email notifications
   - Push notifications (if deployed)
   - Configurable reminder times

3. **Drag-and-Drop**
   - Drag events to reschedule
   - Works in week view
   - Automatic sync after drop

4. **Phase Recommendations**
   - AI-powered suggestions
   - "Best time for this activity"
   - Energy level matching

5. **Event Templates**
   - Save frequent events
   - One-click creation
   - Customizable templates

6. **Year View Events**
   - Dot indicators on days with events
   - Hover to see event count
   - Click to jump to month view

7. **Event Search**
   - Full-text search
   - Filter by type, phase
   - Date range queries

8. **Event Export**
   - Download as CSV
   - iCal format
   - PDF reports

---

## 📊 Analytics & Insights (Future)

**Planned Features:**

- Event count by phase
- Most productive phases
- Event type distribution
- Schedule balance analysis
- Phase-activity correlation
- Recommendations based on patterns

---

## 🔒 Privacy & Security

**Data Protection:**
- Events stored locally in SQLite
- Google tokens encrypted with Fernet
- Session-based authentication
- CSRF protection on OAuth flow
- User data isolated (query filters by user_id)

**What's Shared with Google:**
- Event details you sync
- Phase information (in extended properties)
- App name in Google Calendar

**What's NOT Shared:**
- Cycle data
- Other users' information
- Personal health data
- Account passwords

---

## 💡 Tips & Tricks

**Keyboard Shortcuts (Future):**
- `N` - New event
- `Esc` - Close modal
- `←/→` - Navigate months
- `T` - Go to today

**Quick Workflows:**

1. **Weekly Planning:**
   - Switch to week view
   - Click each day to add events
   - Review phase colors for energy planning

2. **Monthly Overview:**
   - Use month view
   - Color patterns show schedule density
   - Click any day for quick add

3. **Sync Routine:**
   - Morning: Sync to get updates
   - Evening: Plan tomorrow's events
   - Weekly: Review and adjust

**Power User Features:**

- Bookmark specific views
- Use location for travel time estimates
- Event types create visual categories
- Description field for meeting agendas

---

## 📖 Related Documentation

- **IMPLEMENTATION_SUMMARY.md**: Overall project structure
- **GOOGLE_INTEGRATION_SUMMARY.md**: Google Calendar details
- **SETUP_TESTING_GUIDE.md**: Setup and testing instructions
- **EVENTS_ARCHITECTURE.md**: Technical design decisions

---

## 🎉 Success!

You now have a fully functional event management system integrated with your cycle syncing planner! Users can:

✅ Create events with rich details
✅ View events overlaid on phase colors
✅ Sync with Google Calendar
✅ Switch between multiple calendar views
✅ Organize with color-coded event types
✅ Plan according to cycle phases

Happy planning! 🌙✨
