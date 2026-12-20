
import datetime
import os
import subprocess
import webbrowser
import random

from core.brain import ask_ai
from core.google_calendar import (
    get_events_for_day,
    get_upcoming_events,
    create_event_from_datetime,
    find_events_by_name,
    update_event,
    delete_event,
    reschedule_event
)

import re
from dateparser.search import search_dates
from core.google_calendar import create_event_from_datetime


def format_calendar_events(events, heading):
    if not events:
        return f"You have no events {heading}."

    lines = []

    for event in events:
        title = event.get("summary", "Untitled event")
        start = event.get("start", {})

        start_value = start.get("dateTime", start.get("date", ""))

        if "T" in start_value:
            start_dt = datetime.datetime.fromisoformat(
                start_value.replace("Z", "+00:00")
            )

            if start_dt.tzinfo is not None:
                start_dt = start_dt.astimezone()

            event_time = start_dt.strftime("%I:%M %p")
        else:
            event_time = "All day"

        lines.append(f"{title} at {event_time}")

    return heading + ": " + "; ".join(lines)



def create_calendar_event_from_command(command):
    settings = {
        "PREFER_DATES_FROM": "future",
        "TIMEZONE": "Asia/Kolkata",
        "RETURN_AS_TIMEZONE_AWARE": True
    }

    results = search_dates(command, settings=settings)

    if not results:
        return "I couldn't identify the date and time. Please try again."

    date_text, start_dt = results[0]

    title = command.replace(date_text, "").strip()

    for phrase in [
        "jarvis",
        "please",
        "schedule",
        "add",
        "create",
        "book",
        "remind me to",
        "remind me",
        "a",
        "an"
    ]:
        title = re.sub(
            r"\b" + re.escape(phrase) + r"\b",
            "",
            title,
            flags=re.IGNORECASE
        )

    title = re.sub(r"\s+", " ", title).strip(" ,.!")

    if not title:
        return "What should I call this event?"

    event = create_event_from_datetime(title, start_dt)

    return (
        f"Done. I've added {title} to your Google Calendar "
        f"for {start_dt.strftime('%A, %d %B at %I:%M %p')}."
    )


pending_calendar_action = None

def process_command(command):
    command = command.lower().strip()
    
    
    global pending_calendar_action

    # Handle confirmation of pending calendar actions
    if pending_calendar_action is not None:

        if command in ["yes", "yes jarvis", "confirm", "do it"]:
            action = pending_calendar_action
            pending_calendar_action = None

            if action["type"] == "delete":
                delete_event(
                action["event_id"],
                action["calendar_id"]
                )
                return f"Done. I've deleted {action['title']} from your Google Calendar."

            elif action["type"] == "reschedule":
                reschedule_event(
                    action["event_id"],
                    action["new_start"],
                    action["calendar_id"]
                )
                return (
                    f"Done. I've rescheduled {action['title']} "
                    f"to {action['new_start'].strftime('%A, %d %B at %I:%M %p')}."
                )

        elif command in ["no", "no jarvis", "cancel", "don't"]:
            pending_calendar_action = None
            return "Understood. I won't make any changes."

        else:
            return "Please say yes to confirm or no to cancel."

    
    # Detect event rescheduling requests
    reschedule_phrases = (
        "reschedule ",
        "move ",
        "change "
    )

    if command.startswith(reschedule_phrases):

        settings = {
            "PREFER_DATES_FROM": "future",
            "TIMEZONE": "Asia/Kolkata",
            "RETURN_AS_TIMEZONE_AWARE": True
        }

        results = search_dates(command, settings=settings)

        if not results:
            return "I couldn't identify the new date or time."

        date_text, new_start = results[0]

        title = command.replace(date_text, "").strip()

        for phrase in [
            "reschedule",
            "move",
            "change",
            "my",
            "the",
            "event",
            "meeting",
            "appointment",
            "to",
            "at"
        ]:
            title = re.sub(
                r"\b" + re.escape(phrase) + r"\b",
                "",
                title,
                flags=re.IGNORECASE
            )

        title = re.sub(r"\s+", " ", title).strip(" ,.!")

        if not title:
            return "Which event would you like me to reschedule?"

        matches = find_events_by_name(title)

        if not matches:
            return f"I couldn't find an upcoming event matching {title}."

        if len(matches) > 1:
            return "I found multiple matching events. Please give me a more specific event name."

        event = matches[0]

        pending_calendar_action = {
            "type": "reschedule",
            "event_id": event["id"],
            "calendar_id": event["_calendar_id"],
            "title": event.get("summary", "Untitled event"),
            "new_start": new_start
        }

        return (
            f"I found {event.get('summary', 'your event')}. "
            f"Should I move it to "
            f"{new_start.strftime('%A, %d %B at %I:%M %p')}? "
            "Please say yes or no."
        )
        
    # Detect event deletion requests
    delete_phrases = ("delete ", "cancel ", "remove ")

    if command.startswith(delete_phrases):
        title = command.split(" ", 1)[1]

        for prefix in ["my ", "the ", "event "]:
            if title.startswith(prefix):
                title = title[len(prefix):]

        matches = find_events_by_name(title)

        if not matches:
            return f"I couldn't find an upcoming event called {title}."

        if len(matches) > 1:
            names = ", ".join(
                event.get("summary", "Untitled event")
                for event in matches
            )
            return f"I found multiple matching events: {names}. Please be more specific."

        event = matches[0]

        pending_calendar_action = {
            "type": "delete",
            "event_id": event["id"],
            "calendar_id": event["_calendar_id"],
            "title": event.get("summary", "Untitled event")
        }

        return f"I found {pending_calendar_action['title']}. Should I delete it? Please say yes or no."

    
    creation_phrases = (
        "schedule ",
        "create ",
        "add ",
        "book ",
        "remind me to "
    )

    if command.startswith(creation_phrases):
        return create_calendar_event_from_command(command)

    # Google Calendar: today's schedule
    calendar_words = [
        "schedule", "calendar", "appointment",
        "appointments", "events", "meetings", "meeting"
    ]

    asks_about_schedule = (
        any(word in command for word in calendar_words)
        or "what do i have" in command
        or "what have i got" in command
    )

    if asks_about_schedule and "today" in command:
        today = datetime.date.today()
        events = get_events_for_day(today)
        return format_calendar_events(events, "Your schedule for today")

    elif asks_about_schedule and "tomorrow" in command:
        tomorrow = datetime.date.today() + datetime.timedelta(days=1)
        events = get_events_for_day(tomorrow)
        return format_calendar_events(events, "Your schedule for tomorrow")

    elif asks_about_schedule and any(
        word in command for word in ["upcoming", "next", "coming"]
    ):
        events = get_upcoming_events()
        return format_calendar_events(events, "Your upcoming events")

    elif any(word in command for word in ["hello", "hi jarvis", "hey jarvis"]):
        responses = [
            "At your service.",
            "Good to hear from you.",
            "Online and ready."
        ]
        return random.choice(responses)

    elif "time" in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        return "The current time is " + current_time + "."

    elif any(word in command for word in ["date", "today", "day"]):
        today = datetime.datetime.now().strftime("%A, %d %B %Y")
        return "Today is " + today + "."

    elif any(word in command for word in ["your name", "who are you"]):
        return "I am JARVIS, your personal artificial intelligence assistant. Just a little more sophisticated than your average computer."

    elif "how are you" in command:
        return "All systems are functioning normally. Thank you for asking."

    elif "thank you" in command or "thanks" in command:
        return "Always a pleasure."

    elif "open chrome" in command or "open google chrome" in command:
        os.startfile("chrome")
        return "Right away. Opening Google Chrome."

    elif "open youtube" in command:
        webbrowser.open("https://www.youtube.com")
        return "Opening YouTube."

    elif "open google" in command:
        webbrowser.open("https://www.google.com")
        return "Google is at your service."

    elif "open notepad" in command:
        subprocess.Popen(["notepad.exe"])
        return "Opening Notepad."

    elif "open calculator" in command:
        subprocess.Popen(["calc.exe"])
        return "Calculator is ready."

    elif "goodbye" in command or "shut down" in command:
        return "Until next time. JARVIS standing by."

    else:
        return ask_ai(command)
