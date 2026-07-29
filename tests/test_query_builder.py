from backend.app.resume.query_builder import QueryBuilder


def test_prioritizes_role_relevant_skills():
    builder = QueryBuilder()
    skills = ["python", "kafka", "html", "redis", "css"]

    queries = builder.build_queries(skills, role="Backend Engineer", max_queries=3)

    assert len(queries) == 3
    # kafka and redis should come before html/css since they're
    # backend-engineer priority skills
    assert "Explain kafka" in queries
    assert "Explain redis" in queries


def test_falls_back_when_no_skills_match():
    builder = QueryBuilder()
    queries = builder.build_queries([], role="Backend Engineer")

    assert len(queries) == 1
    assert "Backend Engineer" in queries[0]


def test_respects_max_queries_limit():
    builder = QueryBuilder()
    skills = ["python", "java", "kafka", "redis", "docker", "sql", "aws"]

    queries = builder.build_queries(skills, role="Backend Engineer", max_queries=2)

    assert len(queries) == 2


def test_unknown_role_still_returns_queries_from_resume_skills():
    builder = QueryBuilder()
    skills = ["python", "kafka"]

    queries = builder.build_queries(skills, role="Some Random Role")

    assert len(queries) == 2
    assert all(q.startswith("Explain") for q in queries)