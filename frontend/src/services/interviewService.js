import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

export async function uploadResume({ file, name, email, phone }) {
  const formData = new FormData();
  formData.append("file", file);
  if (name) formData.append("candidate_name", name);
  if (email) formData.append("candidate_email", email);
  if (phone) formData.append("candidate_phone", phone);

  const { data } = await api.post("/resume/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function startInterview(candidateId, role) {
  const { data } = await api.post("/interview/start", {
    candidate_id: candidateId,
    role,
  });
  return data;
}

export async function submitAnswer(sessionId, questionId, answerText) {
  const { data } = await api.post("/interview/answer", {
    session_id: sessionId,
    question_id: questionId,
    answer_text: answerText,
  });
  return data;
}

export async function getResult(sessionId) {
  const { data } = await api.get(`/interview/${sessionId}/result`);
  return data;
}

export default api;