# tests/test_full_pipeline_integration.py
from backend.app.resume.resume_parser import ResumeParser
from backend.app.resume.query_builder import QueryBuilder
from backend.app.rag.pipeline import RAGPipeline
from backend.app.ai.question_generator import QuestionGenerator

def test_full_resume_to_question_flow():
    parser = ResumeParser("uploads/resumes/sample_resume.pdf")
    profile = parser.parse()

    builder = QueryBuilder()
    queries = builder.build_queries(profile["skills"], role="Backend Engineer", max_queries=3)

    pipeline = RAGPipeline()
    context = pipeline.retrieve_context_text(queries[0], top_k=3)

    gen = QuestionGenerator()
    result = gen.generate_question(
        skills=profile["skills"],
        role="Backend Engineer",
        context=context
    )

    print("\nQuery used:", queries[0])
    print("Generated question:", result["question"])

    assert len(result["question"]) > 10