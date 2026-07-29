import json
import re
from pathlib import Path

from backend.app.ai.gemini_client import GeminiClient

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "answer_evaluation.txt"


class AnswerEvaluator:
    def __init__(self, client: GeminiClient = None):
        self.client = client or GeminiClient()
        self.template = PROMPT_PATH.read_text()

    def evaluate(self, question: str, context: str, answer: str) -> dict:
        prompt = self.template.format(
            question=question,
            context=context,
            answer=answer,
        )

        raw = self.client.generate(prompt)

        score, feedback = self._parse_response(raw)

        return {
            "score": score,
            "feedback": feedback,
            "raw": raw,
        }

    def _parse_response(self, raw: str) -> tuple[int, str]:
        # Gemini sometimes returns:
        # ```json
        # {...}
        # ```
        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            raw.strip(),
            flags=re.MULTILINE,
        )

        try:
            data = json.loads(cleaned)

            score = int(data.get("score", 0))
            feedback = str(data.get("feedback", "")).strip()

            return score, feedback

        except (json.JSONDecodeError, ValueError, TypeError):
            # Fallback if Gemini returns malformed JSON.
            score_match = re.search(r"(\d+)\s*/?\s*10?", raw)

            score = int(score_match.group(1)) if score_match else 0

            feedback = raw.strip()[:300]

            return score, feedback