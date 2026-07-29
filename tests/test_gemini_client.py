# tests/test_gemini_client.py
from backend.app.ai.gemini_client import GeminiClient

def test_gemini_client_returns_text():
    client = GeminiClient()
    response = client.generate("Reply with exactly the word: OK")
    print("\nRaw response:", response)
    assert isinstance(response, str)
    assert len(response) > 0