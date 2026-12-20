
from core.google_calendar import get_upcoming_events

print("Connecting to Google Calendar...")

try:
    events = get_upcoming_events()

    print("\nGoogle Calendar connected successfully!")
    print(f"Upcoming events found: {len(events)}")

    for event in events:
        print("-", event.get("summary", "Untitled event"))

except Exception as error:
    print("\nGoogle Calendar connection failed:")
    print(error)
