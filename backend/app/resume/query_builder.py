class QueryBuilder:
    """
    Builds RAG search queries from a candidate's extracted skills
    and their selected role. This is what makes retrieval resume-aware
    instead of generic/templated.
    """

    # Skills prioritized per role, only used if they're actually on
    # the candidate's resume.
    ROLE_SKILL_PRIORITY = {
        "backend engineer": [
            "kafka", "apache kafka", "redis", "docker", "microservices",
            "rest api", "distributed systems", "system design",
            "sql", "spring boot", "event-driven architecture",
        ],
        "ai/ml engineer": [
            "machine learning", "deep learning", "nlp", "pandas",
            "numpy", "tensorflow", "pytorch",
        ],
    }

    def build_queries(
        self,
        skills: list[str],
        role: str,
        max_queries: int = 5,
    ) -> list[str]:
        """
        Returns a list of natural-language queries suitable for
        RAGPipeline.retrieve_context(), ordered by relevance to the role.
        """
        role_key = role.strip().lower()
        priority_skills = self.ROLE_SKILL_PRIORITY.get(role_key, [])

        # Skills matching the role's priority list come first,
        # then any remaining resume skills fill the rest.
        matched = [s for s in priority_skills if s in skills]
        remaining = [s for s in skills if s not in matched]

        ordered_skills = (matched + remaining)[:max_queries]

        if not ordered_skills:
            # Fallback: no matched skills at all - use role name itself
            # so retrieval still returns something reasonable.
            return [f"Core concepts for {role}"]

        return [f"Explain {skill}" for skill in ordered_skills]


    def build_queries_with_skills(
        self,
        skills: list[str],
        role: str,
        max_queries: int = 5,
    ) -> list[tuple[str | None, str]]:
        """
        Same logic as build_queries(), but returns (skill, query) pairs
        so callers can track exactly which skill each query targeted.
        """
        role_key = role.strip().lower()
        priority_skills = self.ROLE_SKILL_PRIORITY.get(role_key, [])

        matched = [s for s in priority_skills if s in skills]
        remaining = [s for s in skills if s not in matched]
        ordered_skills = (matched + remaining)[:max_queries]

        if not ordered_skills:
            return [(None, f"Core concepts for {role}")]

        return [(skill, f"Explain {skill}") for skill in ordered_skills]