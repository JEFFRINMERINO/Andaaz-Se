import { AlertTriangle, Cloud, FileText } from "lucide-react";

export default function TranscriptSourceBadge({ job }) {
  if (!job) {
    return (
      <span className="badge badge-demo">
        <FileText size={12} /> Manual / Demo Transcript
      </span>
    );
  }

  if (job.is_mock === false && job.transcript_source === "aws_transcribe") {
    return (
      <span className="badge badge-aws">
        <Cloud size={12} /> AWS Transcribe
      </span>
    );
  }

  return (
    <span className="badge badge-demo">
      <AlertTriangle size={12} /> Demonstration Fallback (Not AWS Transcribed)
    </span>
  );
}
