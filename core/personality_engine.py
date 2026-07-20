from typing import Dict, Any


class PersonalityEngine:
    """Personality and tone management for MONO."""

    def __init__(self):
        self.traits: Dict[str, Any] = {
            "tone": "professional_yet_friendly",
            "humor_level": 0.3,
            "formality": 0.5,
            "enthusiasm": 0.7,
        }

    def get_tone(self) -> str:
        return self.traits.get("tone", "professional_yet_friendly")

    def adjust(self, key: str, value: Any) -> bool:
        if key in self.traits:
            self.traits[key] = value
            return True
        return False
