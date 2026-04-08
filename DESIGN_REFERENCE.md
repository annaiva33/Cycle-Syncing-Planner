# Visual Design Reference - Cycle Syncing Planner

This document provides a visual reference for the calendar views and design system.

---

## Color Palette

### Phase Colors (Backgrounds)
```
Menstrual:  #f3e0e3  ████  Soft pink (PANTONE 705 inspired)
Follicular: #c9dfee  ████  Soft blue (PANTONE 545 inspired)
Ovulatory:  #e4fac6  ████  Soft green
Luteal:     #fbfbcb  ████  Soft yellow
```

### Accent Colors
```
Primary:    #8b5cf6  ████  Purple (brand color)
Secondary:  #ec4899  ████  Pink (brand accent)
Today:      #2563eb  ████  Blue (today marker)
```

### Neutral Colors
```
Dark:       #111827  ████  Text/headings
Gray-700:   #374151  ████  Date numbers
Gray-600:   #4b5563  ████  Phase labels
Gray-500:   #6b7280  ████  Meta text
Border:     #e5e7eb  ████  Borders
Light BG:   #f9fafb  ████  Page background
```

---

## Typography

### Font Stack
```
font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
```

### Font Sizes
- **Hero heading**: 2.2rem (35.2px)
- **Page heading (H1)**: 1.8rem - 2rem
- **Section heading (H2)**: 1.5rem
- **Month name**: 1.25rem
- **Date numbers**: 0.75rem - 1.25rem (depending on view)
- **Phase labels**: 0.75rem - 0.85rem (uppercase)
- **Body text**: 0.95rem
- **Small text**: 0.7rem - 0.85rem

---

## Spacing System

Based on 0.25rem (4px) increments:

```
0.25rem = 4px    → Tiny gaps
0.5rem  = 8px    → Small gaps, padding
0.75rem = 12px   → Medium gaps
1rem    = 16px   → Standard spacing
1.5rem  = 24px   → Large spacing
2rem    = 32px   → Section spacing
```

---

## Component Styles

### Button - Primary
```css
.btn-primary {
    background: #8b5cf6;
    color: white;
    padding: 0.7rem 1.4rem;
    border-radius: 999px;
    font-weight: 600;
}
```

**Visual**: `[ Register Now ]` ← Rounded, purple, white text

### Button - Secondary
```css
.btn-secondary {
    background: white;
    color: #8b5cf6;
    border: 1px solid #e5e7eb;
    padding: 0.7rem 1.4rem;
    border-radius: 999px;
}
```

**Visual**: `[ Today ]` ← Rounded, white, purple text, subtle border

### Navigation Arrows
```css
.calendar-nav-btn {
    padding: 0.3rem 0.6rem;
    border-radius: 999px;
    border: 1px solid #d1d5db;
}
```

**Visual**: `[ < ]  [ > ]` ← Small, rounded, minimal

### View Toggle Buttons
```css
.calendar-view-btn {
    padding: 0.35rem 0.9rem;
    border-radius: 999px;
    background: #f3f4f6;
}

.calendar-view-btn-active {
    background: #2563eb;
    color: white;
}
```

**Visual**: `[ Week ] [ Month ] [ Year ]` ← Pills, active one is blue

---

## Layout Grid Systems

### Month View Grid
```
display: grid;
grid-template-columns: repeat(7, minmax(0, 1fr));
gap: 0;  // No gap, borders provide separation
```

**Cell dimensions**:
- Min height: 80px (desktop), 60px (mobile)
- Aspect ratio: Flexible based on content

### Week View Grid
```
display: grid;
grid-template-columns: repeat(7, 1fr);
gap: 0.5rem;
```

**Column dimensions**:
- Equal width (1fr each)
- Min height: 350px

### Year View Grid
```
display: grid;
grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
gap: 1.25rem;
```

**Mini-month dimensions**:
- Min width: 240px (desktop), 200px (tablet), 150px (mobile)
- Auto-fit: Responsive number of columns

---

## Calendar Cell Anatomy

### Month View Cell
```
┌─────────────────────┐
│ 25                  │ ← Date number (0.75rem, bold)
│                     │
│ FOLLICULAR          │ ← Phase name (0.75rem, uppercase, gray)
│                     │
│ background: #c9dfee │ ← Phase color fills entire cell
│ border-left: 3px    │ ← Darker accent on left edge
└─────────────────────┘
```

**Dimensions**:
- Padding: 0.35rem 0.45rem
- Border-right & bottom: 1px solid #f3f4f6

### Today Cell Variation
```
┌─────────────────────┐
│  ╭───╮              │
│  │ 25│              │ ← Date in blue circle
│  ╰───╯              │
│                     │
│ FOLLICULAR          │
└─────────────────────┘
```

**Today indicator**:
- Width/height: 24px
- Border-radius: 999px (circle)
- Background: #2563eb (blue)
- Color: white

### Week View Column
```
┌────────────────────┐
│      Wed           │ ← Weekday (0.75rem, uppercase, gray)
│       25           │ ← Date number (1.25rem, bold)
├────────────────────┤
│  FOLLICULAR        │ ← Phase name (0.85rem, uppercase)
│  Day 8             │ ← Cycle day (0.7rem, gray)
├────────────────────┤
│  Morning           │ ← Time blocks
│  ┌──────────────┐  │   (placeholders for events)
│  │              │  │
│  └──────────────┘  │
│  Afternoon         │
│  ┌──────────────┐  │
│  │              │  │
│  └──────────────┘  │
│  Evening           │
│  ┌──────────────┐  │
│  │              │  │
│  └──────────────┘  │
└────────────────────┘
```

**Dimensions**:
- Border-radius: 0.5rem
- Padding: 0.75rem
- Min-height: 350px
- Full column colored by phase

### Year View Mini-Cell
```
┌──┐  ← Tiny square (aspect-ratio: 1)
│  │     Background: phase color
└──┘     Size: ~20-30px depending on screen
```

**Today variation**: Box-shadow: inset 0 0 0 2px #2563eb

---

## Responsive Breakpoints

### Desktop (> 1024px)
```
Legend: Left sidebar (220px)
Calendar: Flex-grow to fill
Toolbar: Single row
```

### Tablet (768px - 1024px)
```
Legend: Moves below calendar, horizontal layout
Calendar: Full width
Toolbar: Single row, slightly compressed
Week grid: Flexible columns (may wrap)
```

### Mobile (< 768px)
```
Legend: Below calendar, wraps to multiple rows
Calendar: Full width, smaller cells
Toolbar: Stacks vertically
  - Navigation buttons on one row
  - View toggles on another row
Week grid: Single column (vertical days)
Year grid: 1-2 months per row
```

---

## Hover & Interaction States

### Calendar Cell Hover (Month)
```css
.calendar-cell:hover {
    cursor: pointer;
    box-shadow: inset 0 0 0 2px rgba(37, 99, 235, 0.3);
}
```

### Year Mini-Cell Hover
```css
.year-day-cell:hover {
    transform: scale(1.15);
    z-index: 10;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.15);
}
```

### Button Hover
```css
.btn-primary:hover {
    background: #7c3aed;  /* Slightly darker */
}

.btn-secondary:hover {
    background: #f3f4f6;  /* Light gray */
}
```

---

## Legend Component

### Vertical (Desktop)
```
Each day is colored by phase:

● Menstrual
● Follicular
● Ovulatory
● Luteal
```

**Dot styles**:
- Size: 14px × 14px
- Border-radius: 999px (circle)
- Border: 1px solid #d1d5db
- Background: Phase color

### Horizontal (Tablet/Mobile)
```
Each day is colored by phase:
● Menstrual  ● Follicular  ● Ovulatory  ● Luteal
```

---

## Accessibility Features

### Color Contrast
All text on phase backgrounds meets WCAG AA standards:
- Dark gray (#4b5563) on light pastels: ✓ 4.5:1+
- White on blue today marker: ✓ 7:1+

### Focus States
All interactive elements have visible focus rings:
```css
:focus-visible {
    outline: 2px solid #2563eb;
    outline-offset: 2px;
}
```

### Screen Reader Support
- Semantic HTML: `<nav>`, `<main>`, `<button>`
- ARIA labels on navigation buttons
- Alt text for any icons
- Table structure for calendar grids

---

## Dark Mode Consideration (Future)

Proposed adjustments for dark mode:

```
Background: #1f2937 (dark gray)
Phase colors: Slightly desaturated, higher contrast
  - Menstrual:  #8b5a6b
  - Follicular: #5b7a9c
  - Ovulatory:  #7a9d5b
  - Luteal:     #9c9d5b
Text: #f9fafb (light gray)
Borders: #374151 (medium gray)
```

---

## Animation & Transitions

### Subtle Transitions
```css
transition: all 0.15s ease;
```

Applied to:
- Button hover states
- Year cell hover (scale)
- Focus states

### No Animations
Avoid animations on:
- Phase color changes (instant)
- Calendar grid rendering
- Navigation (page transitions)

**Reason**: Keep the app feeling fast and responsive, not gimmicky.

---

## Design Principles

1. **Phase colors are primary**: Everything else is secondary
2. **Clean and spacious**: Generous whitespace, not cramped
3. **Google Calendar inspiration**: Familiar patterns, intuitive
4. **Mobile-first responsive**: Works on all devices
5. **Performance over flourish**: Fast loading, minimal JS
6. **Accessible by default**: High contrast, semantic HTML
7. **Consistent patterns**: Same styles across all views

---

## Component Hierarchy (Visual Weight)

From most to least prominent:

1. **Today indicator** (blue circle) - Most eye-catching
2. **Date numbers** - Bold, prominent
3. **Phase background colors** - Fill cells, provide context
4. **Phase labels** - Subtle, informational
5. **Borders and dividers** - Barely visible, structural
6. **Legend** - Supporting info, not focal point

---

## Print Styles (Future)

For printing monthly calendars:

```css
@media print {
    .calendar-toolbar { display: none; }
    .calendar-legend-side { page-break-before: avoid; }
    .calendar-cell { page-break-inside: avoid; }

    /* Ensure phase colors print */
    .phase-menstrual { background: #f3e0e3 !important; }
    /* ... etc */
}
```

---

## Summary

The design is:
- **Clean**: Minimal visual noise
- **Colorful**: Phase colors provide personality
- **Familiar**: Google Calendar-like interaction patterns
- **Responsive**: Works on all devices
- **Accessible**: High contrast, semantic markup
- **Performant**: Fast, no heavy animations

This creates a **professional yet approachable** calendar that puts cycle awareness front and center. 🎨
