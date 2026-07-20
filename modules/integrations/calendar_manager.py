"""
MONO Calendar Integration
Manage events, reminders, and schedule.
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict


class CalendarManager:
    """Calendar and scheduling for MONO"""

    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            data_path = Path(__file__).parent.parent.parent / "config" / "calendar.json"

        self.data_path = Path(data_path)
        self.events = self._load_events()

    def _load_events(self) -> List[Dict]:
        if self.data_path.exists():
            with open(self.data_path, 'r') as f:
                return json.load(f)
        return []

    def _save_events(self):
        with open(self.data_path, 'w') as f:
            json.dump(self.events, f, indent=2)

    def add_event(self, title: str, date_time: str, duration_minutes: int = 60,
                  description: str = "", location: str = "", 
                  reminder_minutes: int = 15) -> str:
        """Add a new event"""
        event = {
            'id': len(self.events) + 1,
            'title': title,
            'datetime': date_time,
            'duration': duration_minutes,
            'description': description,
            'location': location,
            'reminder': reminder_minutes,
            'created': datetime.now().isoformat()
        }

        self.events.append(event)
        self._save_events()

        return f"📅 Event added: '{title}' on {date_time}"

    def list_events(self, days: int = 7) -> str:
        """List upcoming events"""
        now = datetime.now()
        cutoff = now + timedelta(days=days)

        upcoming = []
        for event in self.events:
            try:
                event_dt = datetime.fromisoformat(event['datetime'].replace('Z', '+00:00'))
                if now <= event_dt <= cutoff:
                    upcoming.append((event_dt, event))
            except:
                continue

        upcoming.sort(key=lambda x: x[0])

        if not upcoming:
            return f"📅 No events in the next {days} days."

        output = [f"📅 Upcoming Events (next {days} days):\n"]
        for dt, event in upcoming:
            output.append(f"  🗓️  {dt.strftime('%a %b %d, %I:%M %p')}: {event['title']}")
            if event['location']:
                output.append(f"     📍 {event['location']}")
            if event['description']:
                output.append(f"     📝 {event['description']}")
            output.append("")

        return "\n".join(output)

    def delete_event(self, event_id: int) -> str:
        """Delete an event"""
        self.events = [e for e in self.events if e['id'] != event_id]
        self._save_events()
        return f"Event #{event_id} deleted."

    def today(self) -> str:
        """Show today's schedule"""
        return self.list_events(days=1)

    def tomorrow(self) -> str:
        """Show tomorrow's schedule"""
        now = datetime.now()
        tomorrow_start = now + timedelta(days=1)
        tomorrow_start = tomorrow_start.replace(hour=0, minute=0, second=0)
        tomorrow_end = tomorrow_start + timedelta(days=1)

        events_tomorrow = []
        for event in self.events:
            try:
                event_dt = datetime.fromisoformat(event['datetime'].replace('Z', '+00:00'))
                if tomorrow_start <= event_dt < tomorrow_end:
                    events_tomorrow.append((event_dt, event))
            except:
                continue

        if not events_tomorrow:
            return "📅 Nothing scheduled for tomorrow."

        output = ["📅 Tomorrow's Schedule:\n"]
        for dt, event in sorted(events_tomorrow, key=lambda x: x[0]):
            output.append(f"  {dt.strftime('%I:%M %p')}: {event['title']}")

        return "\n".join(output)
