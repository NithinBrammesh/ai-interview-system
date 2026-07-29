import re

from backend.app.rag.loader import PDFLoader


# A starter skill vocabulary. Expand this list as needed —
# it's intentionally simple (keyword matching) for now.
KNOWN_SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c",
    "react", "node.js", "flask", "fastapi", "django", "spring boot",
    "hibernate", "jpa", "express.js",
    "kafka", "apache kafka", "redis", "apache flink", "pyflink",
    "docker", "docker compose", "kubernetes",
    "mysql", "postgresql", "mongodb", "sqlite",
    "aws", "ec2", "s3", "gcp", "azure",
    "git", "github actions", "ci/cd", "linux",
    "rest api", "restful", "graphql", "microservices",
    "jwt", "rbac", "role based access control",
    "server-sent events", "sse", "node-red",
    "event-driven architecture", "distributed systems",
    "machine learning", "deep learning", "nlp",
    "pandas", "numpy", "tensorflow", "pytorch",
    "sql", "html", "css", "next.js",
    "chromadb", "langchain", "data structures", "algorithms",
    "system design", "oops", "object-oriented programming",
]


class ResumeParser:
    """
    Extracts raw text and basic structured information from a
    candidate's resume PDF.
    """

    def __init__(self, resume_path: str):
        self.loader = PDFLoader(resume_path)

    def extract_text(self) -> str:
        """
        Returns the full raw text extracted from the resume.
        """
        return self.loader.load_pdf()

    def extract_skills(self, text: str = None) -> list[str]:
        """
        Keyword-matches known skills against the resume text.
        Case-insensitive, returns unique matches in the order
        they appear in KNOWN_SKILLS.
        """
        if text is None:
            text = self.extract_text()

        text_lower = text.lower()
        found_skills = []

        for skill in KNOWN_SKILLS:
            # word-boundary-safe match so "c" doesn't match inside "react"
            pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
            if re.search(pattern, text_lower):
                found_skills.append(skill)

        return found_skills

    def extract_email(self, text: str = None) -> str | None:
        if text is None:
            text = self.extract_text()

        match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        return match.group(0) if match else None

    def extract_phone(self, text: str = None) -> str | None:
        if text is None:
            text = self.extract_text()

        match = re.search(r"(\+?\d{1,3}[\s-]?)?\d{10}", text)
        return match.group(0) if match else None

    def parse(self) -> dict:
        """
        Runs full parsing and returns a structured profile dict.
        """
        text = self.extract_text()

        return {
            "raw_text": text,
            "skills": self.extract_skills(text),
            "email": self.extract_email(text),
            "phone": self.extract_phone(text),
        }