from backend.app.resume.query_builder import QueryBuilder
from backend.app.rag.pipeline import RAGPipeline
from backend.app.ai.question_generator import QuestionGenerator
from backend.app.repositories.question_repository import QuestionRepository


class QuestionService:
    def __init__(
        self,
        db,
        pipeline: RAGPipeline = None,
        question_generator: QuestionGenerator = None,
    ):
        self.question_repo = QuestionRepository(db)
        self.query_builder = QueryBuilder()
        self.pipeline = pipeline or RAGPipeline()
        self.question_generator = question_generator or QuestionGenerator()

    def generate_and_save_question(
            self,
            session_id: int,
            question_number: int,
            skills: list[str],
            role: str,
            asked_skills: list[str] = None,
        ) -> dict:
            asked_skills = asked_skills or []
            remaining_skills = [s for s in skills if s not in asked_skills] or skills

            query_pairs = self.query_builder.build_queries_with_skills(
                remaining_skills, role=role, max_queries=5
            )

            context = ""
            used_query = None
            used_skill = None
            for skill, query in query_pairs:
                candidate_context = self.pipeline.retrieve_context_text(query, top_k=3)
                if candidate_context:
                    context = candidate_context
                    used_query = query
                    used_skill = skill
                    break

            if not context:
                used_query = f"Core concepts for {role}"
                used_skill = None
                context = self.pipeline.retrieve_context_text(used_query, top_k=3)

            # Question is grounded in the single skill that was actually
            # retrieved for - not the whole remaining list - so tracking
            # "what's been asked" stays accurate.
            topic_skills = [used_skill] if used_skill else remaining_skills

            generated = self.question_generator.generate_question(
                skills=topic_skills,
                role=role,
                context=context,
            )

            question = self.question_repo.save_question(
                session_id=session_id,
                question_number=question_number,
                question_text=generated["question"],
                source_skill=generated["source_skills"],
                source_context=generated["source_context"],
            )

            return {
                "question_id": question.id,
                "question_text": question.question_text,
                "query_used": used_query,
            }