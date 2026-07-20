from typing import List, Dict, Optional, Any


class SearchEngine:
    """Search capabilities for MONO."""

    def __init__(self):
        self.index: List[Dict[str, Any]] = []

    def search(self, query: str, source: str = "memory") -> List[str]:
        results = []
        query_lower = query.lower()
        for item in self.index:
            if query_lower in str(item.get("content", "")).lower():
                results.append(str(item.get("content", "")))
        return results[:5]

    def index_memory(self, memory_items: List[Dict]):
        self.index.extend(memory_items)

    def web_search(self, query: str) -> str:
        return f"Web search results for '{query}': (simulated) Found relevant information. Would you like me to open the results?"
