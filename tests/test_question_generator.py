from backend.app.ai.question_generator import QuestionGenerator

def test_generates_question_dict_with_expected_keys():
    gen = QuestionGenerator()
    result = gen.generate_question(
        skills=["kafka", "redis"],
        role="Backend Engineer",
        context="Kafka Consumer Groups allow multiple consumers to share the work of reading from a topic."
    )
    assert isinstance(result, dict)
    assert "question" in result
    assert len(result["question"]) > 10