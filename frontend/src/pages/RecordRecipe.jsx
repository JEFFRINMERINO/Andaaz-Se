import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertCircle,
  ArrowRight,
  CloudUpload,
  Loader2,
  Mic,
  RotateCcw,
  Square,
  Upload,
} from "lucide-react";
import { fetchAudioStatus, uploadAudioWithProgress } from "../api/client";
import DemoFallbackPanel from "../components/DemoFallbackPanel";
import { SUPPORTED_LANGUAGES } from "../constants/languages";
import { useWorkflow } from "../context/useWorkflow";

function pickRecorderMimeType() {
  if (typeof MediaRecorder === "undefined") return "";
  const candidates = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4"];
  return candidates.find((type) => MediaRecorder.isTypeSupported(type)) || "";
}

function formatDuration(seconds) {
  const mins = String(Math.floor(seconds / 60)).padStart(2, "0");
  const secs = String(seconds % 60).padStart(2, "0");
  return `${mins}:${secs}`;
}

export default function RecordRecipe() {
  const navigate = useNavigate();
  const { startFromAudioJob } = useWorkflow();

  const [languageCode, setLanguageCode] = useState("en-IN");
  const [recipeNameHint, setRecipeNameHint] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [audioBlob, setAudioBlob] = useState(null);
  const [audioUrl, setAudioUrl] = useState("");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [pollingStatus, setPollingStatus] = useState("");
  const [error, setError] = useState("");
  const [fallbackState, setFallbackState] = useState(null);

  const mediaRecorderRef = useRef(null);
  const streamRef = useRef(null);
  const chunksRef = useRef([]);
  const timerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
      }
      if (audioUrl) URL.revokeObjectURL(audioUrl);
    };
  }, [audioUrl]);

  const startRecording = async () => {
    setError("");
    setFallbackState(null);

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setError(
        "Audio recording is not supported in this browser. Please upload an audio file instead."
      );
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;
      chunksRef.current = [];

      const mimeType = pickRecorderMimeType();
      const recorder = mimeType
        ? new MediaRecorder(stream, { mimeType })
        : new MediaRecorder(stream);

      recorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const finalType = recorder.mimeType || "audio/webm";
        const blob = new Blob(chunksRef.current, { type: finalType });
        if (audioUrl) URL.revokeObjectURL(audioUrl);
        setAudioBlob(blob);
        setAudioUrl(URL.createObjectURL(blob));
        stream.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      };

      mediaRecorderRef.current = recorder;
      recorder.start(250);
      setIsRecording(true);
      setSeconds(0);
      timerRef.current = setInterval(() => {
        setSeconds((prev) => prev + 1);
      }, 1000);
    } catch (err) {
      setError(
        err?.name === "NotAllowedError"
          ? "Microphone permission was denied. Allow microphone access or use Upload Audio / Demonstration Transcript."
          : `Could not access microphone: ${err?.message || "Unknown error"}`
      );
    }
  };

  const stopRecording = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    setIsRecording(false);
  };

  const resetRecording = () => {
    if (audioUrl) URL.revokeObjectURL(audioUrl);
    setAudioBlob(null);
    setAudioUrl("");
    setSeconds(0);
    setUploadProgress(0);
    setPollingStatus("");
    setError("");
    setFallbackState(null);
  };

  const pollUntilDone = async (jobId, initialS3Key) => {
    setPollingStatus("Checking Amazon Transcribe status...");
    for (let attempt = 0; attempt < 20; attempt += 1) {
      await new Promise((resolve) => setTimeout(resolve, 2000));
      const job = await fetchAudioStatus(jobId);
      if (job.status === "transcribed") {
        startFromAudioJob({ ...job, recipe_name_hint: recipeNameHint.trim() });
        navigate("/transcript-review");
        return;
      }
      if (job.status === "failed") {
        setFallbackState({
          jobId: job.job_id,
          s3Key: job.s3_key || initialS3Key,
          awsErrorReason: job.failure_reason,
        });
        setPollingStatus("");
        return;
      }
    }
    setPollingStatus("Transcription is still in progress. You can check again or use demo fallback.");
    setFallbackState({
      jobId,
      s3Key: initialS3Key,
      awsErrorReason: "Transcription did not complete within the polling window.",
    });
  };

  const handleUploadRecording = async () => {
    if (!audioBlob) return;
    setUploading(true);
    setUploadProgress(0);
    setError("");
    setFallbackState(null);
    setPollingStatus("");

    const ext = audioBlob.type.includes("ogg")
      ? ".ogg"
      : audioBlob.type.includes("mp4")
        ? ".m4a"
        : ".webm";
    const file = new File([audioBlob], `recorded_recipe_${Date.now()}${ext}`, {
      type: audioBlob.type || "audio/webm",
    });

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
        setFallbackState({
          jobId: job.job_id,
          s3Key: job.s3_key,
          awsErrorReason: job.failure_reason,
        });
      }
    } catch (err) {
      const detail = err?.detail;
      if (detail && typeof detail === "object" && detail.job_id && detail.demo_fallback_available) {
        setFallbackState({
          jobId: detail.job_id,
          s3Key: detail.s3_key,
          awsErrorReason: detail.failure_reason || detail.message,
        });
      } else {
        setError(err.message || "Could not upload recorded audio.");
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
            <Mic size={14} /> VOICE CAPTURE
          </span>
          <h1>Record a family recipe</h1>
          <p>
            Record spoken cooking instructions in your preferred language. Recorded audio is
            uploaded to Amazon S3 and sent to Amazon Transcribe (with demonstration fallback if
            Transcribe is unsubscribed).
          </p>
        </div>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => navigate("/upload")}
        >
          <Upload size={16} /> Upload File Instead
        </button>
      </div>

      <div className="two-col-grid">
        <div className="card">
          <h2 className="card-title">1. Recording details</h2>
          <p className="card-subtitle">
            Select the spoken language so AI extraction preserves the exact regional script and
            quantity expressions.
          </p>

          <div className="field-group">
            <label className="field-label" htmlFor="record-language">
              Spoken Language
            </label>
            <select
              id="record-language"
              className="select"
              value={languageCode}
              onChange={(e) => setLanguageCode(e.target.value)}
              disabled={isRecording || uploading}
            >
              {SUPPORTED_LANGUAGES.map((lang) => (
                <option key={lang.code} value={lang.code}>
                  {lang.name} — {lang.nativeName} ({lang.code})
                </option>
              ))}
            </select>
          </div>

          <div className="field-group">
            <label className="field-label" htmlFor="record-recipe-name">
              Recipe Name (Optional)
            </label>
            <input
              id="record-recipe-name"
              type="text"
              className="input"
              value={recipeNameHint}
              onChange={(e) => setRecipeNameHint(e.target.value)}
              placeholder="Leave blank to let Qwen extract from transcript"
              disabled={uploading}
            />
          </div>
        </div>

        <div className="card">
          <h2 className="card-title">2. Microphone capture</h2>
          <p className="card-subtitle">
            Speak naturally—including approximate terms like “a pinch”, “கொஞ்சம்”, or “स्वादानुसार”.
          </p>

          <div className={`recorder-box ${isRecording ? "recording" : ""}`}>
            {isRecording && (
              <div className="recording-pulse">
                <span className="pulse-dot" /> Recording live audio...
              </div>
            )}
            <div className="record-timer">{formatDuration(seconds)}</div>

            {!isRecording && !audioBlob && (
              <button
                type="button"
                className="primary-btn"
                onClick={startRecording}
                disabled={uploading}
              >
                <Mic size={17} /> Start Recording
              </button>
            )}

            {isRecording && (
              <button type="button" className="danger-btn" onClick={stopRecording}>
                <Square size={16} /> Stop Recording
              </button>
            )}

            {!isRecording && audioBlob && (
              <>
                <audio controls src={audioUrl} style={{ width: "100%" }} />
                <div style={{ display: "flex", flexWrap: "wrap", gap: 10, justifyContent: "center" }}>
                  <button
                    type="button"
                    className="secondary-btn"
                    onClick={resetRecording}
                    disabled={uploading}
                  >
                    <RotateCcw size={15} /> Re-record
                  </button>
                  <button
                    type="button"
                    className="primary-btn"
                    onClick={handleUploadRecording}
                    disabled={uploading}
                  >
                    {uploading ? (
                      <>
                        <Loader2 size={16} className="spin" /> Uploading...
                      </>
                    ) : (
                      <>
                        <CloudUpload size={16} /> Upload & Transcribe
                      </>
                    )}
                  </button>
                </div>
              </>
            )}
          </div>

          {uploading && (
            <div style={{ marginTop: 14 }}>
              <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13 }}>
                <span>Uploading audio to backend / S3...</span>
                <strong>{uploadProgress}%</strong>
              </div>
              <div className="progress-track">
                <div className="progress-fill" style={{ width: `${uploadProgress}%` }} />
              </div>
            </div>
          )}

          {pollingStatus && (
            <div className="alert alert-info" style={{ marginTop: 14 }}>
              <Loader2 size={17} className="spin" />
              <span>{pollingStatus}</span>
            </div>
          )}

          {error && (
            <div className="alert alert-error" style={{ marginTop: 14 }}>
              <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <div>
                <div>{error}</div>
                <button
                  type="button"
                  className="text-btn"
                  style={{ marginTop: 8, padding: 0 }}
                  onClick={() => navigate("/transcript-review")}
                >
                  Open Transcript / Demo Studio instead <ArrowRight size={14} />
                </button>
              </div>
            </div>
          )}
        </div>
      </div>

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
