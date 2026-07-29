from backend.app.rag.loader import PDFLoader
from backend.app.rag.chunker import TextChunker
from backend.app.rag.embeddings import EmbeddingGenerator
from backend.app.rag.vector_store import VectorStore


def main():

    print("=" * 60)
    print("Loading PDF...")
    print("=" * 60)

    loader = PDFLoader(
        "knowledge_base/books/hundred_page_ml_book.pdf"
    )

    text = loader.load_pdf()

    print("PDF Loaded")

    print("=" * 60)
    print("Chunking...")
    print("=" * 60)

    chunker = TextChunker()

    chunks = chunker.split_text(text)

    print(f"Chunks Created : {len(chunks)}")

    print("=" * 60)
    print("Generating Embeddings...")
    print("=" * 60)

    embedding_generator = EmbeddingGenerator()

    embeddings = embedding_generator.generate_embeddings(chunks)

    print(f"Embeddings Generated : {len(embeddings)}")

    print("=" * 60)
    print("Saving to ChromaDB...")
    print("=" * 60)

    vector_store = VectorStore()

    # Remove old data
    try:
        vector_store.delete_collection()
    except Exception:
        pass

    vector_store = VectorStore()

    vector_store.add_documents(
        chunks=chunks,
        embeddings=embeddings
    )

    print("Saved Successfully!")

    print()

    print("Total Stored Chunks : ", vector_store.count())


if __name__ == "__main__":
    main()