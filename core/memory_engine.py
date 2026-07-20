import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime


class MemoryEngine:
    """Memory storage and retrieval for MONO."""

    def __init__(self, storage_path: str = "memory.json"):
        self.storage_path = storage_path
        self.memory: Dict[str, Any] = {
            "user_profile": {},
            "conversation_history": [],
            "facts": {},
            "metadata": {
                "created": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
            },
        }
        self._load()

    def _load(self):
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        self.memory.update(loaded)
            except Exception:
                pass

    def save(self):
        self.memory["metadata"]["last_updated"] = datetime.now().isoformat()
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=2, ensure_ascii=False)

    def store_user_fact(self, key: str, value: Any):
        self.memory["user_profile"][key] = value
        self.save()

    def get_user_fact(self, key: str, default: Any = None) -> Any:
        return self.memory.get("user_profile", {}).get(key, default)

    def add_conversation(self, entry: Dict):
        self.memory.setdefault("conversation_history", []).append(entry)
        self.save()

    def get_recent_history(self, limit: int = 10) -> List[Dict]:
        return self.memory.get("conversation_history", [])[-limit:]

    def store_fact(self, key: str, value: Any):
        self.memory.setdefault("facts", {})[key] = value
        self.save()

    def get_fact(self, key: str, default: Any = None) -> Any:
        return self.memory.get("facts", {}).get(key, default)

    def clear_all(self):
        self.memory = {
            "user_profile": {},
            "conversation_history": [],
            "facts": {},
            "metadata": {
                "created": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat(),
            },
        }
        self.save()
