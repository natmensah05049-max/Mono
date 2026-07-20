from typing import Dict


class IntentParser:
    """Parse user intent from text input."""

    def parse(self, text: str) -> Dict:
        text_lower = text.lower()
        question_words = ["what", "who", "where", "when", "why", "how", "which", "whose", "whom", "can you", "could you", "would you", "will you", "do you", "is it", "are you", "am i"]
        is_question = any(text_lower.startswith(qw) for qw in question_words) or text.strip().endswith("?")
        command_words = ["open", "close", "launch", "start", "stop", "find", "search", "create", "delete", "move", "copy", "run", "execute", "show", "hide", "minimize", "maximize", "play", "pause", "set", "remind", "tell", "calculate", "compute"]
        is_command = any(text_lower.startswith(cw) for cw in command_words)
        emotional_words = ["happy", "sad", "angry", "frustrated", "excited", "worried", "stressed", "tired", "bored", "lonely", "love", "hate", "miss", "sorry", "thank", "please", "help"]
        emotional_score = sum(1 for ew in emotional_words if ew in text_lower)
        is_emotional = emotional_score >= 1
        word_count = len(text.split())
        complexity = "simple" if word_count < 5 else "medium" if word_count < 15 else "complex"
        return {
            "type": "question" if is_question else "command" if is_command else "emotional" if is_emotional else "conversation",
            "complexity": complexity,
            "word_count": word_count,
            "emotional_score": emotional_score,
        }
