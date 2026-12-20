
from datetime import datetime, timedelta
from core.google_calendar import (
    get_all_calendar_ids,
    get_events_from_all_calendars
)

calendars = get_all_calendar_ids()

now = datetime.now().astimezone()
end = now + timedelta(days=90)

events = get_events_from_all_calendars(
    now.isoformat(),
    end.isoformat()
)

print("\nJARVIS EVENT RETRIEVAL TEST")
print("=" * 50)

for calendar in calendars:
    calendar_events = [
        event for event in events
        if event.get("_calendar_id") == calendar["id"]
    ]

    print(f"\n{calendar['name']}: {len(calendar_events)} events")

    for event in calendar_events:
        start = event.get("start", {})
        event_date = start.get(
            "dateTime",
            start.get("date", "Unknown")
        )

        print(f"  {event.get('summary', 'Untitled')} | {event_date}")

print("\nTOTAL EVENTS FOUND:", len(events))
