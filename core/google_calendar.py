
from pathlib import Path
from datetime import datetime, timedelta

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


ROOT = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = ROOT / "credentials.json"
TOKEN_FILE = ROOT / "token.json"

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events",
    "https://www.googleapis.com/auth/calendar.readonly"
]



def get_calendar_service():
    credentials = None

    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE),
            SCOPES
        )

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE),
            SCOPES
        )

        credentials = flow.run_local_server(
            port=0,
            prompt="consent"
        )

    TOKEN_FILE.write_text(credentials.to_json())

    return build("calendar", "v3", credentials=credentials)


def get_all_calendar_ids():
    service = get_calendar_service()
    calendars = []
    page_token = None

    while True:
        result = service.calendarList().list(
            pageToken=page_token,
            showDeleted=False
        ).execute()

        for calendar in result.get("items", []):
            calendars.append({
                "id": calendar["id"],
                "name": calendar.get("summary", "Calendar")
            })

        page_token = result.get("nextPageToken")
        if not page_token:
            break

    return calendars


def get_events_from_all_calendars(time_min, time_max=None):
    service = get_calendar_service()
    all_events = []

    for calendar in get_all_calendar_ids():
        page_token = None

        while True:
            arguments = {
                "calendarId": calendar["id"],
                "timeMin": time_min,
                "maxResults": 2500,
                "singleEvents": True,
                "orderBy": "startTime",
                "pageToken": page_token
            }

            if time_max:
                arguments["timeMax"] = time_max

            result = service.events().list(**arguments).execute()

            for event in result.get("items", []):
                event["_calendar_id"] = calendar["id"]
                event["_calendar_name"] = calendar["name"]
                all_events.append(event)

            page_token = result.get("nextPageToken")
            if not page_token:
                break

    all_events.sort(
        key=lambda event: (
            event.get("start", {}).get("dateTime")
            or event.get("start", {}).get("date")
            or ""
        )
    )

    return all_events


def get_upcoming_events(max_results=50):
    now = datetime.now().astimezone().isoformat()

    events = get_events_from_all_calendars(now)

    return events[:max_results]


def create_event(title, start_datetime, end_datetime,
                 description="", reminder_minutes=10):

    service = get_calendar_service()

    event = {
        "summary": title,
        "description": description,
        "start": {
            "dateTime": start_datetime
        },
        "end": {
            "dateTime": end_datetime
        },
        "reminders": {
            "useDefault": False,
            "overrides": [
                {
                    "method": "popup",
                    "minutes": int(reminder_minutes)
                }
            ]
        }
    }

    return service.events().insert(
        calendarId="primary",
        body=event
    ).execute()


def update_event(event_id, title=None, description=None,
                 start_datetime=None, end_datetime=None):

    service = get_calendar_service()

    event = service.events().get(
        calendarId="primary",
        eventId=event_id
    ).execute()

    if title is not None:
        event["summary"] = title

    if description is not None:
        event["description"] = description

    if start_datetime and end_datetime:
        event["start"] = {"dateTime": start_datetime}
        event["end"] = {"dateTime": end_datetime}

    return service.events().update(
        calendarId="primary",
        eventId=event_id,
        body=event
    ).execute()



def delete_event(event_id, calendar_id="primary"):
    service = get_calendar_service()

    service.events().delete(
        calendarId=calendar_id,
        eventId=event_id
    ).execute()

    return True



def get_events_for_day(day):
    day_start = datetime.combine(
        day,
        datetime.min.time()
    ).astimezone()

    day_end = day_start + timedelta(days=1)

    return get_events_from_all_calendars(
        day_start.isoformat(),
        day_end.isoformat()
    )


def create_event_from_datetime(title, start_dt, description=""):
    end_dt = start_dt + timedelta(hours=1)

    return create_event(
        title=title,
        start_datetime=start_dt.isoformat(),
        end_datetime=end_dt.isoformat(),
        description=description,
        reminder_minutes=10
    )


def find_events_by_name(search_term):
    now = datetime.now().astimezone().isoformat()

    events = get_events_from_all_calendars(now)
    search_term = search_term.lower()

    return [
        event for event in events
        if search_term in event.get("summary", "").lower()
    ]



def reschedule_event(event_id, new_start_dt, calendar_id="primary"):
    service = get_calendar_service()

    event = service.events().get(
        calendarId=calendar_id,
        eventId=event_id
    ).execute()

    old_start = event.get("start", {})
    old_end = event.get("end", {})

    if "dateTime" not in old_start or "dateTime" not in old_end:
        raise ValueError(
            "All-day events cannot be rescheduled using a time."
        )

    old_start_dt = datetime.fromisoformat(
        old_start["dateTime"].replace("Z", "+00:00")
    )

    old_end_dt = datetime.fromisoformat(
        old_end["dateTime"].replace("Z", "+00:00")
    )

    duration = old_end_dt - old_start_dt
    new_end_dt = new_start_dt + duration

    event["start"] = {
        "dateTime": new_start_dt.isoformat()
    }

    event["end"] = {
        "dateTime": new_end_dt.isoformat()
    }

    return service.events().update(
        calendarId=calendar_id,
        eventId=event_id,
        body=event
    ).execute()
