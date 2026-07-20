# 🎙️ M.O.N.O - Your Personal AI Assistant

**M**odular **O**perational **N**eural **O**rchestrator

A powerful, Jarvis-inspired personal AI assistant for Windows that combines voice control, deep web search, persistent memory, file system access, smart home control, email management, and multi-AI model support.

---

## ✨ Features

### 🤖 AI Intelligence
- **Multi-Model Support**: GPT-4, Claude 3.5, Gemini 1.5, or local Ollama models
- **Smart Fallback**: Automatically uses available AI when one fails
- **Context Awareness**: Remembers conversation history and user preferences

### 🎙️ Voice Interface
- **Speech Recognition**: Online (Google) and offline (Vosk) support
- **Text-to-Speech**: Jarvis-style voice with pyttsx3 or natural Edge-TTS
- **Wake Word**: Say "Hey Mono" to activate

### 💾 Persistent Memory
- **Auto-Learning**: Extracts facts from every conversation
- **User Profile**: Stores name, age, location, preferences, goals, family
- **Confidence Scoring**: Distinguishes explicit facts from inferred ones
- **Searchable**: Query anything MONO remembers about you

### 📁 File System
- **Smart Search**: Find files by name across your PC
- **Content Reading**: Read text, PDF, Word documents
- **App Launcher**: Open files with default applications

### 🏠 Home Automation
- **Philips Hue**: Control lights, colors, brightness
- **Tuya/SmartLife**: Generic smart device support
- **MQTT**: Custom IoT device integration
- **Home Assistant**: Full WebSocket API support
- **Scenes**: Create and activate multi-device scenes

### 📧 Email Client
- **Send/Read**: Full SMTP/IMAP support
- **Gmail/Outlook/Yahoo**: Pre-configured providers
- **Attachments**: Send files with emails
- **Templates**: Save and reuse email templates
- **Search**: Find emails by subject or sender

### 🎵 Spotify Control
- **Playback**: Play, pause, skip, previous
- **Search**: Find songs, artists, playlists
- **Volume**: Adjust playback volume
- **Now Playing**: Show current track info

### 📸 Screen Capture
- **Screenshots**: Full screen or specific windows
- **AI Vision**: Analyze screen content with GPT-4V or Gemini
- **Screen Recording**: Capture video of your screen

### 🔍 Deep Search
- **Web Search**: DuckDuckGo integration (no API key)
- **News**: Latest headlines by topic
- **Weather**: Current conditions and forecast
- **Quick Facts**: Instant factual answers

### 💻 System Control
- **Status**: CPU, RAM, disk monitoring
- **App Management**: Launch and close applications
- **Calculator**: Safe math expression evaluator
- **Code Assistant**: Programming help

---

## 🚀 Quick Start

### 1. Install
```bash
# Double-click setup.bat or run:
pip install -r requirements.txt
```

### 2. Run MONO
```bash
# Text mode (recommended for first run)
python mono.py --mode text

# Voice mode
python mono.py --mode voice

# GUI mode
python mono.py --mode gui

# Single command
python mono.py --command "what is my system status"
```

---

## 🔑 API Keys (Optional)

MONO works without any API keys, but connecting AI models enhances intelligence:

### OpenAI (GPT-4)
```bash
set OPENAI_API_KEY=your_key_here
```
Get key: https://platform.openai.com/api-keys

### Anthropic (Claude)
```bash
set ANTHROPIC_API_KEY=your_key_here
```
Get key: https://console.anthropic.com

### Google (Gemini)
```bash
set GOOGLE_API_KEY=your_key_here
```
Get key: https://aistudio.google.com/app/apikey

### Ollama (Free Local AI)
```bash
# Install Ollama from https://ollama.com
ollama run llama3.1
# MONO will auto-detect it at localhost:11434
```

---

## 🏠 Home Automation Setup

### Philips Hue
```
You: setup hue 192.168.1.100
MONO: Press the button on your Hue Bridge, then say "confirm"
```

### Home Assistant
Edit `config/home_config.json`:
```json
{
  "home_assistant": {
    "url": "http://homeassistant.local:8123",
    "token": "your_long_lived_access_token"
  }
}
```

---

## 📧 Email Setup

### Gmail
1. Enable 2-Factor Authentication
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Tell MONO: `setup email myemail@gmail.com my_app_password`

---

## 🎵 Spotify Setup

1. Create app at https://developer.spotify.com/dashboard
2. Get Client ID and Secret
3. Tell MONO: `setup spotify CLIENT_ID CLIENT_SECRET`
4. Authenticate in browser when prompted

---

## 📝 Example Conversations

```
You: My name is Alex and I'm a software developer from Seattle
MONO: Nice to meet you, Alex! I'll remember that.

You: I love playing guitar and my favorite color is blue
MONO: Noted! I'll remember your hobbies and preferences.

You: What's my name?
MONO: Your name is Alex.

You: What do I like?
MONO: You enjoy playing guitar and your favorite color is blue.

You: Turn on the living room light
MONO: 💡 Living Room turned ON

You: Play Bohemian Rhapsody
MONO: 🎵 Now playing: Bohemian Rhapsody by Queen

You: Send email to boss@company.com about the project update
MONO: ✅ Email sent to boss@company.com: About: the project update

You: Search for latest AI news
MONO: 🔍 [Returns 5 latest AI news articles]

You: Ask GPT what is quantum computing
MONO: [Uses GPT-4 to give detailed answer]

You: Take a screenshot and analyze it
MONO: 📸 Screenshot saved... I can see you're working on [description]
```

---

## 🛠️ Project Structure

```
mono_assistant/
├── mono.py                  # Main entry point
├── requirements.txt         # Dependencies
├── setup.bat               # Windows installer
├── README.md               # This file
│
├── core/                   # Core intelligence
│   ├── mono_brain.py       # AI reasoning engine
│   ├── voice_engine.py     # Speech I/O
│   ├── memory_engine.py    # Persistent memory
│   ├── file_manager.py     # File system access
│   ├── search_engine.py    # Web search
│   ├── personality_engine.py # Jarvis personality
│   ├── intent_parser.py    # Command understanding
│   └── ai_models/          # External AI connections
│       ├── openai_client.py
│       ├── anthropic_client.py
│       ├── google_client.py
│       └── ollama_client.py
│
├── modules/                # Feature modules
│   ├── app_launcher.py
│   ├── calculator.py
│   ├── code_assistant.py
│   ├── weather_module.py
│   ├── news_module.py
│   ├── reminder_module.py
│   ├── home_automation/    # Smart home
│   └── integrations/       # External services
│       ├── email_manager.py
│       ├── calendar_manager.py
│       ├── spotify_controller.py
│       └── screen_capture.py
│
├── gui/                    # Interface
│   ├── main_window.py      # Main GUI
│   ├── hud_overlay.py      # Overlay HUD
│   └── voice_visualizer.py
│
├── config/                 # Configuration
│   ├── settings.json
│   ├── user_profile.json
│   ├── memory.db           # SQLite database
│   ├── email_config.json
│   ├── calendar.json
│   ├── spotify_config.json
│   └── home_config.json
│
├── assets/                 # Audio files
│   ├── startup_sound.wav
│   ├── listening_sound.wav
│   ├── confirm_sound.wav
│   └── error_sound.wav
│
└── logs/                   # Activity logs
```

---

## 🧠 How Memory Works

MONO automatically extracts and stores:
- **Personal Info**: Name, age, birthday, location, job
- **Preferences**: Likes, dislikes, favorites
- **Relationships**: Family, friends, contacts
- **Goals**: Aspirations, plans, projects
- **Schedule**: Routines, habits, timing
- **Every Interaction**: Full conversation history with sentiment

All stored in `config/memory.db` with confidence scores.

---

## 🎮 Commands Reference

| Category | Command | Example |
|----------|---------|---------|
| **General** | `hello`, `help`, `status`, `memory` | `what do you know about me` |
| **AI** | `ask gpt`, `ask claude`, `use model` | `ask gpt explain relativity` |
| **Files** | `find`, `read`, `open` | `find my resume` |
| **Web** | `search`, `weather`, `news` | `search Python tutorials` |
| **Email** | `send email`, `check email` | `send email to john@x.com hello` |
| **Calendar** | `add event`, `what's today` | `add event meeting at 3pm` |
| **Music** | `play`, `pause`, `volume` | `play Bohemian Rhapsody` |
| **Home** | `turn on light`, `scene` | `turn on living room light` |
| **Screen** | `screenshot`, `analyze screen` | `take screenshot` |
| **System** | `open app`, `close app`, `calculate` | `open notepad` |

---

## ⚙️ Configuration

Edit `config/settings.json`:
```json
{
  "voice": {
    "stt_engine": "auto",
    "tts_engine": "pyttsx3",
    "wake_word": "mono",
    "language": "en-US"
  },
  "ai": {
    "default_model": "auto",
    "temperature": 0.7
  },
  "memory": {
    "auto_extract": true,
    "min_confidence": 0.5
  },
  "gui": {
    "theme": "dark",
    "accent_color": "#00ff88"
  }
}
```

---

## 🔒 Privacy

- **Local First**: All memory stored locally in SQLite
- **Optional Cloud**: AI models only used when API keys provided
- **No Telemetry**: Zero data collection
- **Export/Delete**: Full control over your data

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Microphone not working | Check Windows Privacy settings → Microphone |
| Voice not speaking | Install pyttsx3: `pip install pyttsx3` |
| No internet search | Check firewall, try `pip install duckduckgo-search` |
| Hue not connecting | Ensure bridge and PC are on same network |
| Spotify errors | Re-authenticate: delete `config/spotify_config.json` |
| Import errors | Run `pip install -r requirements.txt` again |

---

## 🚧 Roadmap

- [ ] WhatsApp/Telegram integration
- [ ] YouTube control
- [ ] Advanced home automation (Zigbee, Z-Wave)
- [ ] Face recognition
- [ ] Gesture control
- [ ] Mobile companion app
- [ ] Cloud sync option
- [ ] Plugin marketplace

---

## 📜 License

MIT License - Build, modify, share freely.

---

**Built with ❤️ for the AI enthusiast in you.**

*"I am MONO. How may I assist you today?"*
