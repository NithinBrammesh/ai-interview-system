from sentence_transformers import SentenceTransformer


class EmbeddingGenerator:
    """
    Responsible for converting text chunks into vector embeddings.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def generate_embedding(self, text: str) -> list[float]:
        """
        Generate an embedding for a single text.
        """
        embedding = self.model.encode(text)

        return embedding.tolist()

    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for multiple text chunks.
        """
        embeddings = self.model.encode(texts)

        return embeddings.tolist()