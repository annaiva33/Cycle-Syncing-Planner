# Future Architecture: Events and Tasks Layer

## Overview

This document outlines the proposed architecture for adding an events/tasks layer on top of the existing phase-based calendar, similar to Google Calendar's event system. The design prioritizes maintaining the current phase visualization while enabling users to schedule and track activities aligned with their cycle phases.

## Core Principles

1. **Non-destructive enhancement**: The phase coloring and visualization remain the primary feature
2. **Layered architecture**: Events are rendered on top of phase backgrounds, not replacing them
3. **Phase-aware recommendations**: System can suggest optimal timing for different event types
4. **Flexible data model**: Support various event types (tasks, appointments, habits, goals)

---

## Data Models

### Event Model

```python
class Event(db.Model):
    """User events and tasks overlaid on the cycle calendar"""
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Event details
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)

    # Timing
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=True)
    all_day = db.Column(db.Boolean, default=False)

    # Categorization
    event_type = db.Column(db.String(50), default='task')
    # Types: 'task', 'appointment', 'habit', 'goal', 'social', 'work', 'wellness'

    # Phase alignment (optional - for analytics)
    optimal_phase = db.Column(db.String(20), nullable=True)
    # Suggested phase: 'Menstrual', 'Follicular', 'Ovulatory', 'Luteal', or 'Any'

    # Task-specific fields
    completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)

    # Recurrence (for habits)
    recurring = db.Column(db.Boolean, default=False)
    recurrence_pattern = db.Column(db.String(50), nullable=True)
    # Patterns: 'daily', 'weekly', 'monthly', 'cycle-phase'
    parent_event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=True)

    # Visual customization
    color = db.Column(db.String(7), nullable=True)  # Hex color override

    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = db.relationship('User', backref='events')
```

---

## API Endpoints

### Event CRUD Operations

```python
@app.route('/api/events', methods=['GET'])
def get_events():
    """
    Get events for a date range.
    Query params: start_date, end_date, event_type (optional)
    Returns: JSON list of events
    """

@app.route('/api/events', methods=['POST'])
def create_event():
    """
    Create a new event.
    Body: event data (title, start_datetime, etc.)
    Returns: Created event JSON
    """

@app.route('/api/events/<int:event_id>', methods=['PUT'])
def update_event(event_id):
    """
    Update an existing event.
    Body: updated event data
    Returns: Updated event JSON
    """

@app.route('/api/events/<int:event_id>', methods=['DELETE'])
def delete_event(event_id):
    """
    Delete an event.
    Returns: Success message
    """

@app.route('/api/events/<int:event_id>/complete', methods=['POST'])
def complete_event(event_id):
    """
    Mark a task/habit as completed.
    Returns: Updated event JSON
    """
```

### Phase-aware Recommendations

```python
@app.route('/api/events/suggest-timing', methods=['POST'])
def suggest_event_timing():
    """
    Suggest optimal dates for an event based on type and cycle phase.
    Body: { event_type, duration_hours, preferences }
    Returns: List of suggested date ranges with phase context
    """
```

---

## Front-end Architecture

### Calendar Integration

#### Month View
- Events displayed as small colored bars below the phase name
- Max 3 events shown per day, "+N more" link for overflow
- Click day cell to view/add events in a modal

#### Week View
- Events rendered in time blocks (morning/afternoon/evening)
- Drag-and-drop support for rescheduling
- Visual distinction between event types (icons/borders)

#### Year View
- Small dots or indicators on days with events
- Hover tooltip shows event count
- Year view remains primarily for phase overview

### UI Components

#### Event Modal/Sidebar
```
┌─────────────────────────┐
│ New Event               │
├─────────────────────────┤
│ Title: [____________]   │
│ Date:  [Date picker]    │
│ Time:  [Time picker]    │
│ Type:  [Dropdown]       │
│                         │
│ ☑ Phase Recommendation │
│ → Best for: Follicular  │
│   (High energy phase)   │
│                         │
│ [Cancel]    [Save]      │
└─────────────────────────┘
```

#### Event Display Styles
```css
.calendar-event {
    background: rgba(37, 99, 235, 0.9); /* Blue for tasks */
    color: white;
    padding: 2px 4px;
    border-radius: 3px;
    font-size: 0.7rem;
    margin-top: 2px;
    cursor: pointer;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.calendar-event.event-work { background: #3b82f6; }
.calendar-event.event-social { background: #ec4899; }
.calendar-event.event-wellness { background: #10b981; }
.calendar-event.event-habit { background: #f59e0b; }
```

---

## Business Logic

### Phase-Aware Event Suggestions

Create a new service module: `modules/event_recommendations.py`

```python
EVENT_PHASE_ALIGNMENT = {
    'work_intensive': ['Follicular', 'Ovulatory'],
    'creative': ['Follicular'],
    'social_event': ['Follicular', 'Ovulatory'],
    'presentation': ['Ovulatory'],
    'planning': ['Luteal'],
    'reflection': ['Menstrual', 'Luteal'],
    'rest': ['Menstrual'],
    'exercise_intense': ['Follicular', 'Ovulatory'],
    'exercise_gentle': ['Menstrual', 'Luteal'],
}

def suggest_optimal_dates(
    event_type: str,
    cycle_start_date: date,
    cycle_length: int,
    days_ahead: int = 60
) -> List[Dict]:
    """
    Suggest dates that align with optimal phases for the event type.

    Returns list of date ranges with:
    - start_date, end_date
    - phase
    - confidence_score (0-100)
    - reason (why this timing is good)
    """
```

### Recurring Events Logic

Support various recurrence patterns:
- **Daily**: Every day for X days
- **Weekly**: Same weekday every week
- **Monthly**: Same date every month
- **Cycle-phase**: Same phase each cycle (e.g., "Exercise intensely during Follicular")

---

## UI/UX Flow

### Adding an Event

1. User clicks on a day cell or "Add Event" button
2. Modal opens with event form
3. **Phase recommendation panel** shows:
   - Current phase on selected date
   - Alignment score (good/neutral/suboptimal)
   - Suggestion: "Consider scheduling during [Phase] for better energy alignment"
4. User can override or accept
5. Event saved and displayed on calendar

### Event Interaction

- **Click event**: View details modal
- **Hover event**: Quick preview tooltip
- **Drag event** (week view): Reschedule to different time/day
- **Complete checkbox**: Mark task done (shows checkmark, grays out)

---

## Visual Hierarchy

Maintain clear separation between phase and event layers:

1. **Background**: Phase color (pastel, full cell)
2. **Phase label**: Small uppercase text, subtle
3. **Date number**: Bold, prominent
4. **Events**: Colored bars/chips, distinct from phase colors
5. **Today indicator**: Blue circle around date (highest z-index)

### Example Cell Structure
```
┌─────────────────────────┐
│ Background: #c9dfee     │ ← Phase color (Follicular)
│ ┌─────────────────────┐ │
│ │ (25)  ← Date        │ │
│ │ FOLLICULAR          │ │ ← Phase name
│ │                     │ │
│ │ [Team meeting] ←───┐│ │ ← Events layer
│ │ [Gym session]   │  ││ │
│ │ [+2 more]       │  ││ │
│ └─────────────────┴──┘│ │
└─────────────────────────┘
```

---

## Implementation Phases

### Phase 1: Data Model and API (Foundation)
- Create `Event` model and migrations
- Build REST API endpoints
- Basic CRUD operations

### Phase 2: Month View Integration
- Render events as small bars below phase labels
- Click-to-view event details modal
- Add event form with basic fields

### Phase 3: Week View Enhancement
- Time-based event rendering
- Drag-and-drop rescheduling
- Better event-phase visual integration

### Phase 4: Phase-Aware Features
- Event type to phase alignment suggestions
- Analytics: "You scheduled 80% of intensive work during optimal phases"
- Smart reminders based on phase

### Phase 5: Advanced Features
- Recurring events
- Event templates (common tasks)
- Calendar sync (Google Calendar, iCal)
- Habit tracking with phase correlation

---

## Technical Considerations

### Performance
- Lazy load events (fetch only visible date range)
- Cache phase calculations
- Optimize SQL queries (index on user_id, start_datetime)

### Conflicts
- Handle overlapping events gracefully
- Show stacked events in week view
- Limit displayed events per day in month view

### State Management
- Use vanilla JS with fetch API (no framework needed)
- Store event data in client-side array after fetching
- Update UI reactively on CRUD operations

### Accessibility
- Keyboard navigation for events
- ARIA labels for event items
- Screen reader announcements for phase context

---

## Future Enhancements

1. **AI-powered scheduling**: ML model suggests optimal event timing based on historical completion rates
2. **Team calendars**: Share cycle-aware calendars with teams (privacy-preserving)
3. **Integration with wearables**: Sync with sleep/HRV data for better phase prediction
4. **Habit streaks**: Gamification for recurring wellness tasks
5. **Export/import**: ICS file support for calendar migration

---

## Summary

The events/tasks layer will be built as a **non-intrusive overlay** on the existing phase calendar:

✅ **Phase colors remain primary visual**
✅ **Events displayed as secondary elements**
✅ **Phase-aware recommendations guide users**
✅ **Clean separation of concerns in code**
✅ **Progressive enhancement** - core calendar works without events

This architecture allows users to benefit from cycle syncing while also managing their daily schedule, creating a unique productivity tool that respects hormonal rhythms.
