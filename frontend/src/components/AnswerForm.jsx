import { useState } from "react";
import { Send, Loader2 } from "lucide-react";

export default function AnswerForm({ onSubmit, loading }) {
  const [answer, setAnswer] = useState("");

  function handleSubmit(e) {
    e.preventDefault();
    if (!answer.trim()) return;
    onSubmit(answer);
    setAnswer("");
  }

  return (
    <form className="answer-form" onSubmit={handleSubmit}>
      <textarea
        className="answer-textarea"
        placeholder="Type your answer here…"
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        rows={6}
        disabled={loading}
      />
      <button className="btn-primary" type="submit" disabled={loading || !answer.trim()}>
        {loading ? (
          <><Loader2 className="spin" size={16} /> Evaluating…</>
        ) : (
          <>Submit answer <Send size={15} /></>
        )}
      </button>
    </form>
  );
}