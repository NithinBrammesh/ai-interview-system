from chromadb import PersistentClient
from chromadb.api.models.Collection import Collection


class VectorStore:
    """
    Handles all interactions with ChromaDB.
    """


    def __init__(
        self,
        db_path: str = "knowledge_base/vector_db",
        collection_name: str = "ml_knowledge_base"
    ):
        self.db_path = db_path
        self.collection_name = collection_name  # ADD THIS LINE

        self.client = PersistentClient(path=db_path)

        self.collection: Collection = self.client.get_or_create_collection(
            name=collection_name
        )


    def reset_collection(self) -> None:
        """
        Deletes and recreates the collection, leaving self.collection valid.
        """
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )



    def add_documents(
        self,
        chunks: list[str],
        embeddings: list[list[float]],
        source: str = "Machine Learning Book"
    ) -> None:
        """
        Store chunks and embeddings in ChromaDB.
        """

        ids = []
        metadatas = []

        for index in range(len(chunks)):
            ids.append(f"{source}_{index}")

            metadatas.append(
                {
                    "source": source,
                    "chunk": index
                }
            )

        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

    def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int = 5
    ) -> dict:
        """
        Search for similar chunks.
        """

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        return results

    def count(self) -> int:
        """
        Return total number of stored chunks.
        """

        return self.collection.count()

    def delete_collection(self):
        """
        Delete the current collection.
        """

        self.client.delete_collection(
            self.collection.name
        )

    def reset_collection(self) -> None:
        """
        Deletes and recreates the collection, leaving self.collection valid.
        """
        try:
            self.client.delete_collection(self.collection_name)
        except Exception:
            pass

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )