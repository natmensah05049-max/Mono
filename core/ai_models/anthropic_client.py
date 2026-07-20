"""
Anthropic Claude Integration for MONO
Supports Claude 3.5 Sonnet, Claude 3 Opus, Claude 3 Haiku
"""

import os
from typing import Optional


class AnthropicClient:
    """Client for Anthropic Claude API"""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model
        self.client = None

        if self.api_key:
            try:
                import anthropic
                self.client = anthropic.Anthropic(api_key=self.api_key)
                print(f"  Anthropic client initialized ({model})")
            except ImportError:
                print("  Install anthropic: pip install anthropic")

    def chat(self, message: str, system_prompt: Optional[str] = None,
             temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Send a chat message to Claude"""
        if not self.client:
            return "Anthropic not configured. Set ANTHROPIC_API_KEY environment variable."

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt or "You are a helpful AI assistant.",
                messages=[{"role": "user", "content": message}]
            )

            return response.content[0].text

        except Exception as e:
            return f"Claude error: {e}"

    def analyze_document(self, document_text: str, question: str = "Summarize this document") -> str:
        """Analyze a long document (Claude has 200K context)"""
        prompt = f"{question}\n\nDocument:\n{document_text[:150000]}"
        return self.chat(prompt, max_tokens=4000)

    def creative_writing(self, prompt: str, style: str = "professional") -> str:
        """Generate creative content"""
        system = f"You are a {style} writer. Be creative and engaging."
        return self.chat(prompt, system_prompt=system, temperature=0.9, max_tokens=2000)
