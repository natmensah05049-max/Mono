"""
MONO Notifications System
Send system notifications, alerts, and reminders.
Supports Windows toast notifications, email alerts, and sound alerts.
"""

import os
import sys
import time
import threading
from pathlib import Path
from typing import Optional, Dict, List, Callable
from datetime import datetime, timedelta


class NotificationManager:
    """
    Notification system for MONO.

    Features:
    - Windows toast notifications
    - Sound alerts
    - Email alerts
    - Scheduled reminders
    - Critical alerts (override DND)
    - Notification history
    """

    def __init__(self):
        self.notification_history = []
        self.reminders = []
        self.dnd_enabled = False
        self.dnd_until = None
        self._monitor_thread = None
        self._running = False

    # ─── Windows Toast Notifications ─────────────────────────────

    def toast(self, title: str, message: str, 
              icon_path: Optional[str] = None,
              duration: str = "short") -> str:
        """Send Windows toast notification"""
        try:
            from win10toast import ToastNotifier

            toaster = ToastNotifier()
            toaster.show_toast(
                title,
                message,
                icon_path=icon_path,
                duration=5 if duration == "short" else 10,
                threaded=True
            )

            self._log_notification("toast", title, message)
            return f"🔔 Notification sent: {title}"

        except ImportError:
            # Fallback
            try:
                import ctypes
                ctypes.windll.user32.MessageBoxW(0, message, title, 0x40)
                return f"🔔 Alert shown: {title}"
            except:
                return f"📢 {title}: {message}"
        except Exception as e:
            return f"Notification error: {e}"

    def critical_alert(self, title: str, message: str) -> str:
        """Critical alert that overrides DND"""
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, message, f"⚠️ {title}", 0x30 | 0x1000)
            self._log_notification("critical", title, message)
            return f"🚨 Critical alert: {title}"
        except:
            return self.toast(title, message, duration="long")

    # ─── Sound Alerts ──────────────────────────────────────────

    def play_sound(self, sound_type: str = "notification") -> str:
        """Play a system sound"""
        sounds = {
            "notification": "SystemAsterisk",
            "error": "SystemHand",
            "warning": "SystemExclamation",
            "info": "SystemQuestion"
        }

        try:
            import winsound
            winsound.MessageBeep()
            return "🔊 Sound played"
        except:
            try:
                import winsound
                winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS)
                return "🔊 Sound played"
            except:
                return "Sound not available"

    def speak_alert(self, message: str) -> str:
        """Speak an alert message"""
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(message)
            engine.runAndWait()
            return f"🔊 Spoke: {message}"
        except:
            return "TTS not available"

    # ─── Email Alerts ────────────────────────────────────────

    def email_alert(self, to: str, subject: str, message: str) -> str:
        """Send email alert"""
        try:
            from modules.integrations.email_manager import EmailManager
            email = EmailManager()
            return email.send_email(to, subject, message)
        except Exception as e:
            return f"Email alert failed: {e}"

    # ─── Reminders ─────────────────────────────────────────────

    def set_reminder(self, message: str, remind_time: str,
                     repeat: Optional[str] = None) -> str:
        """
        Set a reminder.

        Args:
            message: Reminder text
            remind_time: ISO datetime string or relative time (e.g., "10 minutes")
            repeat: "daily", "weekly", "monthly" or None
        """
        # Parse time
        dt = self._parse_time(remind_time)

        reminder = {
            'id': len(self.reminders),
            'message': message,
            'time': dt.isoformat(),
            'repeat': repeat,
            'triggered': False
        }

        self.reminders.append(reminder)

        # Start monitor if not running
        if not self._running:
            self._start_monitor()

        return f"⏰ Reminder set for {dt.strftime('%Y-%m-%d %H:%M')}: {message}"

    def _parse_time(self, time_str: str) -> datetime:
        """Parse various time formats"""
        time_str = time_str.lower().strip()
        now = datetime.now()

        # Try ISO format first
        try:
            return datetime.fromisoformat(time_str)
        except:
            pass

        # Relative times
        import re

        # Minutes
        match = re.match(r'(\d+)\s*minute', time_str)
        if match:
            return now + timedelta(minutes=int(match.group(1)))

        # Hours
        match = re.match(r'(\d+)\s*hour', time_str)
        if match:
            return now + timedelta(hours=int(match.group(1)))

        # Days
        match = re.match(r'(\d+)\s*day', time_str)
        if match:
            return now + timedelta(days=int(match.group(1)))

        # Specific times today
        match = re.match(r'(\d{1,2}):?(\d{2})?\s*(am|pm)?', time_str)
        if match:
            hour = int(match.group(1))
            minute = int(match.group(2)) if match.group(2) else 0
            period = match.group(3)

            if period == 'pm' and hour != 12:
                hour += 12
            elif period == 'am' and hour == 12:
                hour = 0

            result = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if result < now:
                result += timedelta(days=1)
            return result

        # Default: 5 minutes
        return now + timedelta(minutes=5)

    def _start_monitor(self):
        """Start reminder monitoring thread"""
        self._running = True
        self._monitor_thread = threading.Thread(target=self._monitor_reminders, daemon=True)
        self._monitor_thread.start()

    def _monitor_reminders(self):
        """Background thread to check and trigger reminders"""
        while self._running:
            now = datetime.now()

            for reminder in self.reminders:
                if reminder['triggered']:
                    continue

                remind_time = datetime.fromisoformat(reminder['time'])

                if now >= remind_time:
                    self._trigger_reminder(reminder)

            time.sleep(30)  # Check every 30 seconds

    def _trigger_reminder(self, reminder: Dict):
        """Trigger a reminder"""
        if self.dnd_enabled:
            if self.dnd_until and datetime.now() < self.dnd_until:
                return
            self.dnd_enabled = False

        message = reminder['message']

        # Send notification
        self.toast("⏰ Reminder", message, duration="long")
        self.play_sound()

        # Mark as triggered
        reminder['triggered'] = True

        # Handle repeat
        if reminder['repeat']:
            if reminder['repeat'] == 'daily':
                new_time = datetime.fromisoformat(reminder['time']) + timedelta(days=1)
            elif reminder['repeat'] == 'weekly':
                new_time = datetime.fromisoformat(reminder['time']) + timedelta(weeks=1)
            elif reminder['repeat'] == 'monthly':
                new_time = datetime.fromisoformat(reminder['time']) + timedelta(days=30)
            else:
                return

            self.set_reminder(message, new_time.isoformat(), reminder['repeat'])

    def list_reminders(self) -> str:
        """List all active reminders"""
        active = [r for r in self.reminders if not r['triggered']]

        if not active:
            return "No active reminders."

        output = ["⏰ Active Reminders:"]
        for r in active:
            dt = datetime.fromisoformat(r['time'])
            output.append(f"  [{dt.strftime('%Y-%m-%d %H:%M')}] {r['message']}")

        return "\n".join(output)

    def cancel_reminder(self, reminder_id: int) -> str:
        """Cancel a reminder"""
        for r in self.reminders:
            if r['id'] == reminder_id:
                r['triggered'] = True
                return f"Reminder #{reminder_id} cancelled."
        return "Reminder not found."

    # ─── Do Not Disturb ────────────────────────────────────────

    def enable_dnd(self, duration_minutes: Optional[int] = None) -> str:
        """Enable Do Not Disturb"""
        self.dnd_enabled = True

        if duration_minutes:
            self.dnd_until = datetime.now() + timedelta(minutes=duration_minutes)
            return f"🔕 DND enabled for {duration_minutes} minutes"

        return "🔕 DND enabled indefinitely"

    def disable_dnd(self) -> str:
        """Disable Do Not Disturb"""
        self.dnd_enabled = False
        self.dnd_until = None
        return "🔔 DND disabled"

    # ─── Notification History ──────────────────────────────────

    def _log_notification(self, type_: str, title: str, message: str):
        """Log a notification"""
        self.notification_history.append({
            'timestamp': datetime.now().isoformat(),
            'type': type_,
            'title': title,
            'message': message
        })

        # Keep last 100
        self.notification_history = self.notification_history[-100:]

    def get_history(self, limit: int = 20) -> str:
        """Get notification history"""
        if not self.notification_history:
            return "No notifications yet."

        output = ["📋 Notification History:"]
        for n in self.notification_history[-limit:]:
            dt = datetime.fromisoformat(n['timestamp'])
            output.append(f"  [{dt.strftime('%H:%M')}] {n['title']}: {n['message'][:50]}")

        return "\n".join(output)

    # ─── Smart Alerts ──────────────────────────────────────────

    def smart_alert(self, condition: str, threshold: float,
                    check_func: Callable[[], float],
                    message: str) -> str:
        """
        Set up a smart alert that monitors a condition.

        Example:
            smart_alert("cpu", 90, get_cpu_percent, "CPU is overheating!")
        """
        def monitor():
            while self._running:
                try:
                    value = check_func()

                    if condition == "above" and value > threshold:
                        self.critical_alert("System Alert", f"{message} (Current: {value:.1f})")
                    elif condition == "below" and value < threshold:
                        self.critical_alert("System Alert", f"{message} (Current: {value:.1f})")

                except Exception:
                    pass

                time.sleep(60)  # Check every minute

        thread = threading.Thread(target=monitor, daemon=True)
        thread.start()

        return f"🔔 Smart alert set: {condition} {threshold}"

    def stop(self):
        """Stop notification monitoring"""
        self._running = False
