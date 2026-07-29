import pytest

from backend.app.resume.resume_parser import ResumeParser
from backend.app.resume.query_builder import QueryBuilder
from backend.app.rag.pipeline import RAGPipeline

RESUME_PATH = "uploads/resumes/sample_resume.pdf"
PDF_PATH = "knowledge_base/books/hundred_page_ml_book.pdf"
TEST_COLLECTION = "test_integration_kb"


@pytest.fixture(scope="module")
def pipeline():
    pipe = RAGPipeline(collection_name=TEST_COLLECTION)
    pipe.ingest_pdf(PDF_PATH, source="Test Book", reset=True)
    yield pipe
    pipe.vector_store.reset_collection()


def test_full_resume_to_context_flow(pipeline):
    # Step 1: parse resume
    parser = ResumeParser(RESUME_PATH)
    profile = parser.parse()

    assert len(profile["skills"]) > 0

    # Step 2: build queries from resume + role
    builder = QueryBuilder()
    queries = builder.build_queries(profile["skills"], role="Backend Engineer", max_queries=3)

    assert len(queries) > 0

    # Step 3: retrieve context for each query
    for query in queries:
        context = pipeline.retrieve_context_text(query, top_k=3)
        assert isinstance(context, str)
        assert len(context) > 0

    print("\nGenerated queries:", queries)