# tests/test_answer_evaluator.py
from backend.app.ai.answer_evaluator import AnswerEvaluator

def test_evaluates_answer_and_returns_score_dict():
    evaluator = AnswerEvaluator()
    result = evaluator.evaluate(
        question="Explain how Kafka Consumer Groups work.",
        context="Kafka Consumer Groups allow multiple consumers to share the work of reading from a topic, with each partition consumed by only one consumer in the group at a time.",
        answer="Consumer groups let multiple consumers split up reading a topic's partitions so they don't process the same messages twice."
    )
    print("\nEvaluation result:", result)
    assert isinstance(result, dict)
    assert "score" in result
    assert "feedback" in result
    assert 1 <= result["score"] <= 10