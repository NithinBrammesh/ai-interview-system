import { FileText, MessageSquareText, BarChart3, Check } from "lucide-react";

const STAGES = [
  { key: "resume", label: "Resume", Icon: FileText },
  { key: "interview", label: "Interview", Icon: MessageSquareText },
  { key: "report", label: "Report", Icon: BarChart3 },
];

export default function PipelineStepper({ current }) {
  const currentIndex = STAGES.findIndex((s) => s.key === current);

  return (
    <div className="pipeline">
      <div className="pipeline-brand">
        <span className="pipeline-dot" />
        AI Interview Engine
      </div>
      <div className="pipeline-stages">
        {STAGES.map((stage, index) => {
          const isDone = index < currentIndex;
          const isActive = index === currentIndex;
          const StageIcon = stage.Icon;

          return (
            <div
              key={stage.key}
              className={"pipeline-stage" + (isActive ? " is-active" : "") + (isDone ? " is-done" : "")}
            >
              <span className="pipeline-stage-icon-wrap">
                {isDone ? <Check size={12} /> : <StageIcon size={12} />}
              </span>
              <span className="pipeline-stage-label">{stage.label}</span>
              {index < STAGES.length - 1 && <span className="pipeline-stage-connector" />}
            </div>
          );
        })}
      </div>
    </div>
  );
}