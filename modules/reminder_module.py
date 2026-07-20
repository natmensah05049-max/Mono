from typing import List, Dict

class ReminderModule:
    """Reminder and scheduling for MONO."""
    def __init__(self):
        self.reminders: List[Dict] = []
    def add(self, text: str, time: str) -> str:
        self.reminders.append({"text": text, "time": time})
        return f"Reminder set: {text} at {time}"
    def list_reminders(self) -> str:
        return f"Reminders: {self.reminders}"
