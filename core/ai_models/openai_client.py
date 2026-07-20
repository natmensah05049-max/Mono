"""
OpenAI Integration for MONO
Supports GPT-4, GPT-4o, GPT-3.5-turbo
"""

import os
from typing import Optional, List, Dict


class OpenAIClient:
    """Client for OpenAI API"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.client = None

        if self.api_key:
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
                print(f"  OpenAI client initialized ({model})")
            except ImportError:
                print("  Install openai: pip install openai")

    def chat(self, message: str, system_prompt: Optional[str] = None, 
             temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """Send a chat message"""
        if not self.client:
            return "OpenAI not configured. Set OPENAI_API_KEY environment variable."

        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": message})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"OpenAI error: {e}"

    def generate_code(self, description: str, language: str = "python") -> str:
        """Generate code using GPT"""
        prompt = f"Write {language} code for: {description}\n\nProvide only the code with comments."
        return self.chat(prompt, temperature=0.2, max_tokens=2000)

    def analyze_image(self, image_path: str, question: str = "What do you see?") -> str:
        """Analyze an image (GPT-4V)"""
        if not self.client:
            return "OpenAI not configured."

        try:
            import base64

            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode()

            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
                    ]
                }],
                max_tokens=500
            )

            return response.choices[0].message.content

        except Exception as e:
            return f"Image analysis error: {e}"

    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """Summarize long text"""
        prompt = f"Summarize the following text in {max_length} words or less:\n\n{text[:4000]}"
        return self.chat(prompt, temperature=0.3, max_tokens=500)
