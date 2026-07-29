from langchain_text_splitters import RecursiveCharacterTextSplitter


class TextChunker:
    """
    Responsible for splitting large text into smaller chunks.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                ""
            ]
        )

    def split_text(self, text: str) -> list[str]:
        """
        Splits text into chunks.
        """

        return self.text_splitter.split_text(text)