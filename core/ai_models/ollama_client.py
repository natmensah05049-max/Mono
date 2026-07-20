"""Ollama Integration for MONO"""

import requests
from typing import Optional, List


class OllamaClient:
    """Client for local Ollama instance - Optimized for Phi-3 Mini"""

    DEFAULT_MODEL = "phi3:mini"

    def __init__(self, base_url: str = "http://localhost:11434", model: str = None):
        self.base_url = base_url
        self.model = model or self.DEFAULT_MODEL
        self.available = self._check_connection()
        if self.available:
            print(f"  Ollama client initialized ({self.model})")
            models = self.list_models()
            if self.model not in models:
                print(f"  ⚠️  Model '{self.model}' not found locally.")
                print(f"     Run: ollama pull {self.model}")
        else:
            print(f"  ⚠️  Ollama not running at {base_url}")
            print(f"     1. Install Ollama: https://ollama.com/download")
            print(f"     2. Pull model: ollama pull {self.model}")
            print(f"     3. Start Ollama: ollama run {self.model}")

    def _check_connection(self) -> bool:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False

    def chat(self, message: str, system_prompt: Optional[str] = None) -> str:
        if not self.available:
            return self.get_setup_instructions()
        try:
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt or "You are MONO, a helpful personal AI assistant. Be concise and accurate."
                    },
                    {"role": "user", "content": message}
                ],
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 1024,
                    "top_p": 0.9,
                    "top_k": 40
                }
            }
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=120
            )
            result = response.json()
            return result["message"]["content"]
        except requests.exceptions.Timeout:
            return "⏱️ Phi-3 Mini is taking too long. The model might be loading. Try again in a moment."
        except Exception as e:
            return f"Ollama/Phi-3 error: {e}"

    def generate_code(self, description: str, language: str = "python") -> str:
        prompt = f"Write {language} code for: {description}\n\nProvide only the code with comments."
        return self.chat(prompt, system_prompt="You are an expert programmer. Write clean, well-commented code.")

    def summarize(self, text: str, max_length: int = 200) -> str:
        prompt = f"Summarize the following in {max_length} words or less:\n\n{text[:4000]}"
        return self.chat(prompt, system_prompt="You are a summarization expert. Be concise.")

    def answer_question(self, question: str, context: str = "") -> str:
        if context:
            prompt = f"Context: {context}\n\nQuestion: {question}\n\nAnswer:"
        else:
            prompt = question
        return self.chat(prompt)

    def list_models(self) -> List[str]:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            data = response.json()
            return [m["name"] for m in data.get("models", [])]
        except:
            return []

    def pull_model(self, model_name: str = None) -> str:
        model = model_name or self.model
        try:
            print(f"  📥 Downloading {model}... This may take a few minutes.")
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model, "stream": False},
                timeout=600
            )
            return f"✅ Model '{model}' pulled successfully!"
        except Exception as e:
            return f"❌ Failed to pull model: {e}\nTry manually: ollama pull {model}"

    def get_model_info(self) -> str:
        try:
            response = requests.post(
                f"{self.base_url}/api/show",
                json={"name": self.model},
                timeout=10
            )
            data = response.json()
            return f"📊 Model: {self.model}\nInfo: {data}"
        except:
            return (f"Model: {self.model} (Phi-3 Mini by Microsoft)\n"
                    f"Size: ~2.3GB\nContext: 128K tokens\nOptimized for: Speed + Quality")

    def get_setup_instructions(self) -> str:
        return """🔧 Phi-3 Mini is not available.

To set up Ollama with Phi-3 Mini:

1️⃣ Install Ollama:
   https://ollama.com/download

2️⃣ Pull Phi-3 Mini (one-time, ~2.3GB):
   ollama pull phi3:mini

3️⃣ Start the model:
   ollama run phi3:mini

4️⃣ Keep Ollama running in background, then restart MONO.

Phi-3 Mini specs:
  • Size: 3.8B parameters
  • RAM needed: ~4GB
  • Speed: Very fast on CPU
  • Quality: Near GPT-3.5 level
  • Cost: FREE forever
"""
