# Cycle Syncing Planner
#### Video Demo: <(https://youtu.be/24Ika1ikPvQ?si=zlPIL5WmVNMLvZVF)>
#### Description:

## Concept

The Cycle Syncing Planner is designed to help women align their lives with their hormonal cycles. It empowers users to plan their workload, social and romantic life, travels in harmony with their biological rhythms. This app addresses the lack of understanding of women’s health and challenges the obsession with hustle culture, which often ignores the unique needs of women.

## The Problem

Society is largely structured around constant, daily rhythms. For example, men’s hormone levels follow a predictable morning‐peak, evening‐dip pattern, but women’s bodies follow a monthly cycle. This mismatch means that many women feel “out of sync”: rigid schedules fail to account for their fluctuating needs. As a result, women often feel overwhelmed by expectations and struggle to explain recurrent changes in mood, focus, or energy. Dr. Cassandra Simmons of NewYork-Presbyterian explains that understanding hormone effects is beneficial for everyone: “anyone can benefit from understanding how hormones affect almost every system in the body and day-to-day functions.” In short, ignoring the menstrual rhythm can lead to stress, confusion, and suboptimal well-being.

## Benefits of Cycle Syncing

When women plan activities according to their cycle phase, they report various benefits. For example, tailoring routines to the cycle may:
- **Reduce menstrual discomfort**: Aligning diet, exercise, and tasks with the cycle can decrease period symptoms (cramps, bloating).
- **Improve mood and energy**: Planning high-energy tasks during mid-cycle and allowing rest during low-energy phases can stabilize mood and lower stress.
- **Enhance fertility awareness**: Tracking ovulation and hormones helps women plan for pregnancy if desired, by pinpointing ovulation and understanding fertile windows.


## Scientific Evidence

Emerging research confirms that female hormones affect brain and body function across the cycle. For example:
- **Follicular/Ovulatory Phase (High Estrogen)**: In the first half of the cycle (after menstruation), rising estradiol tends to boost energy and cognition. Estrogen is lowest during menstruation, so energy is low. As estrogen climbs, many women experience sharper focus and memory. In fact, studies find that “results…suggest improved performance at times of high estradiol levels” (late follicular/ovulation). One neuroimaging study found brain network complexity and global connectivity peak right before ovulation (when estradiol is highest).
- **Luteal Phase (High Progesterone)**: After ovulation, progesterone rises. Progesterone is metabolized into neurosteroids (like allopregnanolone) that enhance GABAergic activity, producing sedative/anxiolytic effects. Clinically, this often feels like calm or introspection. Research shows high progesterone levels are associated with increased emotional memory and amygdala activity. In other words, the luteal phase tends to favor rest, reflection, and emotional processing, whereas performance of certain high-energy tasks may slightly dip.

## Prerequisites

The app assumes a natural, ovulatory cycle. Key prerequisites include:
- **Regular menstrual cycle**: Cycle syncing is easiest with a consistent cycle length. Women with irregular periods may still use the app, but a predictable cycle simplifies phase-based planning.
- **Not on hormonal birth control**: Contraceptives that suppress ovulation eliminate the normal hormonal fluctuations. As experts note, “cycle syncing doesn’t really apply if you’re on [synthetic] birth control.” Women on hormonal contraception can still monitor their general patterns, but true natural syncing requires untampered cycles.

## The Solution

The Cycle Syncing Planner app helps women understand and plan around their cycles. It provides a visual calendar of the four menstrual phases (Menstrual, Follicular, Ovulatory, Luteal) and educates users on what to expect in each phase. For example, it highlights that estrogen is lowest during menstruation (so conserve energy and focus on self-care) and peaks at ovulation (so schedule challenging tasks or social events then). The app generates personalized recommendations: it might suggest heavy workouts or important meetings during high-energy days, and lighter activity or rest during PMS days. Users receive prompts to log their mood, appetite, or symptoms and adjust future plans accordingly. In short, our planner transforms cycle data into actionable guidance – e.g., “Peak energy days – set ambitious goals!” or “Menstrual days – schedule lighter duties or relaxation.” This empowers women to make choices that fit their natural rhythms, rather than forcing themselves into a rigid schedule.

## Features

1. **Cycle Tracking**: Visualize each cycle phase on a calendar. The app records dates of menstruation and predicts phases, so users see at a glance whether they are in Menstrual, Follicular, Ovulatory, or Luteal phase. (It also alerts users when phases start/end.)
2. **Phase-Based Recommendations**: For each phase, the planner offers tips and ideas. For example, in the Follicular phase it might suggest high-intensity workouts (energy is rising), while in the Luteal phase it suggests calming activities (when progesterone is high).
3. **Event Planning**: Schedule tasks, meetings, and social events in context. Users can attach notes or priorities to dates, and the app will remind them if an event is planned for a low-energy phase – offering alternative suggestions if needed.
4. **Google Calendar Integration**: Sync the cycle and plan with Google Calendar. Phase indicators and suggested tasks can be overlaid on the user’s existing schedule for seamless planning.
5. **Responsive Design**: The interface works on desktop and mobile. Users can check their cycle and receive notifications on any device (phone, tablet, laptop) to stay aligned wherever they are.

## Technical Implementation

### Tech Stack

**Backend:**
- **Python 3.8+**: Core application language
- **Flask**: Lightweight WSGI web application framework for routing and session management
- **SQLAlchemy**: ORM for database abstraction and migrations
- **SQLite**: Development database (production-ready PostgreSQL support available)
- **Flask-Login**: User authentication and session management
- **Werkzeug**: Password hashing and security utilities

**Frontend:**
- **HTML5/CSS3**: Semantic markup and responsive styling
- **JavaScript (ES6+)**: Client-side interactivity and AJAX requests
- **Jinja2**: Server-side templating engine for dynamic content rendering
- **Bootstrap 5**: Responsive UI components and grid system

**External APIs:**
- **Google Calendar API (OAuth 2.0)**: Bidirectional calendar synchronization
- **Google Cloud Platform**: OAuth credential management and API access

### Architecture

cycle-syncing-planner/
├── app.py                 # Flask application entry point
├── init_db.py            # Database initialization script
├── requirements.txt      # Python dependencies
├── modules/
│   ├── auth/            # Authentication logic and routes
│   ├── cycle/           # Cycle calculation algorithms
│   ├── events/          # Event management system
│   └── calendar/        # Google Calendar integration
├── database/
│   └── models.py        # SQLAlchemy ORM models
├── templates/           # Jinja2 HTML templates
└── static/              # CSS, JavaScript, images
```

**Key Components:**
- **Cycle Prediction Algorithm**: Calculates phase boundaries using average cycle length and last period date, applying a moving window approach for phase transitions
- **Event Scheduler**: Maps user events to cycle phases with conflict detection and optimization suggestions
- **OAuth Integration Layer**: Handles Google Calendar authentication flow, token refresh, and event synchronization
- **SQLAlchemy Models**: User, Cycle, Event, and CalendarToken entities with relational mappings

## Getting Started

To set up and run the Cycle Syncing Planner locally, follow these steps:
1. **Setup**:
   ```bash
   cd cycle-syncing-planner
   pip install -r requirements.txt
   python init_db.py
   ```
2. **Run the App**:
   ```bash
   python app.py
   ```
   The Flask development server starts on `http://localhost:5000` with auto-reload enabled.

3. **Access the application**:
   Open your browser to [http://localhost:5000](http://localhost:5000)

## Project Files Explained

**app.py**: Main Flask application with all routes, user authentication, session management, and API endpoints. Handles registration/login, dashboard, calendar views, event CRUD operations, and Google Calendar OAuth integration.

**init_db.py**: Database initialization script that creates SQLite tables for users, cycle_data, events, and google_events.

**requirements.txt**: Lists all Python dependencies including Flask, google-api-python-client, cryptography, and other packages.

**modules/cycle_calculator.py**: Core cycle calculation logic including functions to determine phase for any date, calculate phase boundaries, and predict next period.

**modules/recommendations.py**: Returns phase-specific recommendations for activities, nutrition, and self-care based on hormonal patterns.

**modules/calendar_service.py**: Generates calendar data structures for month, week, and year views with phase colors and event information.

**modules/google_calendar_service.py**: Handles Google Calendar OAuth flow, token encryption/storage, automatic token refresh, and two-way event synchronization.

**database/models.py**: Defines SQLite database schema with tables for users, cycle tracking, events, and Google Calendar sync.

**templates/base.html**: Master template with navigation bar, flash messages, and common HTML structure that all other pages extend.

**templates/index.html**: Landing page explaining cycle syncing concept, benefits, and the four phases with call-to-action buttons.

**templates/register.html & login.html**: User authentication forms with validation for creating accounts and logging in.

**templates/onboarding.html**: First-time setup wizard collecting last period date, cycle length, and optional health metrics.

**templates/dashboard.html**: Main user interface showing current phase, cycle day, next period prediction, and phase-specific recommendations.

**templates/calendar.html**: Calendar container page with view switcher (month/week/year), navigation controls, and event modal.

**templates/calendar_month.html**: Month grid view displaying days with phase colors, event bars, and click-to-create functionality.

**templates/calendar_week.html**: Seven-day detailed view showing events by time with phase information for each day.

**templates/calendar_year.html**: Annual overview with 12 mini-calendars showing phase patterns across the entire year.

**templates/event_modal.html**: Modal dialog for creating/editing events with fields for title, date, time, location, type, and description.

**templates/settings.html**: Settings page for updating cycle information, managing Google Calendar connection, and account preferences.

**static/css/style.css**: Comprehensive stylesheet with CSS Grid layouts, phase colors, responsive design, modal animations, and accessibility features.

**static/js/events.js**: Client-side JavaScript for event modal interactions, form validation, AJAX API requests, and dynamic calendar updates.

**.env**: Environment variables storing Google OAuth credentials, Flask secret key, and encryption key (never committed to Git).

## Design Choices Explained

### Why Flask Instead of Django?
Flask is lightweight and gives me full control. Django includes many features I don't need (admin panel, ORM migrations). For an MVP, Flask's simplicity was the right choice. If this scales, I might reconsider.

### Why SQLite?
SQLite requires no separate database server, making deployment trivial. It's perfect for a single-user or small-scale app. If I expect thousands of users, I'd migrate to PostgreSQL, but for now, SQLite is ideal.

### Why Session-Based Auth Instead of JWT?
Flask's built-in session management is secure and simple. JWTs are useful for APIs or mobile apps, but for a web app where the backend and frontend are coupled, sessions are easier to implement and debug.

### Why Not Use a Frontend Framework?
I considered React or Vue, but decided against it because:
1. The interactivity is relatively simple (modals, form submissions)
2. Server-side rendering with Jinja is fast and SEO-friendly
3. Avoiding build tools (webpack, npm) simplifies deployment
4. Learning curve - I'm more comfortable with vanilla JavaScript

For a future version with real-time updates or complex state management, I'd reconsider.

### Why Separate Templates for Each Calendar View?
I could have used one template with conditional rendering, but separate templates make each view easier to understand and modify. The trade-off is a bit of duplication, but clarity is more important than brevity.

### Why Encrypt Google OAuth Tokens?
Storing OAuth tokens in plain text is a security risk. If someone gains access to the database, they could access users' Google accounts. Fernet encryption (symmetric) is fast and secure for this use case.

### Why Four Phases Instead of Three or Five?
The four-phase model (Menstrual, Follicular, Ovulatory, Luteal) is the most common in scientific literature and cycle syncing resources. It balances granularity with simplicity - enough detail to be useful without being overwhelming.

### Why Color-Code Everything?
Visual associations are powerful. Consistent color coding helps users quickly understand what phase they're in without reading text. I chose soft, pastel colors to avoid visual fatigue.

### Why Include Google Calendar Integration?
Many users already have calendars. Rather than asking them to migrate, two-way sync means they can keep their existing workflow while gaining cycle awareness. This was a key feature to make the app practical for daily use.

### Planned Features

**Machine Learning Integration:**
- **Predictive Modeling**: to predict cycle irregularities based on historical data
- **Personalized Recommendations**: train collaborative filtering algorithms to suggest optimal activities per user
- **Anomaly Detection**: Use unsupervised learning to flag unusual cycle patterns for health awareness

**Advanced Analytics:**
- **Data Visualization**: Integrate Chart.js or D3.js for interactive cycle trend graphs and heatmaps
- **Symptom Correlation Analysis**: Implement statistical correlation matrices (Pearson/Spearman) between symptoms and cycle phases
- **Export Functionality**: Generate PDF/CSV reports using ReportLab or pandas for healthcare providers














