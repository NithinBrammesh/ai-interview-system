from typing import Optional

from backend.app.rag.embeddings import EmbeddingGenerator
from backend.app.rag.vector_store import VectorStore

# Chroma's default distance metric is cosine distance (lower = more similar).
# Calibrated against real data: genuine matches clustered at 0.478-0.938,
# irrelevant matches clustered at 1.56-1.65. 1.1 sits cleanly in the gap.
DEFAULT_DISTANCE_THRESHOLD = 1.1


class Retriever:
    """
    Retrieves the most relevant chunks from ChromaDB
    using semantic similarity search.
    """

    def __init__(
        self,
        db_path: str = "knowledge_base/vector_db",
        collection_name: str = "ml_knowledge_base",
        model_name: str = "all-MiniLM-L6-v2",
        embedding_generator: Optional[EmbeddingGenerator] = None,
        vector_store: Optional[VectorStore] = None,
        distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
    ):
        self.embedding_generator = embedding_generator or EmbeddingGenerator(model_name)
        self.vector_store = vector_store or VectorStore(
            db_path=db_path,
            collection_name=collection_name
        )
        self.distance_threshold = distance_threshold

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        query_embedding = self.embedding_generator.generate_embedding(query)

        results = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        retrieved_chunks = []
        for document, metadata, distance in zip(documents, metadatas, distances):
            retrieved_chunks.append({
                "document": document,
                "metadata": metadata,
                "distance": distance,
                "is_relevant": distance <= self.distance_threshold,
            })

        return retrieved_chunks

    def retrieve_relevant(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Same as retrieve(), but filters out chunks below the relevance
        threshold. Use this wherever context needs to be trusted
        (e.g. feeding into question generation) rather than just inspected.
        Can legitimately return an empty list — that's the point.
        """
        chunks = self.retrieve(query, top_k=top_k)
        return [c for c in chunks if c["is_relevant"]]