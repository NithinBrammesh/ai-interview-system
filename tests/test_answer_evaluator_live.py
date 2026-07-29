from backend.app.ai.answer_evaluator import AnswerEvaluator


def test_evaluator_returns_real_score_and_feedback():
    evaluator = AnswerEvaluator()
    result = evaluator.evaluate(
        question="Explain Kafka consumer groups.",
        context="Kafka consumer groups allow multiple consumers to share the load of reading from a topic's partitions.",
        answer="Consumer groups let multiple consumers split partition reads among themselves for parallel processing.",
    )
    print("\nRaw:", result["raw"])
    print("Score:", result["score"])
    print("Feedback:", result["feedback"])

    assert result["score"] > 0
    assert result["feedback"] != ""