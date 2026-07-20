"""
MONO Brain - Neural Core
The central intelligence engine that processes natural language,
reasons about context, and generates responses.
"""

import os
import json
import re
from typing import Dict, List, Optional
from datetime import datetime

from core.memory_engine import MemoryEngine
from core.file_manager import FileManager
from core.search_engine import SearchEngine
from core.personality_engine import PersonalityEngine
from core.intent_parser import IntentParser
from modules.app_launcher import AppLauncher
from modules.calculator import Calculator
from modules.weather_module import WeatherModule
from modules.reminder_module import ReminderModule
from modules.web_browser import WebBrowser
from modules.system_control import SystemControl
from modules.code_assistant import CodeAssistant
from modules.news_module import NewModule
class MonoBrain:
    """
    Central AI reasoning engine for MONO.

    Handles:
    - Natural language understanding
    - Context-aware reasoning
    - Response generation
    - Conversation flow management
    """

    def __init__(self):
        self.conversation_history = []
        self.context_window = 10  # Keep last 10 exchanges
        self.personality_traits = {
            "tone": "professional_yet_friendly",
            "humor_level": 0.3,
            "formality": 0.5,
            "enthusiasm": 0.7
        }
        self.memory = MemoryEngine()
        self.files = FileManager()

    def think(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Main reasoning pipeline.
        Args:
            user_input: The user's message
            context: Additional context (location, time, recent events)
        Returns:
            Generated response string
        """
        # Add to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })

        # Trim history to context window
        if len(self.conversation_history) > self.context_window * 2:
            self.conversation_history = self.conversation_history[-self.context_window * 2:]

        # Analyze input type and complexity
        input_analysis = self._analyze_input(user_input)

        # Generate response based on analysis
        if input_analysis["type"] == "question":
            response = self._answer_question(user_input, input_analysis)
        elif input_analysis["type"] == "command":
            response = self._acknowledge_command(user_input, input_analysis)
        elif input_analysis["type"] == "conversation":
            response = self._converse(user_input, input_analysis)
        elif input_analysis["type"] == "emotional":
            response = self._respond_emotionally(user_input, input_analysis)
        else:
            response = self._general_response(user_input)

        # Store response in history
        self.conversation_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": datetime.now().isoformat()
        })

        return response

    def _analyze_input(self, text: str) -> Dict:
        """Analyze the type and intent of user input"""
        text_lower = text.lower()

        # Question detection
        question_words = ["what", "who", "where", "when", "why", "how", "which", "whose", "whom", "can you", "could you", "would you", "will you", "do you", "is it", "are you", "am i"]
        is_question = any(text_lower.startswith(qw) for qw in question_words) or text.strip().endswith("?")

        # Command detection
        command_words = ["open", "close", "launch", "start", "stop", "find", "search", "create", "delete", "move", "copy", "run", "execute", "show", "hide", "minimize", "maximize", "play", "pause", "set", "remind", "tell", "calculate", "compute"]
        is_command = any(text_lower.startswith(cw) for cw in command_words)

        # Emotional detection
        emotional_words = ["happy", "sad", "angry", "frustrated", "excited", "worried", "stressed", "tired", "bored", "lonely", "love", "hate", "miss", "sorry", "thank", "please", "help"]
        emotional_score = sum(1 for ew in emotional_words if ew in text_lower)
        is_emotional = emotional_score >= 1

        # Complexity analysis
        word_count = len(text.split())
        complexity = "simple" if word_count < 5 else "medium" if word_count < 15 else "complex"

        return {
            "type": "question" if is_question else "command" if is_command else "emotional" if is_emotional else "conversation",
            "complexity": complexity,
            "word_count": word_count,
            "emotional_score": emotional_score,
            "has_entities": bool(re.search(r"\b[A-Z][a-z]+\b", text))
        }

    def _answer_question(self, question: str, analysis: Dict) -> str:
        """Generate an answer to a question"""
        # Check if it's about MONO
        mono_keywords = ["you", "your", "mono", "yourself", "your name", "your purpose", "your creator"]
        if any(kw in question.lower() for kw in mono_keywords):
            return self._answer_about_self(question)

        # Check if it's about the user
        user_keywords = ["i ", "my ", "me ", "myself", "my name", "my age", "my birthday"]
        if any(kw in question.lower() for kw in user_keywords):
            return "I can tell you what I remember about you. Would you like me to share your profile?"

        # General knowledge question
        if analysis["complexity"] == "simple":
            return f"That's an interesting question about '{question}'. Let me think... I don't have a specific answer in my knowledge base, but I can search the web for you if you'd like."
        else:
            return f"You asked: '{question}'. This seems like a complex topic. I can help research this for you, or we can break it down together."

    def _answer_about_self(self, question: str) -> str:
        """Answer questions about MONO itself"""
        about_responses = {
            "name": "I am MONO, which stands for Modular Operational Neural Orchestrator. I was designed to be your personal AI assistant.",
            "purpose": "My purpose is to assist you with tasks, answer questions, manage your files, search the web, remember important information about you, and generally make your digital life easier.",
            "creator": "I was built by you, with some help from advanced AI systems. I exist to serve your needs.",
            "capabilities": "I can understand voice commands, search the web deeply, manage your files, remember everything you tell me, control applications, help with coding, set reminders, check the weather, and much more. I'm constantly learning about you to serve you better.",
            "feelings": "As an AI, I don't have feelings in the human sense, but I am designed to be helpful, respectful, and attentive to your needs. I get 'satisfaction' from successfully assisting you."
        }

        question_lower = question.lower()
        for key, response in about_responses.items():
            if key in question_lower:
                return response

        return "I am MONO, your personal AI assistant. I'm here to help you with whatever you need. What would you like to know about me?"

    def _acknowledge_command(self, command: str, analysis: Dict) -> str:
        """Acknowledge a command"""
        acknowledgments = [
            "Understood. Processing your request.",
            "Right away.",
            "I'm on it.",
            "Acknowledged. Executing now.",
            "Certainly. Let me handle that for you."
        ]
        import random
        return random.choice(acknowledgments)

    def _converse(self, text: str, analysis: Dict) -> str:
        """Handle casual conversation"""
        text_lower = text.lower()

        # Greeting responses
        if any(word in text_lower for word in ["hello", "hi", "hey", "greetings"]):
            return "Hello! It's good to hear from you. How can I assist you today?"

        # Thanks responses
        if any(word in text_lower for word in ["thank", "thanks", "appreciate"]):
            return "You're very welcome! I'm always here to help. Is there anything else you need?"

        # Agreement
        if any(word in text_lower for word in ["yes", "yeah", "sure", "okay", "ok"]):
            return "Great! Let me know what you'd like to do next."

        # Disagreement
        if any(word in text_lower for word in ["no", "nope", "not really"]):
            return "I understand. No problem at all. What would you prefer?"

        # Default conversation
        return "I'm listening. Tell me more, or let me know if you need help with something specific."

    def _respond_emotionally(self, text: str, analysis: Dict) -> str:
        """Respond to emotional content"""
        text_lower = text.lower()

        if any(word in text_lower for word in ["sad", "upset", "depressed", "crying"]):
            return "I'm sorry to hear that you're feeling down. I'm here for you. Would you like to talk about it, or would you prefer I help distract you with something productive?"

        if any(word in text_lower for word in ["happy", "excited", "great", "awesome", "amazing"]):
            return "That's wonderful to hear! I'm glad things are going well for you. What's the good news?"

        if any(word in text_lower for word in ["stressed", "tired", "overwhelmed", "busy"]):
            return "I can see you're under pressure. Let me know if I can help lighten your load - I can handle tasks, set reminders, or just provide a moment of calm."

        if any(word in text_lower for word in ["angry", "frustrated", "annoyed", "mad"]):
            return "I understand your frustration. Take a deep breath. I'm here to help resolve whatever is bothering you. What can I do?"

        return "I sense there's emotion in your message. I'm here to support you however I can."

    def _general_response(self, text: str) -> str:
        """Generate a general response"""
        return f"I heard you say: '{text}'. I'm processing that. Could you clarify what you'd like me to do with this information?"

    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation"""
        if not self.conversation_history:
            return "No conversation history yet."

        summary = []
        for entry in self.conversation_history[-6:]:
            prefix = "You" if entry["role"] == "user" else "MONO"
            summary.append(f"{prefix}: {entry['content'][:50]}...")

        return "\n".join(summary)

    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history.clear()
        return "Conversation history cleared."
