# System Architecture Diagram

## Application Flow

```
┌─────────────────────────────────────────────────────────────┐
│                        CLIENT BROWSER                        │
│  ┌────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  Landing   │  │  Dashboard  │  │  Calendar   │          │
│  │  (index)   │  │             │  │  (3 views)  │          │
│  └─────┬──────┘  └──────┬──────┘  └──────┬──────┘          │
│        │                 │                 │                 │
│        └─────────────────┴─────────────────┘                │
│                          │                                   │
└──────────────────────────┼───────────────────────────────────┘
                           │ HTTP Requests
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      FLASK APPLICATION                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                     app.py Routes                     │  │
│  │  ┌──────┐  ┌─────────┐  ┌──────────┐  ┌──────────┐  │  │
│  │  │  /   │  │ /login  │  │ /dashboard│ │ /calendar │  │  │
│  │  └──┬───┘  └────┬────┘  └─────┬────┘  └─────┬────┘  │  │
│  └─────┼───────────┼─────────────┼─────────────┼───────┘  │
│        │           │             │             │           │
│        │           ▼             ▼             ▼           │
│        │     ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│        │     │   Auth   │  │ Current  │  │ Multi-   │    │
│        │     │ Handler  │  │  Phase   │  │  View    │    │
│        │     └──────────┘  │  Logic   │  │ Handler  │    │
│        │                   └─────┬────┘  └─────┬────┘    │
│        │                         │             │          │
│        └─────────────────────────┴─────────────┘          │
│                                  │                         │
│                                  ▼                         │
│  ┌──────────────────────────────────────────────────────┐ │
│  │              modules/calendar_service.py             │ │
│  │  ┌───────────────────────────────────────────────┐  │ │
│  │  │  compute_phase_for_date(...)                  │  │ │
│  │  │  → Calculate phase & cycle day for any date   │  │ │
│  │  └───────────────────────────────────────────────┘  │ │
│  │  ┌───────────────────────────────────────────────┐  │ │
│  │  │  get_month_calendar(...)                      │  │ │
│  │  │  → Generate full month grid with phases       │  │ │
│  │  └───────────────────────────────────────────────┘  │ │
│  │  ┌───────────────────────────────────────────────┐  │ │
│  │  │  get_week_calendar(...)                       │  │ │
│  │  │  → Generate 7-day week with time blocks       │  │ │
│  │  └───────────────────────────────────────────────┘  │ │
│  │  ┌───────────────────────────────────────────────┐  │ │
│  │  │  get_year_calendar(...)                       │  │ │
│  │  │  → Generate 12 mini-months overview           │  │ │
│  │  └───────────────────────────────────────────────┘  │ │
│  └──────────────────────────────────────────────────────┘ │
│                                  │                         │
│                                  ▼                         │
│  ┌──────────────────────────────────────────────────────┐ │
│  │         modules/recommendations.py                   │ │
│  │  - Phase-specific recommendations                   │ │
│  │  - Energy levels, mood descriptions                 │ │
│  │  - Domain-specific tips (work, social, wellness)    │ │
│  └──────────────────────────────────────────────────────┘ │
│                                  │                         │
│                                  ▼                         │
│  ┌──────────────────────────────────────────────────────┐ │
│  │              database/models.py                      │ │
│  │  ┌────────────────┐      ┌─────────────────┐        │ │
│  │  │  User Model    │      │  CycleData      │        │ │
│  │  │  - id          │◄────►│  - cycle_start  │        │ │
│  │  │  - email       │ 1:1  │  - cycle_length │        │ │
│  │  │  - password    │      │  - health data  │        │ │
│  │  └────────────────┘      └─────────────────┘        │ │
│  └──────────────────────────────────────────────────────┘ │
│                                  │                         │
└──────────────────────────────────┼─────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────┐
│                    SQLite Database                          │
│  ┌──────────┐  ┌──────────────┐                            │
│  │  users   │  │  cycle_data  │                            │
│  └──────────┘  └──────────────┘                            │
└─────────────────────────────────────────────────────────────┘
```

---

## Calendar View Rendering Flow

```
User clicks "Month" / "Week" / "Year" button
                    │
                    ▼
       /calendar?view={view}&...
                    │
                    ▼
        ┌───────────────────────┐
        │  app.py: @calendar    │
        │  Extract URL params   │
        └───────────┬───────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼                       ▼
  view=month              view=week              view=year
        │                       │                       │
        ▼                       ▼                       ▼
get_month_calendar()    get_week_calendar()    get_year_calendar()
        │                       │                       │
        ├─ Loop through days ───┤─ Loop through days ──┤
        │                       │                       │
        └──► compute_phase_for_date() for each day ◄───┘
                    │
                    ▼
          { phase, day_in_cycle, phase_class }
                    │
                    ▼
        Build data structure:
        - weeks array (month)
        - days array (week)
        - months array (year)
                    │
                    ▼
        Return to app.py route
                    │
                    ▼
        render_template(
            'calendar.html',
            calendar_data=...,
            today=...,
            ...
        )
                    │
                    ▼
        ┌─────────────────────┐
        │  calendar.html      │
        │  {% include ... %}  │
        └──────────┬──────────┘
                   │
       ┌───────────┼───────────┐
       ▼           ▼           ▼
calendar_month  calendar_week  calendar_year
    .html           .html          .html
       │           │           │
       └───────────┴───────────┘
                   │
                   ▼
         Rendered HTML with:
         - Phase-colored cells
         - Today highlighted
         - Navigation controls
                   │
                   ▼
              Browser
```

---

## Data Flow: Phase Calculation

```
┌──────────────────────────────────────────────────────────┐
│  INPUT: User's Cycle Data                                │
│  - cycle_start_date: 2024-01-01                          │
│  - cycle_length: 28 days                                 │
│  - target_date: 2024-01-15 (query: what phase is this?) │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│  Step 1: Calculate days since cycle start                │
│  days_since_start = (2024-01-15) - (2024-01-01) = 14     │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│  Step 2: Find position in current cycle                  │
│  day_in_cycle = (14 % 28) + 1 = 15                       │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│  Step 3: Calculate phase boundaries (proportional)       │
│  menstrual_end = 5  (days 1-5)                           │
│  follicular_end = 14 (days 6-14)                         │
│  ovulatory_end = 18  (days 15-18)                        │
│  luteal = rest       (days 19-28)                        │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│  Step 4: Determine phase based on day_in_cycle           │
│  15 <= 18 → OVULATORY                                    │
└────────────────────────┬─────────────────────────────────┘
                         │
                         ▼
┌──────────────────────────────────────────────────────────┐
│  OUTPUT: Phase Information                               │
│  {                                                        │
│    "phase": "Ovulatory",                                 │
│    "day_in_cycle": 15,                                   │
│    "phase_class": "phase-ovulatory"                      │
│  }                                                        │
└──────────────────────────────────────────────────────────┘
```

---

## Template Inclusion Hierarchy

```
┌────────────────────────────────────────────────┐
│            base.html (Base Layout)             │
│  ┌──────────────────────────────────────────┐ │
│  │  <nav> Navbar with logo & links          │ │
│  └──────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────┐ │
│  │  <main> {% block content %}              │ │
│  │         ▼                                 │ │
│  │    ┌──────────────────────────────────┐  │ │
│  │    │  calendar.html (extends base)    │  │ │
│  │    │  ┌────────────────────────────┐  │  │ │
│  │    │  │  Toolbar (Today, ◄ ►, Views)│  │ │
│  │    │  └────────────────────────────┘  │  │ │
│  │    │  ┌────────────────────────────┐  │  │ │
│  │    │  │  {% if view == 'month' %}  │  │  │ │
│  │    │  │  {% include ...month.html %}│  │  │ │
│  │    │  │  {% elif view == 'week' %} │  │  │ │
│  │    │  │  {% include ...week.html %} │  │  │ │
│  │    │  │  {% elif view == 'year' %} │  │  │ │
│  │    │  │  {% include ...year.html %} │  │  │ │
│  │    │  └────────────────────────────┘  │  │ │
│  │    └──────────────────────────────────┘  │ │
│  │  {% endblock %}                          │ │
│  └──────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────┐ │
│  │  <footer> Footer content                 │ │
│  └──────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘

Sub-templates (included):
┌───────────────────┐  ┌───────────────────┐  ┌───────────────────┐
│ calendar_month    │  │ calendar_week     │  │ calendar_year     │
│ - Legend sidebar  │  │ - Legend sidebar  │  │ - 12 mini-months  │
│ - 7-column grid   │  │ - 7 day columns   │  │ - Tiny day cells  │
│ - Weekday headers │  │ - Time blocks     │  │ - Hover tooltips  │
│ - Phase-colored   │  │ - Phase info      │  │ - Today marker    │
└───────────────────┘  └───────────────────┘  └───────────────────┘
```

---

## Responsive Breakpoint Flow

```
                    Desktop (>1024px)
┌────────────────────────────────────────────────────┐
│  Toolbar: [Today] [◄] [►]      [Week][Month][Year] │
│  ┌──────┬──────────────────────────────────────┐  │
│  │Legend│  Calendar Grid (Full Width)          │  │
│  │      │                                       │  │
│  │ • M  │  Mon  Tue  Wed  Thu  Fri  Sat  Sun   │  │
│  │ • F  │  ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ │  │
│  │ • O  │  │  │ │  │ │  │ │  │ │  │ │  │ │  │ │  │
│  │ • L  │  └──┘ └──┘ └──┘ └──┘ └──┘ └──┘ └──┘ │  │
│  │      │  ... (more rows)                     │  │
│  └──────┴──────────────────────────────────────┘  │
└────────────────────────────────────────────────────┘

                    Tablet (768-1024px)
┌────────────────────────────────────────────────────┐
│  Toolbar: [Today] [◄] [►]      [Week][Month][Year] │
│  ┌──────────────────────────────────────────────┐ │
│  │  Calendar Grid (Full Width)                  │ │
│  │                                               │ │
│  │  Mon  Tue  Wed  Thu  Fri  Sat  Sun           │ │
│  │  ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐ ┌──┐         │ │
│  │  │  │ │  │ │  │ │  │ │  │ │  │ │  │         │ │
│  │  └──┘ └──┘ └──┘ └──┘ └──┘ └──┘ └──┘         │ │
│  └──────────────────────────────────────────────┘ │
│  ┌──────────────────────────────────────────────┐ │
│  │  Legend: • M  • F  • O  • L  (Horizontal)    │ │
│  └──────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────┘

                    Mobile (<768px)
┌────────────────────────────────┐
│  Toolbar (Stacked):            │
│  ┌──────────────────────────┐ │
│  │ [Today] [◄] [►]          │ │
│  └──────────────────────────┘ │
│  ┌──────────────────────────┐ │
│  │ [Week] [Month] [Year]    │ │
│  └──────────────────────────┘ │
│  ┌──────────────────────────┐ │
│  │ Calendar (Single Column) │ │
│  │ ┌──────────────────────┐ │ │
│  │ │ Week View: Stacked   │ │ │
│  │ │ ┌──────────────────┐ │ │ │
│  │ │ │ Monday           │ │ │ │
│  │ │ └──────────────────┘ │ │ │
│  │ │ ┌──────────────────┐ │ │ │
│  │ │ │ Tuesday          │ │ │ │
│  │ │ └──────────────────┘ │ │ │
│  │ │ ... (more days)     │ │ │
│  │ └──────────────────────┘ │ │
│  └──────────────────────────┘ │
│  Legend: • M • F • O • L      │
└────────────────────────────────┘
```

---

## Future: Events Layer Architecture

```
Current:
┌────────────────────────────────┐
│  Day Cell                      │
│  ┌──────────────────────────┐ │
│  │ Background: Phase Color  │ │
│  │                          │ │
│  │  25                      │ │
│  │  FOLLICULAR              │ │
│  │                          │ │
│  └──────────────────────────┘ │
└────────────────────────────────┘

Future with Events:
┌────────────────────────────────┐
│  Day Cell                      │
│  ┌──────────────────────────┐ │
│  │ Background: Phase Color  │ │
│  │                          │ │
│  │  25                      │ │
│  │  FOLLICULAR              │ │
│  │                          │ │
│  │  [Team Meeting]   ←─────┼─── Event Layer
│  │  [Gym Session]    ←─────┼─── (Overlaid)
│  │  [+2 more]        ←─────┼───
│  │                          │ │
│  └──────────────────────────┘ │
└────────────────────────────────┘

Events Database:
┌──────────────────────────────────────┐
│  Event Model                         │
│  - title                             │
│  - start_datetime                    │
│  - event_type (task/appointment/etc) │
│  - optimal_phase (suggestion)        │
│  - completed (boolean)               │
│  - user_id (foreign key)             │
└──────────────────────────────────────┘
```

---

## Summary

The architecture is designed with:
- **Clean separation**: Presentation ↔ Logic ↔ Data
- **Modularity**: Each view is self-contained
- **Reusability**: Service functions used across views
- **Scalability**: Ready for events layer and more features
- **Maintainability**: Clear file structure, comprehensive docs

This diagram should help visualize how all the pieces fit together! 🏗️
