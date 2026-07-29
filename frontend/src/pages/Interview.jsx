import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import PipelineStepper from "../components/PipelineStepper";
import QuestionBox from "../components/QuestionBox";
import AnswerForm from "../components/AnswerForm";
import { submitAnswer } from "../services/interviewService";

const TOTAL_QUESTIONS = 5;

export default function Interview() {
  const location = useLocation();
  const navigate = useNavigate();
  const state = location.state;

  const [question, setQuestion] = useState(state?.question);
  const [questionNumber, setQuestionNumber] = useState(state?.questionNumber || 1);
  const [loading, setLoading] = useState(false);
  const [feedback, setFeedback] = useState(null);

  if (!state || !question) {
    navigate("/");
    return null;
  }

  async function handleAnswer(answerText) {
    setLoading(true);
    setFeedback(null);
    try {
      const result = await submitAnswer(state.sessionId, question.question_id, answerText);
      setFeedback({ score: result.score, feedback: result.feedback });

      if (result.interview_complete) {
        setTimeout(() => {
          navigate("/result", {
            state: {
              overall_score: result.overall_score,
              strengths: result.strengths,
              weaknesses: result.weaknesses,
              recommendation: result.recommendation,
              summary: result.summary,
            },
          });
        }, 1100);
      } else {
        setTimeout(() => {
          setQuestion(result.next_question);
          setQuestionNumber((n) => n + 1);
          setFeedback(null);
        }, 1100);
      }
    } catch (err) {
      setFeedback({ score: null, feedback: "Could not evaluate that answer. Please try again." });
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <PipelineStepper current="interview" />
      <div className="page-content">
        <div className="progress-track">
          <div
            className="progress-fill"
            style={{ width: `${(questionNumber / TOTAL_QUESTIONS) * 100}%` }}
          />
        </div>

        <QuestionBox
          questionNumber={questionNumber}
          total={TOTAL_QUESTIONS}
          questionText={question.question_text}
          querySkill={question.query_used}
        />

        <div className="panel">
          <AnswerForm key={question.question_id} onSubmit={handleAnswer} loading={loading} />
          {feedback && (
            <div className="feedback-banner">
              {feedback.score !== null && (
                <span className="feedback-score">SCORE {feedback.score}/10</span>
              )}
              <p>{feedback.feedback}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}