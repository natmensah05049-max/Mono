#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════╗
║  ███╗   ███╗ ██████╗ ███╗   ██╗ ██████╗                         ║
║  ████╗ ████║██╔═══██╗████╗  ██║██╔═══██╗                        ║
║  ██╔████╔██║██║   ██║██╔██╗ ██║██║   ██║                        ║
║  ██║╚██╔╝██║██║   ██║██║╚██╗██║██║   ██║                        ║
║  ██║ ╚═╝ ██║╚██████╔╝██║ ╚████║╚██████╔╝                        ║
║  ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═══╝ ╚═════╝                         ║
║                                                                   ║
║  M.O.N.O - Modular Operational Neural Orchestrator               ║
║  Your Ultimate Personal AI Assistant                              ║
║  Version 3.1.0 | Windows Compatible | Phi-3 Mini Powered        ║
╚═══════════════════════════════════════════════════════════════════╝
"""

import sys
import os
import threading
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.mono_brain import MonoBrain
from core.voice_engine import VoiceEngine
from core.memory_engine import MemoryEngine
from core.file_manager import FileManager
from core.search_engine import SearchEngine
from core.personality_engine import PersonalityEngine
from core.intent_parser import IntentParser

# AI Models - Ollama/Phi-3 Mini is PRIMARY
from core.ai_models.ollama_client import OllamaClient
from core.ai_models.openai_client import OpenAIClient
from core.ai_models.anthropic_client import AnthropicClient
from core.ai_models.google_client import GoogleClient

# Integrations
from modules.integrations.email_manager import EmailManager
from modules.integrations.calendar_manager import CalendarManager
from modules.integrations.spotify_controller import SpotifyController
from modules.integrations.screen_capture import ScreenCapture

# Home Automation
from modules.home_automation import HomeAutomation

# NEW: WhatsApp
from modules.whatsapp.whatsapp_manager import WhatsAppManager

# NEW: YouTube
from modules.youtube.youtube_controller import YouTubeController

# NEW: Face Recognition
from modules.face_recognition.face_system import FaceRecognitionSystem

# NEW: Notifications
from modules.notifications.notification_manager import NotificationManager

# Standard modules
from modules.app_launcher import AppLauncher
from modules.calculator import Calculator
from modules.code_assistant import CodeAssistant
from modules.weather_module import WeatherModule
from modules.news_module import NewsModule
from modules.reminder_module import ReminderModule

from gui.main_window import MonoGUI


class MonoAssistant:
    """MONO - Your Ultimate Personal AI Assistant v3.1 (Phi-3 Mini Powered)"""

    def __init__(self):
        self.name = "MONO"
        self.version = "3.1.0"
        self.running = False
        self.listening = False
        # DEFAULT: Phi-3 Mini via Ollama (free, local, private)
        self.ai_mode = "phi3"
        self.phi3_model = "phi3:mini"

        print(f"\n{'='*60}")
        print(f"  Initializing {self.name} v{self.version}...")
        print(f"  🧠 Primary AI: Microsoft Phi-3 Mini (Local)")
        print(f"  💰 Cost: FREE | 🔒 Privacy: 100% Local")
        print(f"{'='*60}\n")

        self._init_modules()
        self._load_user_profile()

        # Check Phi-3 Mini status
        if self.ai_ollama.available:
            models = self.ai_ollama.list_models()
            if self.phi3_model in models:
                print(f"\n✅ {self.name} is online with Phi-3 Mini!")
                self.speak(f"Hello, I am {self.name}. I'm powered by Phi-3 Mini and ready to assist you privately.")
            else:
                print(f"\n⚠️  Phi-3 Mini not found. Run: ollama pull {self.phi3_model}")
                print(f"   MONO will use fallback AI or local brain.")
                self.speak(f"Hello, I am {self.name}. Please install Phi-3 Mini for full AI capabilities.")
        else:
            print(f"\n⚠️  Ollama not running. Phi-3 Mini unavailable.")
            self.speak(f"Hello, I am {self.name}. I'm running in basic mode. Install Ollama for AI features.")

    def _init_modules(self):
        """Initialize all modules with Phi-3 Mini as primary"""
        # Core
        print("  🧠 Loading neural core...")
        self.brain = MonoBrain()
        print("  🎙️  Initializing voice engine...")
        self.voice = VoiceEngine()
        print("  💾 Loading memory database...")
        self.memory = MemoryEngine()
        print("  📁 Mounting file system...")
        self.files = FileManager()
        print("  🔍 Calibrating search capabilities...")
        self.search = SearchEngine()
        print("  🎭 Loading personality matrix...")
        self.personality = PersonalityEngine()
        print("  🎯 Training intent parser...")
        self.intent = IntentParser()

        # AI Models - Phi-3 Mini PRIMARY
        print("  🧠 Loading Phi-3 Mini (Primary AI)...")
        self.ai_ollama = OllamaClient(model=self.phi3_model)

        # Fallback AI models (optional)
        print("  🤖 Loading fallback AI connections...")
        self.ai_openai = OpenAIClient()
        self.ai_claude = AnthropicClient()
        self.ai_gemini = GoogleClient()

        # Integrations
        print("  📧 Loading email client...")
        self.email = EmailManager()
        print("  📅 Loading calendar...")
        self.calendar = CalendarManager()
        print("  🎵 Loading Spotify controller...")
        self.spotify = SpotifyController()
        print("  📸 Loading screen capture...")
        self.screen = ScreenCapture()
        print("  🏠 Loading home automation...")
        self.home = HomeAutomation()

        # NEW MODULES
        print("  📱 Loading WhatsApp client...")
        self.whatsapp = WhatsAppManager()
        print("  📺 Loading YouTube controller...")
        self.youtube = YouTubeController()
        print("  👤 Loading face recognition...")
        self.face = FaceRecognitionSystem()
        print("  🔔 Loading notification system...")
        self.notifications = NotificationManager()

    def _load_user_profile(self):
        self.user = self.memory.get_user_profile()
        if self.user.get("name"):
            print(f"  👤 Welcome back, {self.user['name']}!")
        else:
            print("  👤 New user detected. I'll learn about you over time.")

    def speak(self, text):
        print(f"  🤖 MONO: {text}")
        self.voice.speak(text)

    def listen(self):
        print("\n  🎤 Listening...")
        self.listening = True
        command = self.voice.listen()
        self.listening = False
        if command:
            print(f"  🗣️  You said: '{command}'")
        return command

    def process(self, command):
        if not command:
            return

        intent_data = self.intent.parse(command)
        intent = intent_data.get("intent")
        entities = intent_data.get("entities", {})

        self._extract_personal_info(command, intent_data)

        response = self._route_intent(intent, entities, command)
        response = self.personality.format_response(response, intent)

        self.memory.store_interaction(command, response, intent)

        return response

    def _extract_personal_info(self, command, intent_data):
        if "my name is" in command.lower():
            name = command.lower().split("my name is")[-1].strip().strip(".")
            self.memory.update_user_profile("name", name.title())
            self.user["name"] = name.title()
        self.memory.extract_facts(command)

    def _route_intent(self, intent, entities, original_command):
        cmd_lower = original_command.lower()

        # AI Model Commands
        if any(kw in cmd_lower for kw in ["ask gpt", "ask claude", "ask gemini"]):
            return self._ai_chat_external(original_command)
        if "ask phi3" in cmd_lower or "ask phi" in cmd_lower or "ask mono" in cmd_lower:
            return self._ai_chat_phi3(original_command.replace("ask phi3", "").replace("ask phi", "").replace("ask mono", "").strip())
        if "switch ai" in cmd_lower or "use model" in cmd_lower:
            return self._switch_ai_model(original_command)
        if "phi3 status" in cmd_lower or "ai status" in cmd_lower:
            return self._get_ai_status()
        if "pull phi3" in cmd_lower or "download phi3" in cmd_lower:
            return self.ai_ollama.pull_model()

        # WhatsApp Commands
        if any(kw in cmd_lower for kw in ["whatsapp", "send whatsapp", "message on whatsapp"]):
            return self._handle_whatsapp(original_command)
        if "read whatsapp" in cmd_lower or "whatsapp messages" in cmd_lower:
            contact = original_command.replace("read whatsapp", "").replace("whatsapp messages from", "").strip()
            return self.whatsapp.read_messages(contact or "")
        if "whatsapp unread" in cmd_lower:
            return self.whatsapp.get_unread_chats()
        if "enable auto reply" in cmd_lower:
            return self.whatsapp.enable_auto_reply()
        if "disable auto reply" in cmd_lower:
            return self.whatsapp.disable_auto_reply()
        if "add whatsapp contact" in cmd_lower:
            return self._add_whatsapp_contact(original_command)

        # YouTube Commands
        if any(kw in cmd_lower for kw in ["youtube", "search youtube", "play on youtube"]):
            return self._handle_youtube(original_command)
        if any(kw in cmd_lower for kw in ["pause video", "stop video", "next video", "previous video"]):
            return self._youtube_control(original_command)
        if "download video" in cmd_lower or "download youtube" in cmd_lower:
            return self._youtube_download(original_command)
        if "youtube trending" in cmd_lower:
            return self.youtube.get_trending()

        # Face Recognition Commands
        if any(kw in cmd_lower for kw in ["register face", "add face", "teach face"]):
            name = original_command.replace("register face", "").replace("add face", "").replace("teach face", "").strip()
            return self.face.add_face(name or "Unknown")
        if any(kw in cmd_lower for kw in ["recognize face", "who is this", "identify face"]):
            return self.face.recognize_single()
        if "start face recognition" in cmd_lower or "face detection" in cmd_lower:
            return self.face.start_recognition()
        if "start security" in cmd_lower or "security monitor" in cmd_lower:
            return self.face.start_security_monitor()
        if "list faces" in cmd_lower or "known faces" in cmd_lower:
            return self.face.list_faces()
        if "detect emotion" in cmd_lower or "how do i look" in cmd_lower:
            return self.face.detect_emotion()
        if "tag photos" in cmd_lower:
            import re
            paths = re.findall(r'[A-Z]:\\[^\s]+|~\/[^\s]+', original_command)
            path = paths[0] if paths else str(Path.home() / "Pictures")
            return self.face.tag_photos(path)

        # Notification Commands
        if "set reminder" in cmd_lower or "remind me" in cmd_lower:
            return self._set_notification_reminder(original_command)
        if "enable dnd" in cmd_lower or "do not disturb" in cmd_lower:
            return self.notifications.enable_dnd()
        if "disable dnd" in cmd_lower:
            return self.notifications.disable_dnd()
        if "notification history" in cmd_lower:
            return self.notifications.get_history()

        # Home Automation
        if any(kw in cmd_lower for kw in ["turn on light", "turn off light", "dim light", "light color"]):
            return self._control_lights(original_command)
        if "scene" in cmd_lower:
            return self._control_scene(original_command)
        if "list lights" in cmd_lower:
            return self.home.list_lights()

        # Email Commands
        if any(kw in cmd_lower for kw in ["send email", "email to", "mail to"]):
            return self._handle_email(original_command)
        if any(kw in cmd_lower for kw in ["check email", "read email", "inbox", "new emails"]):
            return self.email.read_inbox(unread_only="unread" in cmd_lower)
        if "search email" in cmd_lower:
            query = entities.get("query", original_command.replace("search email", "").strip())
            return self.email.search_emails(query)

        # Calendar Commands
        if any(kw in cmd_lower for kw in ["add event", "schedule", "create event"]):
            return self._add_calendar_event(original_command)
        if any(kw in cmd_lower for kw in ["my schedule", "my calendar", "what's today", "what do i have"]):
            return self.calendar.today()
        if "tomorrow" in cmd_lower:
            return self.calendar.tomorrow()

        # Spotify Commands
        if any(kw in cmd_lower for kw in ["play music", "play song", "play "]) and "youtube" not in cmd_lower:
            query = original_command.lower().replace("play", "").replace("music", "").replace("song", "").strip()
            if query:
                return self.spotify.play(query)
            return self.spotify.play()
        if any(kw in cmd_lower for kw in ["pause music", "stop music"]):
            return self.spotify.pause()
        if "next song" in cmd_lower or "skip song" in cmd_lower:
            return self.spotify.next_track()
        if "previous song" in cmd_lower or "last song" in cmd_lower:
            return self.spotify.previous_track()
        if any(kw in cmd_lower for kw in ["now playing", "what's playing", "current song"]):
            return self.spotify.now_playing()
        if "volume" in cmd_lower:
            import re
            numbers = re.findall(r'\d+', original_command)
            if numbers:
                return self.spotify.volume(int(numbers[0]))

        # Screen Capture
        if any(kw in cmd_lower for kw in ["take screenshot", "capture screen", "screenshot"]):
            return self.screen.screenshot()
        if "analyze screen" in cmd_lower or "what's on my screen" in cmd_lower:
            return self.screen.analyze_screen()
        if "record screen" in cmd_lower:
            import re
            numbers = re.findall(r'\d+', original_command)
            duration = int(numbers[0]) if numbers else 10
            return self.screen.record_screen(duration=duration)

        # System Control
        if intent == "system_status":
            return self._get_system_status()
        elif intent == "open_app":
            return AppLauncher().open_app(entities.get("app", ""))
        elif intent == "close_app":
            return AppLauncher().close_app(entities.get("app", ""))

        # File Operations
        elif intent == "find_file":
            return self.files.search(entities.get("query", original_command))
        elif intent == "read_file":
            return self.files.read(entities.get("filepath", ""))

        # Web Search
        elif intent == "web_search":
            return self.search.deep_search(entities.get("query", original_command))
        elif intent == "weather":
            return WeatherModule().get_weather(entities.get("location", ""))
        elif intent == "news":
            return NewsModule().get_news(entities.get("topic", ""))

        # Personal
        elif intent == "greeting":
            return self._handle_greeting()
        elif intent == "farewell":
            return self._handle_farewell()
        elif intent == "about_me":
            return self._get_user_profile()
        elif intent == "memory_query":
            return self._query_memory(entities.get("query", ""))

        # Code & Calculator
        elif intent == "code_help":
            return CodeAssistant().help(original_command)
        elif intent == "calculate":
            return Calculator().evaluate(entities.get("expression", original_command))

        # Time/Date
        elif intent == "time_query":
            from datetime import datetime
            return f"The current time is {datetime.now().strftime('%I:%M %p')}"
        elif intent == "date_query":
            from datetime import datetime
            return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}"

        # Fallback to Phi-3 Mini
        else:
            return self._ai_chat_phi3(original_command)

    # ─── Phi-3 Mini AI Handlers ────────────────────────────────

    def _ai_chat_phi3(self, message: str) -> str:
        """Chat with Phi-3 Mini (Primary AI)"""
        system_prompt = f"""You are MONO, a personal AI assistant powered by Phi-3 Mini. 
You know the user's name is {self.user.get('name', 'the user')}. 
Be helpful, concise, and accurate. You have access to the user's PC, files, and smart home devices."""

        if self.ai_ollama.available:
            return self.ai_ollama.chat(message, system_prompt=system_prompt)

        # Fallback chain
        if self.ai_openai.client:
            return self.ai_openai.chat(message, system_prompt=system_prompt)
        elif self.ai_claude.client:
            return self.ai_claude.chat(message, system_prompt=system_prompt)
        else:
            return self.brain.think(message)

    def _ai_chat_external(self, message: str) -> str:
        """Use external AI models (GPT-4, Claude, Gemini)"""
        system_prompt = f"You are MONO, a personal AI assistant. User's name is {self.user.get('name', 'the user')}."

        if "gpt" in message.lower() or "openai" in message.lower():
            query = message.replace("ask gpt", "").replace("ask openai", "").strip()
            return self.ai_openai.chat(query, system_prompt=system_prompt)
        elif "claude" in message.lower() or "anthropic" in message.lower():
            query = message.replace("ask claude", "").replace("ask anthropic", "").strip()
            return self.ai_claude.chat(query, system_prompt=system_prompt)
        elif "gemini" in message.lower() or "google" in message.lower():
            query = message.replace("ask gemini", "").replace("ask google", "").strip()
            return self.ai_gemini.chat(query)

        return "Please specify which AI: ask gpt, ask claude, or ask gemini"

    def _switch_ai_model(self, command: str) -> str:
        """Switch between AI models"""
        cmd_lower = command.lower()

        if "phi3" in cmd_lower or "phi" in cmd_lower or "local" in cmd_lower:
            self.ai_mode = "phi3"
            return "🧠 Switched to Phi-3 Mini (Local, Free, Private)"
        elif "openai" in cmd_lower or "gpt" in cmd_lower:
            self.ai_mode = "openai"
            return "🤖 Switched to OpenAI (GPT-4)"
        elif "claude" in cmd_lower:
            self.ai_mode = "claude"
            return "🤖 Switched to Anthropic (Claude)"
        elif "gemini" in cmd_lower or "google" in cmd_lower:
            self.ai_mode = "gemini"
            return "🤖 Switched to Google (Gemini)"
        elif "auto" in cmd_lower:
            self.ai_mode = "auto"
            return "🤖 Switched to Auto (uses best available)"
        else:
            status = "🟢 Online" if self.ai_ollama.available else "🔴 Offline"
            return f"""Current AI: {self.ai_mode}

Available models:
  🧠 phi3 (Phi-3 Mini) - {status} - FREE, Local, Private
  🤖 openai (GPT-4) - {'Online' if self.ai_openai.client else 'Not configured'}
  🤖 claude (Claude 3.5) - {'Online' if self.ai_claude.client else 'Not configured'}
  🤖 gemini (Gemini 1.5) - {'Online' if self.ai_gemini.client else 'Not configured'}

Switch: use model [phi3/openai/claude/gemini/auto]"""

    def _get_ai_status(self) -> str:
        """Get AI system status"""
        models = self.ai_ollama.list_models()
        phi3_ready = self.phi3_model in models

        return f"""🧠 AI Status:

Primary: Phi-3 Mini
  Status: {'✅ Ready' if phi3_ready else '❌ Not installed'}
  Model: {self.phi3_model}
  Size: ~2.3GB
  RAM needed: ~4GB
  Speed: Very fast
  Cost: FREE

Fallback Models:
  OpenAI GPT-4: {'✅' if self.ai_openai.client else '❌'} (API key: {'Set' if os.getenv('OPENAI_API_KEY') else 'Not set'})
  Anthropic Claude: {'✅' if self.ai_claude.client else '❌'} (API key: {'Set' if os.getenv('ANTHROPIC_API_KEY') else 'Not set'})
  Google Gemini: {'✅' if self.ai_gemini.client else '❌'} (API key: {'Set' if os.getenv('GOOGLE_API_KEY') else 'Not set'})

To install Phi-3 Mini:
  1. Install Ollama: https://ollama.com/download
  2. Run: ollama pull phi3:mini
  3. Keep Ollama running in background"""

    # ─── WhatsApp Handlers ─────────────────────────────────────

    def _handle_whatsapp(self, command: str) -> str:
        import re
        phones = re.findall(r'\+?[\d\s\-\(\)]+', command)
        message = command
        for kw in ["whatsapp", "send whatsapp", "message on whatsapp", "to"]:
            message = message.replace(kw, "", 1).strip()
        for phone in phones:
            message = message.replace(phone, "").strip()
        recipient = phones[0] if phones else ""
        if not recipient:
            return "Please specify who to message. Example: 'send whatsapp to +1234567890 hello'"
        if not message:
            return "What message should I send?"
        return self.whatsapp.send_message(recipient, message)

    def _add_whatsapp_contact(self, command: str) -> str:
        parts = command.replace("add whatsapp contact", "").strip().split()
        if len(parts) >= 2:
            return self.whatsapp.add_contact(parts[0], parts[1])
        return "Usage: add whatsapp contact [name] [phone]"

    # ─── YouTube Handlers ────────────────────────────────────

    def _handle_youtube(self, command: str) -> str:
        query = command
        for kw in ["youtube", "search youtube", "play on youtube", "find on youtube"]:
            query = query.replace(kw, "", 1).strip()
        if "play" in command.lower():
            return self.youtube.play(query)
        return self.youtube.search(query)

    def _youtube_control(self, command: str) -> str:
        cmd_lower = command.lower()
        if "pause" in cmd_lower or "stop" in cmd_lower:
            return self.youtube.pause()
        elif "next" in cmd_lower:
            return self.youtube.next_video()
        elif "previous" in cmd_lower or "last" in cmd_lower:
            return self.youtube.previous_video()
        elif "mute" in cmd_lower:
            return self.youtube.mute()
        elif "fullscreen" in cmd_lower:
            return self.youtube.fullscreen()
        return "Unknown YouTube command"

    def _youtube_download(self, command: str) -> str:
        import re
        urls = re.findall(r'https?://[^\s]+', command)
        if urls:
            return self.youtube.download_video(urls[0])
        return "Please provide a YouTube URL"

    # ─── Notification Handlers ─────────────────────────────────

    def _set_notification_reminder(self, command: str) -> str:
        message = command.replace("set reminder", "").replace("remind me", "").replace("remind me to", "").strip()
        import re
        time_patterns = [r'in (\d+) minutes?', r'in (\d+) hours?', r'at (\d{1,2}:\d{2})', r'tomorrow', r'tonight']
        remind_time = "5 minutes"
        for pattern in time_patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                remind_time = match.group(0)
                message = message.replace(match.group(0), "").strip()
                break
        return self.notifications.set_reminder(message, remind_time)

    # ─── Home Automation Handlers ────────────────────────────

    def _control_lights(self, command: str) -> str:
        cmd_lower = command.lower()
        action = "on" if "turn on" in cmd_lower else "off" if "turn off" in cmd_lower else "on"
        light_name = "all"
        for light in ["living room", "bedroom", "kitchen", "office", "hallway", "bathroom"]:
            if light in cmd_lower:
                light_name = light.title()
                break
        params = {}
        if "dim" in cmd_lower or "brightness" in cmd_lower:
            action = "brightness"
            import re
            numbers = re.findall(r'\d+', command)
            if numbers:
                params['level'] = int(numbers[0])
        if "color" in cmd_lower:
            action = "color"
            for color in ['red', 'green', 'blue', 'white', 'yellow', 'orange', 'purple', 'pink']:
                if color in cmd_lower:
                    params['color'] = color
                    break
        return self.home.control_light(light_name, action, **params)

    def _control_scene(self, command: str) -> str:
        cmd_lower = command.lower()
        if "activate" in cmd_lower or "turn on" in cmd_lower:
            scene_name = cmd_lower.replace("activate scene", "").replace("turn on scene", "").strip()
            return self.home.activate_scene(scene_name)
        return self.home.list_scenes()

    # ─── Email Handler ───────────────────────────────────────

    def _handle_email(self, command: str) -> str:
        import re
        emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', command)
        if not emails:
            return "Please specify an email address."
        to = emails[0]
        message = command.replace(to, "").replace("send email to", "").replace("email to", "").replace("mail to", "").strip()
        subject = f"About: {message[:50]}" if message else "Message from MONO"
        return self.email.send_email(to, subject, message)

    # ─── Calendar Handler ────────────────────────────────────

    def _add_calendar_event(self, command: str) -> str:
        title = command.replace("add event", "").replace("schedule", "").replace("create event", "").strip()
        from datetime import datetime, timedelta
        event_time = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        return self.calendar.add_event(title, event_time)

    # ─── System Status ───────────────────────────────────────

    def _get_system_status(self):
        import psutil
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        phi3_status = "✅ Running" if self.ai_ollama.available else "❌ Offline"

        return f"""💻 System Status:

🧠 AI (Phi-3 Mini): {phi3_status}
  CPU Usage: {cpu}%
  RAM: {ram.percent}% used ({ram.used//(1024**3)}GB / {ram.total//(1024**3)}GB)
  Disk: {disk.percent}% used ({disk.used//(1024**3)}GB / {disk.total//(1024**3)}GB)"""

    def _handle_greeting(self):
        name = self.user.get("name", "")
        phi3_info = "I'm powered by Phi-3 Mini, running locally on your machine." if self.ai_ollama.available else ""
        if name:
            return f"Greetings, {name}. {self.personality.get_greeting()} {phi3_info}"
        return f"Greetings. {self.personality.get_greeting()} {phi3_info}"

    def _handle_farewell(self):
        name = self.user.get("name", "")
        return f"Goodbye{' ' + name if name else ''}. {self.personality.get_farewell()}"

    def _get_user_profile(self):
        profile = self.memory.get_user_profile()
        if not profile:
            return "I don't know much about you yet. Tell me about yourself!"
        info = [f"  {k.replace('_', ' ').title()}: {v}" for k, v in profile.items() if k not in ["interactions", "templates", "scenes"]]
        return "Here's what I know about you:\n" + "\n".join(info)

    def _query_memory(self, query):
        results = self.memory.search(query)
        if results:
            return "Here's what I remember:\n" + "\n".join([f"  • {r}" for r in results[:5]])
        return "I don't have any memories matching that query."

    # ─── Main Loop ───────────────────────────────────────────

    def run_text_mode(self):
        print(f"\n{'='*60}")
        print("  MONO Text Interface v3.1 (Phi-3 Mini)")
        print("  Type 'exit' or 'quit' to shutdown")
        print("  Type 'help' for commands")
        print(f"{'='*60}\n")

        self.running = True
        while self.running:
            try:
                command = input("  You: ").strip()
                if command.lower() in ["exit", "quit", "shutdown", "goodbye"]:
                    self.shutdown()
                    break
                if command.lower() == "help":
                    self._show_help()
                    continue
                if command.lower() == "status":
                    print(self._get_system_status())
                    continue
                if command.lower() == "memory":
                    stats = self.memory.get_memory_stats()
                    print(f"\n  💾 Memory Stats:")
                    for k, v in stats.items():
                        print(f"    {k}: {v}")
                    continue
                if command.lower() == "ai status":
                    print(self._get_ai_status())
                    continue

                response = self.process(command)
                if response:
                    self.speak(response)

            except KeyboardInterrupt:
                self.shutdown()
                break
            except Exception as e:
                print(f"  ❌ Error: {e}")

    def _show_help(self):
        help_text = """
  📖 MONO v3.1 (Phi-3 Mini) Command Reference:

  🧠 AI (Phi-3 Mini - Primary):
    <any question>           - Ask Phi-3 Mini anything
    ask phi3 <question>      - Explicitly use Phi-3
    ask gpt <question>       - Use OpenAI GPT-4 (if configured)
    ask claude <question>    - Use Anthropic Claude (if configured)
    use model <name>         - Switch AI (phi3/openai/claude/gemini/auto)
    ai status                - Check AI system status
    pull phi3                - Download Phi-3 Mini

  🗣️  General: hello, help, status, memory, what do you know about me

  📁 Files: find <file>, read <file>, open <app>

  🔍 Web: search <query>, weather [location], news [topic]

  📧 Email: send email to <addr>, check email, search email <query>

  📅 Calendar: add event <title>, what's today, what's tomorrow

  🎵 Spotify: play [song], pause, next song, volume <0-100>

  📱 WhatsApp: send whatsapp to <number> <msg>, read whatsapp <contact>
               whatsapp unread, enable/disable auto reply

  📺 YouTube: search youtube <query>, play <song> on youtube
              pause video, next video, download video <url>
              youtube trending

  👤 Face Recognition: register face <name>, recognize face
                       start face recognition, start security
                       detect emotion, list faces, tag photos <folder>

  🔔 Notifications: set reminder <msg> in <time>, enable/disable dnd
                    notification history

  🏠 Home: turn on/off light, light color <color>, list lights
          activate scene <name>

  📸 Screen: screenshot, analyze screen, record screen <secs>

  💻 System: open <app>, close <app>, calculate <expr>

  ⚙️  Control: exit, quit, goodbye
        """
        print(help_text)

    def run_voice_mode(self):
        print(f"\n{'='*60}")
        print("  MONO Voice Interface (Phi-3 Mini)")
        print("  Say 'Hey Mono' to activate")
        print(f"{'='*60}\n")

        self.running = True
        self.speak("Voice mode activated. I'm powered by Phi-3 Mini. Say 'Hey Mono' when you need me.")

        while self.running:
            try:
                command = self.voice.listen_for_wake_word("mono")
                if command:
                    self.speak("Yes? I'm listening.")
                    command = self.listen()
                    if command:
                        if "shutdown" in command.lower() or "goodbye" in command.lower():
                            self.shutdown()
                            break
                        response = self.process(command)
                        if response:
                            self.speak(response)

            except KeyboardInterrupt:
                self.shutdown()
                break
            except Exception as e:
                print(f"  ❌ Error: {e}")

    def run_gui_mode(self):
        print("  🖥️  Launching graphical interface...")
        gui = MonoGUI(self)
        gui.run()

    def run_mobile_server(self, host='0.0.0.0', port=5000):
        print(f"\n📱 Starting Mobile Companion Server...")
        print(f"   Access: http://{host}:{port}")
        print(f"   From your phone: http://YOUR_PC_IP:{port}\n")

        try:
            from mobile_app.app import run_mobile_app
            run_mobile_app(host=host, port=port)
        except Exception as e:
            print(f"❌ Mobile server error: {e}")
            print("   Install Flask: pip install flask")

    def shutdown(self):
        print(f"\n{'='*60}")
        print(f"  {self.name} v{self.version} is shutting down...")
        print(f"{'='*60}\n")
        self.speak("Shutting down. Phi-3 Mini will be here when you need me.")
        self.running = False
        self.memory.close()
        self.email.disconnect()
        self.notifications.stop()
        time.sleep(1)
        print("  👋 Goodbye.")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="MONO v3.1 - Phi-3 Mini Powered AI Assistant")
    parser.add_argument("--mode", choices=["text", "voice", "gui", "mobile"], default="text",
                       help="Interaction mode")
    parser.add_argument("--command", type=str, help="Execute a single command and exit")
    parser.add_argument("--port", type=int, default=5000, help="Mobile server port")
    args = parser.parse_args()

    mono = MonoAssistant()

    if args.command:
        response = mono.process(args.command)
        print(f"\n{response}")
        mono.shutdown()
    elif args.mode == "voice":
        mono.run_voice_mode()
    elif args.mode == "gui":
        mono.run_gui_mode()
    elif args.mode == "mobile":
        mono.run_mobile_server(port=args.port)
    else:
        mono.run_text_mode()


if __name__ == "__main__":
    main()
