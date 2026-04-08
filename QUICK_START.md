# Quick Start Guide - Testing the New Calendar Features

## Prerequisites

The app should already be set up with:
- Flask and dependencies installed
- SQLite database initialized
- A test user account with cycle data

## Starting the Application

```bash
cd /workspaces/228561755/cycle-syncing-planner
python app.py
```

The app will start on `http://127.0.0.1:5000` (or the configured port).

## Testing the New Features

### 1. Month View (Default)

**URL**: `http://127.0.0.1:5000/calendar`

**What to test**:
- ✅ See a full month grid with 7 columns (Mon-Sun)
- ✅ Each day has a phase-specific background color:
  - 🌸 Menstrual: soft pink (#f3e0e3)
  - 🌼 Follicular: soft blue (#c9dfee)
  - 🌕 Ovulatory: soft green (#e4fac6)
  - 🍂 Luteal: soft yellow (#fbfbcb)
- ✅ Today's date is highlighted with a blue circle
- ✅ Phase name appears below each date
- ✅ Legend on the left side shows all four phases
- ✅ Click "< >" arrows to navigate months
- ✅ Click "Today" button to return to current month

**Try these URLs**:
```
/calendar?view=month&year=2024&month=1   # January 2024
/calendar?view=month&year=2025&month=6   # June 2025
```

---

### 2. Week View

**URL**: `http://127.0.0.1:5000/calendar?view=week`

**What to test**:
- ✅ See 7 vertical columns (Mon-Sun)
- ✅ Each column shows:
  - Weekday name and date
  - Phase name and cycle day number
  - Three time blocks (Morning/Afternoon/Evening)
- ✅ Full column is colored by phase
- ✅ Today's date has blue circle
- ✅ Click "< >" arrows to navigate weeks
- ✅ Click "Week" button in toolbar to activate this view

**Try these URLs**:
```
/calendar?view=week                      # Current week
/calendar?view=week&week_start=2024-12-23  # Specific week
```

---

### 3. Year View

**URL**: `http://127.0.0.1:5000/calendar?view=year`

**What to test**:
- ✅ See 12 mini-month grids
- ✅ Each month shows tiny colored squares for days
- ✅ Today has a blue border
- ✅ Hover over days to see tooltips (date, phase, cycle day)
- ✅ Click "< >" arrows to navigate years
- ✅ Click "Year" button in toolbar to activate this view

**Try these URLs**:
```
/calendar?view=year                  # Current year
/calendar?view=year&year=2023        # Year 2023
```

---

### 4. Navigation Testing

**Toolbar Buttons**:
- Click "Today" → should return to current date in active view
- Click "Week" → switches to week view of current week
- Click "Month" → switches to month view of current month
- Click "Year" → switches to year view of current year

**Arrow Navigation**:
- Month view: arrows go to prev/next month
- Week view: arrows go to prev/next week
- Year view: arrows go to prev/next year

**Active State**:
- The currently selected view button should have blue background

---

### 5. Responsive Testing

**Desktop (> 1024px)**:
- Legend appears on the left side
- Calendar takes up most of the width
- All features visible

**Tablet (768px - 1024px)**:
- Open browser dev tools
- Set width to ~800px
- ✅ Legend should move below calendar
- ✅ Layout should remain usable

**Mobile (< 768px)**:
- Set width to ~375px (iPhone size)
- ✅ Toolbar should stack vertically
- ✅ Calendar cells should shrink but remain readable
- ✅ Week view should become single column
- ✅ Year view should show 1-2 months per row

---

### 6. Phase Calculation Accuracy

**Verify phases are calculated correctly**:

1. Check your cycle start date in Settings
2. Calculate manually:
   - Days 1-5: Menstrual
   - Days 6-14: Follicular
   - Days 15-18: Ovulatory
   - Days 19-28: Luteal
3. Compare with what the calendar shows

**Example**: If your cycle started on Dec 1, 2024:
- Dec 1-5: Should be pink (Menstrual)
- Dec 6-14: Should be blue (Follicular)
- Dec 15-18: Should be green (Ovulatory)
- Dec 19-28: Should be yellow (Luteal)
- Dec 29: Should wrap back to pink (Day 1 of next cycle)

---

## Common Issues and Fixes

### Issue: "No predictions available" message
**Fix**: Complete the onboarding form at `/onboarding` with your cycle data

### Issue: Calendar shows wrong month/week
**Fix**: Click "Today" button to reset to current date

### Issue: Layout looks broken on mobile
**Fix**: Hard refresh the page (Ctrl+Shift+R or Cmd+Shift+R)

### Issue: Navigation arrows don't work
**Fix**: Check browser console for JavaScript errors

---

## Running Automated Tests

```bash
cd /workspaces/228561755/cycle-syncing-planner
python test_calendar_service.py
```

All 7 tests should pass:
- ✅ Phase calculation
- ✅ Month calendar generation
- ✅ Week calendar generation
- ✅ Year calendar generation
- ✅ Week start finding
- ✅ Week navigation
- ✅ Cycle wrapping

---

## Quick Visual Checklist

### Month View
```
┌─────────────────────────────────────────────┐
│ [Today] [<] [>]         [Week][Month][Year] │
├─────────────────────────────────────────────┤
│                                              │
│  Legend:    │  Mon Tue Wed Thu Fri Sat Sun │
│  • Menstr   │  [1] [2] [3] [4] [5] [6] [7] │
│  • Follic   │  ... (more weeks)            │
│  • Ovulat   │                              │
│  • Luteal   │  Today has blue circle ●     │
└─────────────────────────────────────────────┘
```

### Week View
```
┌─────────────────────────────────────────────┐
│ [Today] [<] [>]         [Week][Month][Year] │
├─────────────────────────────────────────────┤
│                                              │
│  Mon   Tue   Wed   Thu   Fri   Sat   Sun   │
│  [23]  [24]  [25]  [26]  [27]  [28]  [29]  │
│  FOL   FOL   OVU   OVU   LUT   LUT   LUT   │
│  Day8  Day9  Day10 Day11 Day12 Day13 Day14 │
│                                              │
│  Morning block                               │
│  Afternoon block                             │
│  Evening block                               │
└─────────────────────────────────────────────┘
```

### Year View
```
┌─────────────────────────────────────────────┐
│ [Today] [<] [>]         [Week][Month][Year] │
├─────────────────────────────────────────────┤
│                                              │
│  Jan    Feb    Mar    Apr    (12 months)   │
│  ■■■■■  ■■■■■  ■■■■■  ■■■■■               │
│  ■■■■■  ■■■■■  ■■■■■  ■■■■■  Each square  │
│  ■■●■■  ■■■■■  ■■■■■  ■■■■■  is a day,    │
│  (● = today)                  colored by    │
│                              phase           │
└─────────────────────────────────────────────┘
```

---

## What to Verify

### Functional Requirements
- [x] Month view shows full month with phase colors
- [x] Week view shows 7 days with time blocks
- [x] Year view shows 12 months overview
- [x] Navigation works for all views
- [x] "Today" button works for all views
- [x] Phases calculated correctly across cycle boundaries
- [x] Today's date clearly marked in all views

### Visual Requirements
- [x] Phase colors match design (soft pastels)
- [x] Today indicator is blue circle
- [x] Layout is clean and spacious
- [x] Legend is visible and clear
- [x] Responsive design works on mobile/tablet

### Technical Requirements
- [x] No console errors
- [x] URLs are bookmarkable
- [x] Navigation preserves view state
- [x] Page loads quickly
- [x] Code is maintainable (see IMPLEMENTATION_SUMMARY.md)

---

## Next Steps

Once you've verified everything works:

1. ✅ Read `IMPLEMENTATION_SUMMARY.md` for technical details
2. ✅ Read `EVENTS_ARCHITECTURE.md` for future features plan
3. ✅ Consider implementing events layer (Phase 1 from architecture doc)
4. ✅ Add more personalization based on user's health tracking data
5. ✅ Export/import calendar data
6. ✅ Integration with external calendars

Enjoy your enhanced Cycle Syncing Planner! 🎉
