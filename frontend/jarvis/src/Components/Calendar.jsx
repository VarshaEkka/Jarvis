
import { useEffect, useState } from "react";
import "./Calendar.css";

function Calendar() {
  const today = new Date();

  const [month, setMonth] = useState(today.getMonth());
  const [year, setYear] = useState(today.getFullYear());
  const [selectedDate, setSelectedDate] = useState(
    formatDate(today)
  );

  const [events, setEvents] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [eventTime, setEventTime] = useState("12:00");
  const [reminder, setReminder] = useState("10");
  const [editingId, setEditingId] = useState(null);
  const [error, setError] = useState("");

  function formatDate(date) {
    const y = date.getFullYear();
    const m = String(date.getMonth() + 1).padStart(2, "0");
    const d = String(date.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  async function loadEvents() {
    try {
      const response = await fetch("/api/calendar/events");
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Unable to load events.");
      }

      setEvents(data.events || []);
    } catch (err) {
      setError("Calendar connection unavailable.");
      console.error(err);
    }
  }

  useEffect(() => {
    loadEvents();
  }, []);

  const monthName = new Date(year, month).toLocaleString(
    "en-US",
    { month: "long" }
  );

  const firstDay = new Date(year, month, 1).getDay();
  const offset = (firstDay + 6) % 7;
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const calendarDays = [
    ...Array(offset).fill(null),
    ...Array.from({ length: daysInMonth }, (_, i) => i + 1)
  ];

  function changeMonth(direction) {
    const date = new Date(year, month + direction, 1);
    setMonth(date.getMonth());
    setYear(date.getFullYear());
  }

  function selectDay(day) {
    if (!day) return;

    const date = new Date(year, month, day);
    setSelectedDate(formatDate(date));
    setEditingId(null);
    setTitle("");
    setDescription("");
    setEventTime("12:00");
    setReminder("10");
  }

  function resetForm() {
    setEditingId(null);
    setTitle("");
    setDescription("");
    setEventTime("12:00");
    setReminder("10");
  }

  async function saveEvent(e) {
    e.preventDefault();
    setError("");

    if (!title.trim()) return;

    const payload = {
      title: title.trim(),
      description,
      event_date: selectedDate,
      event_time: eventTime,
      reminder_minutes: Number(reminder)
    };

    try {
      const response = await fetch(
        editingId
          ? `/api/calendar/events/${editingId}`
          : "/api/calendar/events",
        {
          method: editingId ? "PUT" : "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(payload)
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Could not save event.");
      }

      resetForm();
      await loadEvents();
    } catch (err) {
      setError(err.message);
    }
  }

  function editEvent(event) {
    setSelectedDate(event.event_date);
    setTitle(event.title);
    setDescription(event.description || "");
    setEventTime(event.event_time);
    setReminder(String(event.reminder_minutes ?? 10));
    setEditingId(event.id);

    const [y, m] = event.event_date.split("-").map(Number);
    setYear(y);
    setMonth(m - 1);
  }

  async function removeEvent(id) {
    if (!window.confirm("Delete this event?")) return;

    try {
      const response = await fetch(
        `/api/calendar/events/${id}`,
        { method: "DELETE" }
      );

      if (!response.ok) throw new Error("Could not delete event.");

      await loadEvents();

      if (editingId === id) resetForm();
    } catch (err) {
      setError(err.message);
    }
  }

  const selectedEvents = events.filter(
    event => event.event_date === selectedDate
  );

  const eventsForDay = day =>
    events.filter(
      event => event.event_date === formatDate(
        new Date(year, month, day)
      )
    );

  return (
    <section className="calendar-panel">
      <div className="calendar-heading">
        <div>
          <span className="eyebrow">PERSONAL SCHEDULER</span>
          <h2>Mission Calendar</h2>
        </div>
        <span className="live-tag">LOCAL DATABASE</span>
      </div>

      <div className="calendar-navigation">
        <button onClick={() => changeMonth(-1)}>←</button>
        <h3>{monthName} {year}</h3>
        <button onClick={() => changeMonth(1)}>→</button>
      </div>

      <div className="calendar-grid">
        {["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"].map(day => (
          <div className="calendar-weekday" key={day}>{day}</div>
        ))}

        {calendarDays.map((day, index) => {
          const date = day
            ? formatDate(new Date(year, month, day))
            : "";

          return (
            <button
              key={index}
              className={[
                "calendar-day",
                !day ? "empty-day" : "",
                date === selectedDate ? "selected-day" : "",
                date === formatDate(today) ? "today-day" : ""
              ].join(" ")}
              disabled={!day}
              onClick={() => selectDay(day)}
            >
              {day && (
                <>
                  <span>{day}</span>
                  {eventsForDay(day).length > 0 && (
                    <span className="event-indicator" />
                  )}
                </>
              )}
            </button>
          );
        })}
      </div>

      <div className="calendar-details">
        <div className="calendar-events">
          <div className="panel-heading">
            <h3>Scheduled Events</h3>
            <span>{selectedDate}</span>
          </div>

          {selectedEvents.length === 0 ? (
            <p className="calendar-empty">
              No events scheduled for this date.
            </p>
          ) : (
            selectedEvents.map(event => (
              <div className="calendar-event" key={event.id}>
                <div>
                  <strong>{event.title}</strong>
                  <p>{event.event_time} · {event.description}</p>
                </div>

                <div className="event-actions">
                  <button onClick={() => editEvent(event)}>EDIT</button>
                  <button onClick={() => removeEvent(event.id)}>DELETE</button>
                </div>
              </div>
            ))
          )}
        </div>

        <form className="calendar-form" onSubmit={saveEvent}>
          <h3>{editingId ? "Edit Event" : "New Event"}</h3>

          <label>Event title</label>
          <input
            value={title}
            onChange={e => setTitle(e.target.value)}
            placeholder="e.g. Project meeting"
            required
          />

          <label>Description</label>
          <textarea
            value={description}
            onChange={e => setDescription(e.target.value)}
            placeholder="Event details..."
          />

          <label>Date</label>
          <input
            type="date"
            value={selectedDate}
            onChange={e => setSelectedDate(e.target.value)}
            required
          />

          <label>Time</label>
          <input
            type="time"
            value={eventTime}
            onChange={e => setEventTime(e.target.value)}
            required
          />

          <label>Reminder</label>
          <select
            value={reminder}
            onChange={e => setReminder(e.target.value)}
          >
            <option value="0">At event time</option>
            <option value="5">5 minutes before</option>
            <option value="10">10 minutes before</option>
            <option value="15">15 minutes before</option>
            <option value="30">30 minutes before</option>
            <option value="60">1 hour before</option>
            <option value="1440">1 day before</option>
          </select>

          <button type="submit" className="calendar-save">
            {editingId ? "UPDATE EVENT" : "ADD TO CALENDAR"}
          </button>

          {editingId && (
            <button
              type="button"
              className="calendar-cancel"
              onClick={resetForm}
            >
              CANCEL EDIT
            </button>
          )}

          {error && <p className="calendar-error">{error}</p>}
        </form>
      </div>
    </section>
  );
}

export default Calendar;
