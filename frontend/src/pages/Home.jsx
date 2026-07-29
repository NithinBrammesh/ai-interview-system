import { useState } from "react";
import { useNavigate } from "react-router-dom";
import PipelineStepper from "../components/PipelineStepper";
import ResumeForm from "../components/ResumeForm";
import { uploadResume, startInterview } from "../services/interviewService";

export default function Home() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function handleSubmit({ file, name, email, phone, role }) {
    setError("");
    setLoading(true);
    try {
      const uploadResult = await uploadResume({ file, name, email, phone });
      const startResult = await startInterview(uploadResult.candidate_id, role);

      navigate("/interview", {
        state: {
          sessionId: startResult.session_id,
          question: startResult.question,
          questionNumber: 1,
        },
      });
    } catch (err) {
      setError("Something went wrong. Make sure the backend is running on port 8000.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <PipelineStepper current="resume" />
      <div className="page-content">
        <div className="hero">
          <span className="hero-eyebrow">Resume-grounded technical interview</span>
          <h1 className="hero-title">Your resume writes<br />the interview.</h1>
          <p className="hero-subtitle">
            Upload a resume. The system extracts your skills, retrieves grounded
            technical context, and generates a live interview built specifically
            around what you actually know.
          </p>
        </div>
        <div className="panel">
          <ResumeForm onSubmit={handleSubmit} loading={loading} />
          {error && <p className="error-text">{error}</p>}
        </div>
      </div>
    </div>
  );
}