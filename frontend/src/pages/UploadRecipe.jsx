import { useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertCircle,
  ArrowRight,
  CloudUpload,
  FileAudio,
  Loader2,
  Mic,
  Upload,
} from "lucide-react";
import { fetchAudioStatus, uploadAudioWithProgress } from "../api/client";
import DemoFallbackPanel from "../components/DemoFallbackPanel";
import { SUPPORTED_LANGUAGES } from "../constants/languages";
import { useWorkflow } from "../context/useWorkflow";

const ALLOWED_EXTENSIONS = [".wav", ".mp3", ".m4a", ".ogg", ".webm"];
const MAX_BYTES = 20 * 1024 * 1024;

export default function UploadRecipe() {
  const navigate = useNavigate();
  const { startFromAudioJob } = useWorkflow();
  const fileInputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState("");
  const [dragging, setDragging] = useState(false);
  const [languageCode, setLanguageCode] = useState("en-IN");
  const [recipeNameHint, setRecipeNameHint] = useState("");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [statusMessage, setStatusMessage] = useState("");
  const [error, setError] = useState("");
  const [fallbackState, setFallbackState] = useState(null);

  const handleSelectedFile = (candidate) => {
    setError("");
    setFallbackState(null);
    if (!candidate) return;

    const name = candidate.name || "";
    const ext = name.includes(".") ? name.slice(name.lastIndexOf(".")).toLowerCase() : "";
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      setError(`Unsupported format (${ext || "unknown"}). Allowed: ${ALLOWED_EXTENSIONS.join(", ")}`);
      return;
    }
    if (candidate.size === 0) {
      setError("Selected audio file is empty.");
      return;
    }
    if (candidate.size > MAX_BYTES) {
      setError("Audio file exceeds the 20 MB limit.");
      return;
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setFile(candidate);
    setPreviewUrl(URL.createObjectURL(candidate));
    setUploadProgress(0);
  };

  const pollUntilDone = async (jobId, initialS3Key) => {
    setStatusMessage("Audio uploaded to S3. Checking Amazon Transcribe job status...");
    for (let attempt = 0; attempt < 20; attempt += 1) {
      await new Promise((resolve) => setTimeout(resolve, 2000));
      const job = await fetchAudioStatus(jobId);
      if (job.status === "transcribed") {
        startFromAudioJob({ ...job, recipe_name_hint: recipeNameHint.trim() });
        navigate("/transcript-review");
        return;
      }
      if (job.status === "failed") {
        setStatusMessage("");
        setFallbackState({
          jobId: job.job_id,
          s3Key: job.s3_key || initialS3Key,
          awsErrorReason: job.failure_reason,
        });
        return;
      }
    }
    setStatusMessage("");
    setFallbackState({
      jobId,
      s3Key: initialS3Key,
      awsErrorReason: "Transcription did not complete within the polling window.",
    });
  };

  const handleUpload = async (event) => {
    event.preventDefault();
    if (!file) {
      setError("Please select an audio file first.");
      return;
    }

    setUploading(true);
    setUploadProgress(0);
    setError("");
    setFallbackState(null);
    setStatusMessage("Uploading audio to FastAPI & Amazon S3...");

    try {
      const job = await uploadAudioWithProgress({
        file,
        languageCode,
        onProgress: setUploadProgress,
      });

      if (job.status === "transcribed") {
        startFromAudioJob({ ...job, recipe_name_hint: recipeNameHint.trim() });
        navigate("/transcript-review");
      } else if (job.status === "transcribing") {
        await pollUntilDone(job.job_id, job.s3_key);
      } else {
        setStatusMessage("");
        setFallbackState({
          jobId: job.job_id,
          s3Key: job.s3_key,
          awsErrorReason: job.failure_reason,
        });
      }
    } catch (err) {
      setStatusMessage("");
      const detail = err?.detail;
      if (detail && typeof detail === "object" && detail.job_id && detail.demo_fallback_available) {
        setFallbackState({
          jobId: detail.job_id,
          s3Key: detail.s3_key,
          awsErrorReason: detail.failure_reason || detail.message,
        });
      } else {
        setError(err.message || "Audio upload failed.");
      }
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <Upload size={14} /> AUDIO UPLOAD
          </span>
          <h1>Upload recipe audio</h1>
          <p>
            Upload an existing voice recording (.wav, .mp3, .m4a, .ogg, .webm, max 20 MB) to
            store in Amazon S3 and begin transcription.
          </p>
        </div>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => navigate("/record")}
        >
          <Mic size={16} /> Record Instead
        </button>
      </div>

      <form className="card" onSubmit={handleUpload}>
        <div className="two-col-grid">
          <div>
            <div className="field-group">
              <label className="field-label" htmlFor="upload-language">
                Spoken Language
              </label>
              <select
                id="upload-language"
                className="select"
                value={languageCode}
                onChange={(e) => setLanguageCode(e.target.value)}
                disabled={uploading}
              >
                {SUPPORTED_LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.name} — {lang.nativeName} ({lang.code})
                  </option>
                ))}
              </select>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="upload-recipe-name">
                Recipe Name (Optional)
              </label>
              <input
                id="upload-recipe-name"
                type="text"
                className="input"
                value={recipeNameHint}
                onChange={(e) => setRecipeNameHint(e.target.value)}
                placeholder="Leave blank to auto-extract from transcript"
                disabled={uploading}
              />
            </div>
          </div>

          <div>
            <div
              className={`dropzone ${dragging ? "dragging" : ""}`}
              onClick={() => fileInputRef.current?.click()}
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={(e) => {
                e.preventDefault();
                setDragging(false);
                handleSelectedFile(e.dataTransfer.files?.[0]);
              }}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  fileInputRef.current?.click();
                }
              }}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".wav,.mp3,.m4a,.ogg,.webm,audio/*"
                style={{ display: "none" }}
                onChange={(e) => handleSelectedFile(e.target.files?.[0])}
              />
              <FileAudio size={34} color="#a84e35" />
              <p style={{ margin: "10px 0 4px", fontWeight: 600 }}>
                {file ? file.name : "Click or drag an audio file here"}
              </p>
              <span className="field-hint">
                {file
                  ? `${(file.size / 1024).toFixed(1)} KB · Ready to upload`
                  : "Supports WAV, MP3, M4A, OGG, WEBM up to 20 MB"}
              </span>
            </div>

            {previewUrl && (
              <audio
                controls
                src={previewUrl}
                style={{ width: "100%", marginTop: 12 }}
              />
            )}
          </div>
        </div>

        {(uploading || uploadProgress > 0) && (
          <div style={{ marginTop: 16 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
              <span>{statusMessage || "Upload progress"}</span>
              <strong>{uploadProgress}%</strong>
            </div>
            <div className="progress-track">
              <div className="progress-fill" style={{ width: `${uploadProgress}%` }} />
            </div>
          </div>
        )}

        {error && (
          <div className="alert alert-error" style={{ marginTop: 16 }}>
            <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
            <div>
              <div>{error}</div>
              <button
                type="button"
                className="text-btn"
                style={{ marginTop: 8, padding: 0 }}
                onClick={() => navigate("/transcript-review")}
              >
                Continue in Transcript / Demo Studio <ArrowRight size={14} />
              </button>
            </div>
          </div>
        )}

        <div style={{ display: "flex", flexWrap: "wrap", gap: 12, marginTop: 18 }}>
          <button
            type="submit"
            className="primary-btn"
            disabled={!file || uploading}
          >
            {uploading ? (
              <>
                <Loader2 size={16} className="spin" /> Processing Audio...
              </>
            ) : (
              <>
                <CloudUpload size={17} /> Upload to S3 & Transcribe
              </>
            )}
          </button>
          <button
            type="button"
            className="ghost-btn"
            onClick={() => navigate("/transcript-review")}
            disabled={uploading}
          >
            Skip audio & enter transcript directly
          </button>
        </div>
      </form>

      {fallbackState && (
        <DemoFallbackPanel
          jobId={fallbackState.jobId}
          s3Key={fallbackState.s3Key}
          languageCode={languageCode}
          awsErrorReason={fallbackState.awsErrorReason}
          onFallbackReady={(updatedJob) => {
            startFromAudioJob({
              ...updatedJob,
              recipe_name_hint: recipeNameHint.trim(),
            });
            navigate("/transcript-review");
          }}
        />
      )}
    </div>
  );
}
