import fitz
from pathlib import Path


class PDFLoader:
    """
    Responsible for reading a PDF and extracting all text.
    """

    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)

    def load_pdf(self) -> str:
        """
        Reads the PDF and returns all extracted text as a single string.
        """

        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {self.pdf_path}")

        document = fitz.open(self.pdf_path)

        text = ""

        for page in document:
            text += page.get_text()

        document.close()

        return text