import { Terminal } from "lucide-react";

export default function QuestionBox({ questionNumber, total, questionText, querySkill }) {
  return (
    <div className="question-box">
      <div className="question-meta">
        <span className="question-count">Q{questionNumber} / {total}</span>
        {querySkill && <span className="skill-tag">{querySkill}</span>}
      </div>
      <div className="question-text-wrap">
        <Terminal className="question-icon" size={16} />
        <p className="question-text">
          {questionText}
          <span className="cursor-blink" />
        </p>
      </div>
    </div>
  );
}