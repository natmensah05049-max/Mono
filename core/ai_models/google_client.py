"""
Google Gemini Integration for MONO
"""

import os
from typing import Optional


class GoogleClient:
    """Client for Google Gemini API"""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-pro"):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.model = model
        self.client = None

        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai.GenerativeModel(model)
                print(f"  Google Gemini client initialized ({model})")
            except ImportError:
                print("  Install google-generativeai: pip install google-generativeai")

    def chat(self, message: str, temperature: float = 0.7) -> str:
        """Send a chat message"""
        if not self.client:
            return "Google AI not configured. Set GOOGLE_API_KEY environment variable."

        try:
            response = self.client.generate_content(
                message,
                generation_config={"temperature": temperature}
            )
            return response.text

        except Exception as e:
            return f"Gemini error: {e}"

    def generate_image_description(self, image_path: str) -> str:
        """Describe an image"""
        if not self.client:
            return "Google AI not configured."

        try:
            from PIL import Image
            img = Image.open(image_path)

            response = self.client.generate_content(["Describe this image in detail:", img])
            return response.text

        except Exception as e:
            return f"Image description error: {e}"
