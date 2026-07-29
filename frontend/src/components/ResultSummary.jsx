import { Trophy, TrendingUp, TrendingDown, HelpCircle, XCircle } from "lucide-react";

export default function ResultSummary({ result }) {
  const { overall_score, strengths, weaknesses, recommendation, summary } = result;

  const circumference = 2 * Math.PI * 52;
  const scorePercent = Math.max(0, Math.min(100, ((overall_score || 0) / 10) * 100));
  const dashLength = (scorePercent / 100) * circumference;

  const recConfig = {
    Hire: { cls: "is-hire", Icon: Trophy },
    Consider: { cls: "is-consider", Icon: HelpCircle },
  }[recommendation] || { cls: "is-no-hire", Icon: XCircle };

  const RecIcon = recConfig.Icon;

  return (
    <div className="result-summary">
      <div className="score-gauge">
        <svg viewBox="0 0 120 120" className="score-ring">
          <circle cx="60" cy="60" r="52" className="score-ring-track" />
          <circle
            cx="60" cy="60" r="52"
            className="score-ring-fill"
            style={{ strokeDasharray: `${dashLength} ${circumference}` }}
          />
        </svg>
        <div className="score-value">
          <span className="score-number">{overall_score?.toFixed(1)}</span>
          <span className="score-max">/10</span>
        </div>
      </div>

      <span className={`recommendation-badge ${recConfig.cls}`}>
        <RecIcon size={14} /> {recommendation}
      </span>

      <p className="summary-text">{summary}</p>

      <div className="result-grid">
        <div className="result-card is-strength">
          <span className="result-card-label"><TrendingUp size={13} /> Strengths</span>
          <p>{strengths}</p>
        </div>
        <div className="result-card is-weakness">
          <span className="result-card-label"><TrendingDown size={13} /> Weaknesses</span>
          <p>{weaknesses}</p>
        </div>
      </div>
    </div>
  );
}