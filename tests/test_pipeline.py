import pytest

from backend.app.rag.pipeline import RAGPipeline

PDF_PATH = "knowledge_base/books/hundred_page_ml_book.pdf"
TEST_COLLECTION = "test_ml_knowledge_base"


@pytest.fixture(scope="module")
def pipeline():
    """
    Builds one pipeline, ingests the book once, and reuses it
    across all tests in this module (embedding model load is expensive).
    """
    pipe = RAGPipeline(collection_name=TEST_COLLECTION)
    pipe.ingest_pdf(PDF_PATH, source="Test Book", reset=True)
    yield pipe
    pipe.vector_store.reset_collection()  # cleanup after test run


def test_ingest_creates_chunks(pipeline):
    assert pipeline.vector_store.count() > 0


def test_retrieve_context_returns_expected_count(pipeline):
    results = pipeline.retrieve_context("What is supervised learning?", top_k=5)
    assert len(results) == 5
    assert all("document" in r and "metadata" in r and "distance" in r for r in results)


def test_retrieve_context_is_semantically_relevant(pipeline):
    results = pipeline.retrieve_context("What is supervised learning?", top_k=3)
    combined = " ".join(r["document"].lower() for r in results)
    assert "learning" in combined


def test_retrieve_context_text_returns_joined_string(pipeline):
    text = pipeline.retrieve_context_text("neural networks", top_k=3)
    assert isinstance(text, str)
    assert len(text) > 0


def test_stats_reports_collection_info(pipeline):
    stats = pipeline.stats()
    assert stats["collection_name"] == TEST_COLLECTION
    assert stats["total_chunks"] > 0