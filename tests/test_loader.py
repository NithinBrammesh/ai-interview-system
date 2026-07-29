from backend.app.rag.loader import PDFLoader


def main():

    pdf_path = "knowledge_base/books/hundred_page_ml_book.pdf"

    loader = PDFLoader(pdf_path)

    text = loader.load_pdf()

    print("=" * 60)
    print("PDF Loaded Successfully")
    print("=" * 60)

    print(f"\nTotal Characters : {len(text)}")

    print("\nFirst 1000 Characters:\n")

    print(text[:1000])


if __name__ == "__main__":
    main()