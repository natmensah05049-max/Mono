"""
MONO Voice Engine
Handles speech-to-text (listening) and text-to-speech (speaking).
Supports both online and offline recognition on Windows.
"""

import os
import sys
import time
import threading
import subprocess
from pathlib import Path
from typing import Optional


class VoiceEngine:
    """
    Voice Engine for MONO Assistant.

    Features:
    - Speech-to-Text: Online (Google) and Offline (Vosk/Whisper)
    - Text-to-Speech: pyttsx3 (offline) and Edge-TTS (online, natural voices)
    - Wake word detection
    - Audio feedback (confirmation sounds)
    """

    def __init__(self, stt_engine="auto", tts_engine="pyttsx3"):
        self.stt_engine = stt_engine  # "auto", "google", "vosk", "whisper"
        self.tts_engine = tts_engine  # "pyttsx3", "edge-tts"
        self.listening = False
        self.speaking = False

        # Initialize TTS
        self._init_tts()

        # Initialize STT
        self._init_stt()

        # Audio feedback
        self._init_audio_feedback()

    def _init_tts(self):
        """Initialize Text-to-Speech engine"""
        if self.tts_engine == "pyttsx3":
            try:
                import pyttsx3
                self.tts = pyttsx3.init()

                # Configure voice properties for Jarvis-like sound
                voices = self.tts.getProperty('voices')

                # Try to find a male voice (Jarvis-like)
                for voice in voices:
                    if "male" in voice.name.lower() or "david" in voice.name.lower() or "mark" in voice.name.lower():
                        self.tts.setProperty('voice', voice.id)
                        break
                else:
                    # Fallback to first voice
                    if voices:
                        self.tts.setProperty('voice', voices[0].id)

                # Set speech rate (slightly slower for clarity)
                self.tts.setProperty('rate', 175)
                self.tts.setProperty('volume', 0.9)

                print("  ✅ TTS: pyttsx3 initialized")
            except Exception as e:
                print(f"  ⚠️  TTS init failed: {e}")
                self.tts = None

        elif self.tts_engine == "edge-tts":
            print("  ✅ TTS: Edge-TTS configured (online, natural voices)")
            self.tts = None  # Edge-TTS is called on-demand

    def _init_stt(self):
        """Initialize Speech-to-Text engine"""
        self.recognizer = None
        self.microphone = None
        self.vosk_model = None

        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()

            # Calibrate for ambient noise
            with self.microphone as source:
                print("  🎤 Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                self.recognizer.dynamic_energy_threshold = True

            print("  ✅ STT: SpeechRecognition initialized")

            # Try to load Vosk for offline fallback
            if self.stt_engine in ["auto", "vosk"]:
                self._load_vosk()

        except Exception as e:
            print(f"  ⚠️  STT init failed: {e}")

    def _load_vosk(self):
        """Load Vosk model for offline recognition"""
        try:
            import vosk
            model_path = Path(__file__).parent.parent / "config" / "vosk-model"

            if model_path.exists():
                self.vosk_model = vosk.Model(str(model_path))
                print("  ✅ Vosk offline model loaded")
            else:
                print("  ⚠️  Vosk model not found. Download from https://alphacephei.com/vosk/models")
                print("     Place in: config/vosk-model/")
        except ImportError:
            print("  ⚠️  Vosk not installed. Run: pip install vosk")
        except Exception as e:
            print(f"  ⚠️  Vosk load failed: {e}")

    def _init_audio_feedback(self):
        """Initialize audio feedback sounds"""
        self.assets_dir = Path(__file__).parent.parent / "assets"
        self.sounds = {
            "startup": self.assets_dir / "startup_sound.wav",
            "listening": self.assets_dir / "listening_sound.wav",
            "confirm": self.assets_dir / "confirm_sound.wav",
            "error": self.assets_dir / "error_sound.wav"
        }

    def speak(self, text: str):
        """
        Convert text to speech.

        Args:
            text: Text to speak
        """
        if not text:
            return

        self.speaking = True

        try:
            if self.tts_engine == "pyttsx3" and self.tts:
                self.tts.say(text)
                self.tts.runAndWait()

            elif self.tts_engine == "edge-tts":
                self._speak_edge_tts(text)

            else:
                # Fallback: just print
                print(f"  [TTS]: {text}")

        except Exception as e:
            print(f"  ⚠️  TTS error: {e}")
            print(f"  [TTS]: {text}")

        finally:
            self.speaking = False

    def _speak_edge_tts(self, text: str):
        """Use Microsoft Edge TTS for natural-sounding voices"""
        try:
            import edge_tts
            import asyncio

            async def _speak():
                communicate = edge_tts.Communicate(text, voice="en-US-GuyNeural")
                await communicate.save("temp_tts.mp3")

                # Play the audio
                if sys.platform == "win32":
                    os.system("start temp_tts.mp3")
                else:
                    os.system("mpg123 temp_tts.mp3 2>/dev/null || afplay temp_tts.mp3 2>/dev/null")

            asyncio.run(_speak())

        except ImportError:
            print("  ⚠️  edge-tts not installed. Run: pip install edge-tts")
            # Fallback to pyttsx3
            if self.tts:
                self.tts.say(text)
                self.tts.runAndWait()

    def listen(self, timeout: Optional[int] = 5, phrase_time_limit: Optional[int] = 10) -> Optional[str]:
        """
        Listen for speech and convert to text.

        Args:
            timeout: Maximum time to wait for speech to start
            phrase_time_limit: Maximum time for the spoken phrase

        Returns:
            Recognized text or None
        """
        if not self.recognizer or not self.microphone:
            print("  ⚠️  Voice recognition not available")
            return None

        self.listening = True

        try:
            with self.microphone as source:
                print("  🎤 Listening...")

                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen for audio
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)

            print("  🧠 Processing speech...")

            # Try online recognition first
            if self.stt_engine in ["auto", "google"]:
                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"  ✅ Recognized (Google): {text}")
                    return text
                except Exception:
                    pass  # Fall through to offline

            # Try Vosk offline
            if self.vosk_model and self.stt_engine in ["auto", "vosk"]:
                try:
                    import vosk
                    import json

                    rec = vosk.KaldiRecognizer(self.vosk_model, 16000)
                    rec.AcceptWaveform(audio.get_wav_data())
                    result = json.loads(rec.Result())
                    text = result.get("text", "")
                    if text:
                        print(f"  ✅ Recognized (Vosk): {text}")
                        return text
                except Exception:
                    pass

            print("  ❌ Could not understand audio")
            return None

        except Exception as e:
            print(f"  ❌ Listening error: {e}")
            return None

        finally:
            self.listening = False

    def listen_for_wake_word(self, wake_word: str = "mono", timeout: int = 30) -> Optional[str]:
        """
        Continuously listen for a wake word, then return the following command.

        Args:
            wake_word: The activation word (default: "mono")
            timeout: How long to listen before giving up

        Returns:
            The command after the wake word, or None
        """
        print(f"  👂 Listening for 'Hey {wake_word.title()}'...")

        start_time = time.time()

        while time.time() - start_time < timeout:
            command = self.listen(timeout=3, phrase_time_limit=5)

            if command and wake_word.lower() in command.lower():
                print(f"  🔔 Wake word detected!")
                # Extract command after wake word
                parts = command.lower().split(wake_word.lower())
                if len(parts) > 1 and parts[1].strip():
                    return parts[1].strip()
                return " "  # Just the wake word, listen for more

        return None

    def play_sound(self, sound_name: str):
        """Play a feedback sound"""
        sound_file = self.sounds.get(sound_name)
        if sound_file and sound_file.exists():
            try:
                if sys.platform == "win32":
                    import winsound
                    winsound.PlaySound(str(sound_file), winsound.SND_FILENAME | winsound.SND_ASYNC)
                else:
                    os.system(f"afplay {sound_file} 2>/dev/null || aplay {sound_file} 2>/dev/null")
            except Exception:
                pass  # Silently fail on sound playback

    def set_voice(self, voice_id: str):
        """Change TTS voice"""
        if self.tts_engine == "pyttsx3" and self.tts:
            self.tts.setProperty('voice', voice_id)

    def set_rate(self, rate: int):
        """Change speech rate (words per minute)"""
        if self.tts_engine == "pyttsx3" and self.tts:
            self.tts.setProperty('rate', rate)

    def set_volume(self, volume: float):
        """Change speech volume (0.0 to 1.0)"""
        if self.tts_engine == "pyttsx3" and self.tts:
            self.tts.setProperty('volume', max(0.0, min(1.0, volume)))

    def test_voices(self):
        """List and test all available voices"""
        if self.tts_engine == "pyttsx3" and self.tts:
            voices = self.tts.getProperty('voices')
            print("\n  Available Voices:")
            for i, voice in enumerate(voices):
                print(f"    {i}: {voice.name} ({voice.id})")
                # Test each voice
                self.tts.setProperty('voice', voice.id)
                self.tts.say(f"This is voice number {i}")
                self.tts.runAndWait()
