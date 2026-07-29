from google import genai
from google.genai import types
from backend.app.config import get_gemini_api_key

class GeminiClient:
    def __init__(self, model_name: str = "gemini-3.5-flash-lite", timeout_seconds: int = 45):
        self.client = genai.Client(api_key=get_gemini_api_key())
        self.model_name = model_name
        self.timeout_ms = timeout_seconds * 1000

    def generate(self, prompt: str) -> str:
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                http_options=types.HttpOptions(timeout=self.timeout_ms)
            )
        )
        return response.text.strip()