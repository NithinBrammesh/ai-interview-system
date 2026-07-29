import { useState } from "react";
import { User, Mail, Phone, Briefcase, UploadCloud, FileCheck2, Loader2, ArrowRight } from "lucide-react";

const ROLES = ["Backend Engineer", "AI/ML Engineer", "Full Stack Engineer"];

export default function ResumeForm({ onSubmit, loading }) {
  const [file, setFile] = useState(null);
  const [fileName, setFileName] = useState("");
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [role, setRole] = useState(ROLES[0]);

  function handleFileChange(e) {
    const selected = e.target.files[0];
    setFile(selected || null);
    setFileName(selected ? selected.name : "");
  }

  function handleSubmit(e) {
    e.preventDefault();
    if (!file) return;
    onSubmit({ file, name, email, phone, role });
  }

  return (
    <form className="resume-form" onSubmit={handleSubmit}>
      <div className="form-row">
        <label className="field">
          <span className="field-label"><User size={13} /> Full name</span>
          <input className="field-input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Nithin B" />
        </label>
        <label className="field">
          <span className="field-label"><Mail size={13} /> Email</span>
          <input className="field-input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@example.com" />
        </label>
      </div>

      <div className="form-row">
        <label className="field">
          <span className="field-label"><Phone size={13} /> Phone (optional)</span>
          <input className="field-input" value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="9876543210" />
        </label>
        <label className="field">
          <span className="field-label"><Briefcase size={13} /> Target role</span>
          <select className="field-input" value={role} onChange={(e) => setRole(e.target.value)}>
            {ROLES.map((r) => <option key={r} value={r}>{r}</option>)}
          </select>
        </label>
      </div>

      <label className={"dropzone" + (fileName ? " has-file" : "")}>
        <input type="file" accept="application/pdf" onChange={handleFileChange} hidden />
        {fileName ? <FileCheck2 size={18} color="#5EEAD4" /> : <UploadCloud size={18} color="#7C8798" />}
        <span className="dropzone-text">
          {fileName || "Drop your resume PDF, or click to browse"}
        </span>
      </label>

      <button className="btn-primary" type="submit" disabled={!file || loading}>
        {loading ? (
          <>
            <Loader2 className="spin" size={16} /> Analyzing resume…
          </>
        ) : (
          <>
            Start interview <ArrowRight size={16} />
          </>
        )}
      </button>
    </form>
  );
}