from backend.app.rag.loader import PDFLoader
from backend.app.rag.chunker import TextChunker
from backend.app.rag.embeddings import EmbeddingGenerator
from backend.app.rag.vector_store import VectorStore
from backend.app.rag.retriever import Retriever


class RAGPipeline:
    """
    Single entry point orchestrating the full RAG flow:
    ingestion (PDF -> chunks -> embeddings -> vector store)
    and retrieval (query -> embedding -> similarity search).
    """

    def __init__(
        self,
        db_path: str = "knowledge_base/vector_db",
        collection_name: str = "ml_knowledge_base",
        model_name: str = "all-MiniLM-L6-v2",
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        self.embedding_generator = EmbeddingGenerator(model_name)
        self.vector_store = VectorStore(
            db_path=db_path,
            collection_name=collection_name
        )
        self.chunker = TextChunker(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        self.retriever = Retriever(
            embedding_generator=self.embedding_generator,
            vector_store=self.vector_store,
        )

    def ingest_pdf(
        self,
        pdf_path: str,
        source: str = "Machine Learning Book",
        reset: bool = False,
    ) -> int:
        """
        Full ingestion flow: PDF -> text -> chunks -> embeddings -> ChromaDB.
        Returns the number of chunks stored.
        """
        if reset:
            self.vector_store.reset_collection()

        loader = PDFLoader(pdf_path)
        text = loader.load_pdf()

        if not text.strip():
            raise ValueError(f"No text extracted from PDF: {pdf_path}")

        chunks = self.chunker.split_text(text)
        embeddings = self.embedding_generator.generate_embeddings(chunks)

        self.vector_store.add_documents(
            chunks=chunks,
            embeddings=embeddings,
            source=source,
        )

        return len(chunks)

    def retrieve_context(
        self,
        query: str,
        top_k: int = 5,
        relevant_only: bool = True,
    ) -> list[dict]:
        """
        Returns retrieved chunks.

        relevant_only=True:
            Returns only chunks that pass the distance threshold.
            Can be an empty list if nothing relevant was found —
            callers must handle that case, not assume content exists.

        relevant_only=False:
            Returns every retrieved chunk (useful for debugging/calibration).
        """
        if relevant_only:
            return self.retriever.retrieve_relevant(query=query, top_k=top_k)

        return self.retriever.retrieve(query=query, top_k=top_k)

    def retrieve_context_text(
        self,
        query: str,
        top_k: int = 5,
        separator: str = "\n\n---\n\n",
    ) -> str:
        """
        Convenience method: returns retrieved chunks joined into a single
        string, ready to drop straight into an LLM prompt.

        Returns "" (empty string) if no relevant chunks were found —
        this is an intentional, explicit signal. Do not treat an empty
        string as "no context needed"; it means retrieval found nothing
        trustworthy for this query, and callers (e.g. QuestionGenerator)
        must handle that case rather than silently formatting it into
        a prompt as if it were real grounding.
        """
        results = self.retrieve_context(query=query, top_k=top_k)
        if not results:
            return ""
        return separator.join(r["document"] for r in results)

    def stats(self) -> dict:
        return {
            "total_chunks": self.vector_store.count(),
            "collection_name": self.vector_store.collection_name,
        }