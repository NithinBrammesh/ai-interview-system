from backend.app.rag.loader import PDFLoader
from backend.app.rag.chunker import TextChunker
from backend.app.rag.embeddings import EmbeddingGenerator


def main():

    loader = PDFLoader(
        "knowledge_base/books/hundred_page_ml_book.pdf"
    )

    text = loader.load_pdf()

    chunker = TextChunker()

    chunks = chunker.split_text(text)

    embedding_generator = EmbeddingGenerator()

    embedding = embedding_generator.generate_embedding(chunks[0])

    print("=" * 60)
    print("Embedding Generated Successfully")
    print("=" * 60)

    print(f"Vector Length : {len(embedding)}")

    print("\nFirst 10 Values:\n")

    print(embedding[:10])


if __name__ == "__main__":
    main()