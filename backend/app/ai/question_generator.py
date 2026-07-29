from pathlib import Path
from backend.app.ai.gemini_client import GeminiClient

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "question_generation.txt"

class QuestionGenerator:
    def __init__(self, client: GeminiClient = None):
        self.client = client or GeminiClient()
        self.template = PROMPT_PATH.read_text()

    def generate_question(self, skills: list[str], role: str, context: str) -> dict:
        prompt = self.template.format(
            role=role,
            skills=", ".join(skills),
            context=context
        )
        question_text = self.client.generate(prompt)
        return {
            "question": question_text,
            "role": role,
            "source_skills": skills,
            "source_context": context,
        }