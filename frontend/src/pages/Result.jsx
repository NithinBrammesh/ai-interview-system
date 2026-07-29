import { useLocation, useNavigate } from "react-router-dom";
import PipelineStepper from "../components/PipelineStepper";
import ResultSummary from "../components/ResultSummary";

export default function Result() {
  const location = useLocation();
  const navigate = useNavigate();
  const result = location.state;

  if (!result) {
    navigate("/");
    return null;
  }

  return (
    <div className="page">
      <PipelineStepper current="report" />
      <div className="page-content">
        <h1 className="hero-title">Interview report</h1>
        <div className="panel">
          <ResultSummary result={result} />
        </div>
        <button className="btn-secondary" onClick={() => navigate("/")}>
          Start another interview
        </button>
      </div>
    </div>
  );
}