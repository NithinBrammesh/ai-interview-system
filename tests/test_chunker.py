from backend.app.rag.loader import PDFLoader
from backend.app.rag.chunker import TextChunker


def main():

    pdf_path = "knowledge_base/books/hundred_page_ml_book.pdf"

    loader = PDFLoader(pdf_path)
    text = loader.load_pdf()

    chunker = TextChunker()

    chunks = chunker.split_text(text)

    print("=" * 60)
    print("Chunking Successful")
    print("=" * 60)

    print(f"\nTotal Chunks : {len(chunks)}")

    print("\nFirst Chunk:\n")
    print(chunks[0])

    print("\n" + "=" * 60)

    print("\nSecond Chunk:\n")
    print(chunks[1])


if __name__ == "__main__":
    main()