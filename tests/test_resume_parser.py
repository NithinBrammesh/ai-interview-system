import pytest

from backend.app.resume.resume_parser import ResumeParser

RESUME_PATH = "uploads/resumes/sample_resume.pdf"


@pytest.fixture(scope="module")
def parser():
    return ResumeParser(RESUME_PATH)


def test_extract_text_returns_non_empty_string(parser):
    text = parser.extract_text()
    assert isinstance(text, str)
    assert len(text.strip()) > 0


def test_extract_skills_returns_list(parser):
    skills = parser.extract_skills()
    assert isinstance(skills, list)
    # not asserting specific skills since it depends on your resume content
    print("\nSkills found:", skills)


def test_extract_email_format(parser):
    email = parser.extract_email()
    if email is not None:
        assert "@" in email


def test_parse_returns_structured_profile(parser):
    profile = parser.parse()
    assert "raw_text" in profile
    assert "skills" in profile
    assert "email" in profile
    assert "phone" in profile
    assert isinstance(profile["skills"], list)