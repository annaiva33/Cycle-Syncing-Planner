/**
 * Event Management JavaScript
 * Handles creating, editing, deleting, and displaying calendar events
 */

class EventManager {
    constructor() {
        this.events = [];
        this.selectedDate = null;
        this.editingEvent = null;
        this.init();
    }

    init() {
        this.setupModalListeners();
        this.setupFormSubmit();
        this.setupQuickAddButton();
        this.setupDayClickHandlers();
        this.loadEvents();
    }

    /**
     * Fetch events for the currently displayed date range
     */
    async loadEvents() {
        const urlParams = new URLSearchParams(window.location.search);
        const view = urlParams.get('view') || 'month';

        let startDate, endDate;

        if (view === 'month') {
            // Get first and last day of displayed month
            const year = parseInt(urlParams.get('year')) || new Date().getFullYear();
            const month = parseInt(urlParams.get('month')) || (new Date().getMonth() + 1);
            startDate = new Date(year, month - 1, 1);
            endDate = new Date(year, month, 0);
        } else if (view === 'week') {
            // Get week range
            const weekStart = urlParams.get('week_start');
            if (weekStart) {
                startDate = new Date(weekStart);
                endDate = new Date(startDate);
                endDate.setDate(endDate.getDate() + 6);
            } else {
                startDate = new Date();
                endDate = new Date();
                endDate.setDate(endDate.getDate() + 6);
            }
        } else if (view === 'day') {
            // Day view - single day
            const dateStr = urlParams.get('date');
            if (dateStr) {
                startDate = new Date(dateStr);
                endDate = new Date(dateStr);
            } else {
                startDate = new Date();
                endDate = new Date();
            }
        } else {
            // Year view - get full year
            const year = parseInt(urlParams.get('year')) || new Date().getFullYear();
            startDate = new Date(year, 0, 1);
            endDate = new Date(year, 11, 31);
        }

        try {
            const response = await fetch(
                `/api/events?start=${startDate.toISOString()}&end=${endDate.toISOString()}`
            );

            if (response.ok) {
                const data = await response.json();
                this.events = data.events;
                this.renderEvents();
            }
        } catch (error) {
            console.error('Error loading events:', error);
        }
    }

    /**
     * Render events in the calendar
     */
    renderEvents() {
        const urlParams = new URLSearchParams(window.location.search);
        const view = urlParams.get('view') || 'month';

        // Clear existing event displays
        document.querySelectorAll('.event-bar, .day-event-in-hour, .day-all-day-event').forEach(el => el.remove());

        if (view === 'day') {
            // Render events for day view
            this.renderDayViewEvents();
        } else {
            // Render events for month/week/year views
            this.events.forEach(event => {
                const eventDate = new Date(event.start);
                const dateStr = eventDate.toISOString().split('T')[0];

                // Find calendar cell for this date
                const cell = document.querySelector(`[data-date="${dateStr}"]`);
                if (cell) {
                    this.addEventToCell(cell, event);
                }
            });
        }
    }

    /**
     * Render events in day view with hourly time slots
     */
    renderDayViewEvents() {
        const allDayContainer = document.querySelector('.day-all-day-events');

        this.events.forEach(event => {
            if (event.all_day) {
                // Render all-day event
                if (allDayContainer) {
                    const eventEl = document.createElement('div');
                    eventEl.className = 'day-all-day-event';
                    eventEl.style.backgroundColor = this.getEventTypeColor(event.event_type);
                    eventEl.innerHTML = `
                        <div class="day-event-title">${event.title}</div>
                        ${event.location ? `<div class="day-event-location">📍 ${event.location}</div>` : ''}
                    `;
                    eventEl.addEventListener('click', () => this.openEditModal(event));
                    allDayContainer.appendChild(eventEl);
                }
            } else {
                // Render timed event in hour block
                const eventDate = new Date(event.start);
                const hour = eventDate.getHours();
                const dateStr = eventDate.toISOString().split('T')[0];

                const hourBlock = document.querySelector(`.day-hour-content[data-date="${dateStr}"][data-hour="${hour}"]`);
                if (hourBlock) {
                    const eventEl = document.createElement('div');
                    eventEl.className = 'day-event-in-hour';
                    eventEl.style.backgroundColor = this.getEventTypeColor(event.event_type);

                    const startTime = eventDate.toLocaleTimeString('en-US', {
                        hour: 'numeric',
                        minute: '2-digit'
                    });

                    eventEl.innerHTML = `
                        <div class="day-event-title">${event.title}</div>
                        <div class="day-event-time">${startTime}</div>
                        ${event.location ? `<div class="day-event-location">📍 ${event.location}</div>` : ''}
                    `;

                    eventEl.addEventListener('click', () => this.openEditModal(event));
                    hourBlock.appendChild(eventEl);
                }
            }
        });

        // Show empty state if no events
        if (this.events.length === 0 && allDayContainer) {
            allDayContainer.innerHTML = '<div class="day-empty-state">No events for this day</div>';
        }
    }

    /**
     * Add event visual element to a calendar cell
     */
    addEventToCell(cell, event) {
        const eventBar = document.createElement('div');
        eventBar.className = 'event-bar';
        eventBar.dataset.eventId = event.id;

        // Color based on event type or custom color
        const color = event.color || this.getEventTypeColor(event.event_type);
        eventBar.style.backgroundColor = color;

        // Event title (truncated if needed)
        const title = document.createElement('span');
        title.className = 'event-bar-title';
        title.textContent = event.title;
        eventBar.appendChild(title);

        // Time if not all-day
        if (!event.all_day) {
            const time = new Date(event.start);
            const timeStr = time.toLocaleTimeString('en-US', {
                hour: 'numeric',
                minute: '2-digit'
            });
            const timeLabel = document.createElement('span');
            timeLabel.className = 'event-bar-time';
            timeLabel.textContent = timeStr;
            eventBar.appendChild(timeLabel);
        }

        // Completed indicator
        if (event.completed) {
            eventBar.classList.add('event-completed');
            const checkmark = document.createElement('span');
            checkmark.textContent = '✓';
            checkmark.className = 'event-checkmark';
            eventBar.appendChild(checkmark);
        }

        // Click to view/edit
        eventBar.addEventListener('click', (e) => {
            e.stopPropagation();
            this.openEditModal(event);
        });

        // Append to appropriate container
        let eventContainer = cell.querySelector('.calendar-cell-events') ||
                            cell.querySelector('.week-day-events');

        if (!eventContainer) {
            eventContainer = this.createEventContainer(cell);
        }

        eventContainer.appendChild(eventBar);
    }

    /**
     * Create event container in cell if it doesn't exist
     */
    createEventContainer(cell) {
        const container = document.createElement('div');

        // Use appropriate class based on view type
        if (cell.classList.contains('week-day-column')) {
            container.className = 'week-day-events';
        } else {
            container.className = 'calendar-cell-events';
        }

        cell.appendChild(container);
        return container;
    }

    /**
     * Get default color for event type
     */
    getEventTypeColor(type) {
        const colors = {
            'task': '#3b82f6',
            'appointment': '#8b5cf6',
            'meeting': '#ec4899',
            'social': '#f59e0b',
            'wellness': '#10b981',
            'work': '#6366f1',
            'personal': '#06b6d4'
        };
        return colors[type] || '#6b7280';
    }

    /**
     * Setup modal open/close listeners
     */
    setupModalListeners() {
        // Close modal buttons
        document.querySelectorAll('.modal-close, .modal-cancel').forEach(btn => {
            btn.addEventListener('click', () => this.closeModal());
        });

        // Close on background click
        document.querySelector('.event-modal')?.addEventListener('click', (e) => {
            if (e.target.classList.contains('event-modal')) {
                this.closeModal();
            }
        });

        // NOTE: Day click handlers are now set up in setupDayClickHandlers()
        // to navigate to day view instead of opening modal
    }

    /**
     * Setup quick add button (opens modal for today's date)
     */
    setupQuickAddButton() {
        const quickAddBtn = document.getElementById('quickAddEventBtn');
        if (quickAddBtn) {
            quickAddBtn.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.openCreateModal(new Date());
            });
        }
    }

    /**
     * Setup day click handlers to navigate to day view
     */
    setupDayClickHandlers() {
        // Get current view
        const urlParams = new URLSearchParams(window.location.search);
        const currentView = urlParams.get('view') || 'month';

        // For month, week, and year views, single click navigates to day view
        if (currentView !== 'day') {
            // Month and week view cells
            document.querySelectorAll('.calendar-cell[data-date]:not(.calendar-cell-empty), .week-day-column[data-date]').forEach(cell => {
                // Add visual indication
                cell.style.cursor = 'pointer';
                cell.title = 'Click to view day details';

                cell.addEventListener('click', (e) => {
                    // Don't navigate if clicking an event (event will open modal)
                    if (e.target.closest('.event-bar')) return;

                    const dateStr = cell.dataset.date;
                    if (dateStr) {
                        window.location.href = `/calendar?view=day&date=${dateStr}`;
                    }
                });
            });

            // Year view cells
            document.querySelectorAll('.year-day-clickable[data-date], .year-day[data-date]').forEach(cell => {
                cell.style.cursor = 'pointer';
                cell.title = 'Click to view day details';

                cell.addEventListener('click', (e) => {
                    e.preventDefault();
                    const dateStr = cell.dataset.date;
                    if (dateStr) {
                        window.location.href = `/calendar?view=day&date=${dateStr}`;
                    }
                });
            });
        }

        // Day view hour blocks - click to create event at specific time
        document.querySelectorAll('.day-hour-content[data-date][data-hour]').forEach(hourBlock => {
            hourBlock.addEventListener('click', (e) => {
                if (e.target.closest('.day-event-in-hour')) return;

                const dateStr = hourBlock.dataset.date;
                const hour = parseInt(hourBlock.dataset.hour);

                if (dateStr && hour !== undefined) {
                    const eventDate = new Date(dateStr);
                    eventDate.setHours(hour, 0, 0, 0);
                    this.openCreateModal(eventDate);
                }
            });
        });

        // Day view quick add button
        const dayQuickAddBtn = document.getElementById('dayQuickAddBtn');
        if (dayQuickAddBtn) {
            dayQuickAddBtn.addEventListener('click', (e) => {
                e.preventDefault();
                const urlParams = new URLSearchParams(window.location.search);
                const dateStr = urlParams.get('date');
                const eventDate = dateStr ? new Date(dateStr) : new Date();
                this.openCreateModal(eventDate);
            });
        }
    }

    /**
     * Open modal to create new event
     */
    openCreateModal(date = new Date()) {
        this.editingEvent = null;
        this.selectedDate = date;

        const modal = document.getElementById('eventModal');
        const form = document.getElementById('eventForm');

        // Reset form
        form.reset();

        // Set date and default time
        document.getElementById('eventDate').value = date.toISOString().split('T')[0];

        // Set default time to current hour or the clicked hour
        const hours = date.getHours();
        const minutes = date.getMinutes();
        document.getElementById('eventTime').value = `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}`;

        // Default values
        document.getElementById('eventDuration').value = '60';
        document.getElementById('eventType').value = 'task';
        document.getElementById('eventAllDay').checked = false;

        // Modal title
        document.getElementById('modalTitle').textContent = 'Create Event';
        document.getElementById('deleteEventBtn').style.display = 'none';

        // Show modal
        modal.classList.add('modal-active');
    }

    /**
     * Open modal to edit existing event
     */
    openEditModal(event) {
        this.editingEvent = event;

        const modal = document.getElementById('eventModal');
        const form = document.getElementById('eventForm');

        // Populate form
        document.getElementById('eventTitle').value = event.title;
        document.getElementById('eventDescription').value = event.description || '';
        document.getElementById('eventLocation').value = event.location || '';

        const startDate = new Date(event.start);
        document.getElementById('eventDate').value = startDate.toISOString().split('T')[0];
        document.getElementById('eventTime').value = startDate.toTimeString().slice(0, 5);

        document.getElementById('eventDuration').value = event.all_day ? '0' : '60';
        document.getElementById('eventType').value = event.event_type;
        document.getElementById('eventAllDay').checked = event.all_day;

        // Modal title
        document.getElementById('modalTitle').textContent = 'Edit Event';
        document.getElementById('deleteEventBtn').style.display = 'inline-block';

        // Show modal
        modal.classList.add('modal-active');
    }

    /**
     * Close modal
     */
    closeModal() {
        const modal = document.getElementById('eventModal');
        modal.classList.remove('modal-active');
        this.selectedDate = null;
        this.editingEvent = null;
    }

    /**
     * Setup form submission
     */
    setupFormSubmit() {
        const form = document.getElementById('eventForm');
        if (!form) return;

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.saveEvent();
        });

        // Delete button
        const deleteBtn = document.getElementById('deleteEventBtn');
        if (deleteBtn) {
            deleteBtn.addEventListener('click', async () => {
                if (confirm('Delete this event?')) {
                    await this.deleteEvent();
                }
            });
        }
    }

    /**
     * Save event (create or update)
     */
    async saveEvent() {
        const form = document.getElementById('eventForm');
        const formData = new FormData(form);

        // Build event data
        const eventData = {
            title: formData.get('title'),
            description: formData.get('description'),
            location: formData.get('location'),
            event_type: formData.get('event_type'),
            all_day: formData.get('all_day') === 'on'
        };

        // Debug logging
        console.log('Saving event with data:', eventData);

        // Build datetime
        const date = formData.get('date');
        const time = formData.get('time') || '00:00';

        if (!date) {
            this.showNotification('Please select a date', 'error');
            return;
        }

        const startDateTime = new Date(`${date}T${time}`);
        eventData.start = startDateTime.toISOString();

        // Calculate end time
        if (!eventData.all_day) {
            const duration = parseInt(formData.get('duration')) || 60;
            const endDateTime = new Date(startDateTime.getTime() + duration * 60000);
            eventData.end = endDateTime.toISOString();
        }

        console.log('Sending to API:', eventData);

        try {
            let response;
            if (this.editingEvent) {
                // Update existing event
                response = await fetch(`/api/events/${this.editingEvent.id}`, {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(eventData)
                });
            } else {
                // Create new event
                response = await fetch('/api/events', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(eventData)
                });
            }

            console.log('API response status:', response.status);

            if (response.ok) {
                const result = await response.json();
                console.log('Event saved successfully:', result);
                this.closeModal();
                await this.loadEvents(); // Reload events
                this.showNotification('Event saved successfully!', 'success');
            } else {
                const error = await response.json();
                console.error('API error:', error);
                this.showNotification(error.error || 'Failed to save event', 'error');
            }
        } catch (error) {
            console.error('Error saving event:', error);
            this.showNotification('Error saving event: ' + error.message, 'error');
        }
    }

    /**
     * Delete event
     */
    async deleteEvent() {
        if (!this.editingEvent) return;

        try {
            const response = await fetch(`/api/events/${this.editingEvent.id}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                this.closeModal();
                await this.loadEvents();
                this.showNotification('Event deleted', 'success');
            } else {
                this.showNotification('Failed to delete event', 'error');
            }
        } catch (error) {
            console.error('Error deleting event:', error);
            this.showNotification('Error deleting event', 'error');
        }
    }

    /**
     * Show notification message
     */
    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.textContent = message;

        document.body.appendChild(notification);

        // Animate in
        setTimeout(() => notification.classList.add('notification-show'), 10);

        // Remove after 3 seconds
        setTimeout(() => {
            notification.classList.remove('notification-show');
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.eventManager = new EventManager();
});
