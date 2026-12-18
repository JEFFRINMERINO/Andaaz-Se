import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  FileText,
  Loader2,
  RotateCcw,
  Sparkles,
} from "lucide-react";
import {
  fetchAudioPlayback,
  fetchDemoSamples,
  generateRecipeWithValidation,
  resolvePlaybackUrl,
} from "../api/client";
import TranscriptSourceBadge from "../components/TranscriptSourceBadge";
import { SUPPORTED_LANGUAGES } from "../constants/languages";
import { useWorkflow } from "../context/useWorkflow";

export default function TranscriptReview() {
  const navigate = useNavigate();
  const { audioJob, setGeneratedResult } = useWorkflow();

  const [languageCode, setLanguageCode] = useState(
    audioJob?.language_code || "en-IN"
  );
  const [recipeNameHint, setRecipeNameHint] = useState(
    audioJob?.recipe_name_hint || ""
  );
  const [transcript, setTranscript] = useState(audioJob?.transcript || "");
  const [samples, setSamples] = useState([]);
  const [loadingSamples, setLoadingSamples] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState("");
  const [playbackUrl, setPlaybackUrl] = useState("");

  useEffect(() => {
    let active = true;
    fetchDemoSamples()
      .then((data) => {
        if (active) setSamples(data.samples || []);
      })
      .catch(() => {
        if (active) setSamples([]);
      })
      .finally(() => {
        if (active) setLoadingSamples(false);
      });
    if (audioJob?.job_id) {
      fetchAudioPlayback(audioJob.job_id)
        .then((pb) => {
          if (active && pb?.playback_url) {
            setPlaybackUrl(resolvePlaybackUrl(pb.playback_url));
          }
        })
        .catch(() => {});
    }
    return () => {
      active = false;
    };
  }, [audioJob?.job_id]);

  const handleLoadSample = (sample) => {
    setLanguageCode(sample.language_code);
    setTranscript(sample.transcript);
    setRecipeNameHint(sample.recipe_name || "");
    setError("");
  };

  const handleExtract = async (event) => {
    event.preventDefault();
    if (!transcript.trim()) {
      setError("Transcript cannot be empty. Enter a transcript or load a sample.");
      return;
    }

    setGenerating(true);
    setError("");

    try {
      const result = await generateRecipeWithValidation({
        transcript: transcript.trim(),
        languageCode,
        recipeName: recipeNameHint.trim() || "Unknown Recipe",
        audioReference: audioJob?.job_id || null,
      });

      setGeneratedResult(result);
      navigate("/recipe-review");
    } catch (err) {
      setError(
        err.message ||
          "Could not extract recipe. Ensure the FastAPI backend and Ollama (qwen2.5:3b) are running."
      );
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <FileText size={14} /> TRANSCRIPT REVIEW
          </span>
          <h1>Review original transcript</h1>
          <p>
            Verify the spoken transcript before sending it to Qwen 2.5 3B. Original script and
            approximate expressions are preserved without inventing quantities.
          </p>
        </div>
        <TranscriptSourceBadge job={audioJob} />
      </div>

      {audioJob && (
        <div className="alert alert-info">
          <CheckCircle2 size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>Linked Audio Job:</strong> <code>{audioJob.job_id}</code> · File:{" "}
            <code>{audioJob.filename}</code>
            {audioJob.s3_key && (
              <>
                {" "}
                · S3 Key: <code>{audioJob.s3_key}</code>
              </>
            )}
            {audioJob.aws_failure_reason && (
              <div style={{ marginTop: 4, fontSize: 12.5 }}>
                AWS Transcribe note: {audioJob.aws_failure_reason}
              </div>
            )}
            {playbackUrl && (
              <audio
                controls
                src={playbackUrl}
                style={{ width: "100%", marginTop: 10 }}
              />
            )}
          </div>
        </div>
      )}

      <div className="review-layout">
        <div className="card">
          <h2 className="card-title">
            <Sparkles size={18} /> Multilingual Samples
          </h2>
          <p className="card-subtitle">
            Demonstration samples (not from AWS Transcribe) to test Qwen 2.5 3B extraction in
            English, Tamil, and Hindi.
          </p>

          {loadingSamples ? (
            <p className="field-hint">
              <Loader2 size={14} className="spin" /> Loading samples...
            </p>
          ) : samples.length === 0 ? (
            <p className="field-hint">No sample transcripts available.</p>
          ) : (
            <div className="sample-list">
              {samples.map((sample) => (
                <button
                  type="button"
                  key={sample.id}
                  className="sample-item"
                  onClick={() => handleLoadSample(sample)}
                >
                  <strong>
                    {sample.title} ({sample.language_code})
                  </strong>
                  <span>{sample.transcript}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <form className="card" onSubmit={handleExtract}>
          <h2 className="card-title">Transcript & Language Settings</h2>
          <p className="card-subtitle">
            Ensure the selected language matches the transcript script.
          </p>

          <div className="two-col-grid">
            <div className="field-group">
              <label className="field-label" htmlFor="review-language">
                Original Language
              </label>
              <select
                id="review-language"
                className="select"
                value={languageCode}
                onChange={(e) => setLanguageCode(e.target.value)}
                disabled={generating}
              >
                {SUPPORTED_LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.name} — {lang.nativeName} ({lang.code})
                  </option>
                ))}
              </select>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="review-recipe-name">
                Recipe Name Override (Optional)
              </label>
              <input
                id="review-recipe-name"
                type="text"
                className="input"
                value={recipeNameHint}
                onChange={(e) => setRecipeNameHint(e.target.value)}
                placeholder="Leave blank to extract automatically"
                disabled={generating}
              />
            </div>
          </div>

          <div className="field-group">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 8,
              }}
            >
              <label className="field-label" htmlFor="review-transcript">
                Original Spoken Transcript
              </label>
              {audioJob?.transcript && (
                <button
                  type="button"
                  className="ghost-btn btn-sm"
                  onClick={() => setTranscript(audioJob.transcript)}
                  disabled={generating}
                >
                  <RotateCcw size={13} /> Reset to job transcript
                </button>
              )}
            </div>
            <textarea
              id="review-transcript"
              className="textarea"
              rows={8}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Enter or paste the recipe explanation in English, Tamil, or Hindi..."
              disabled={generating}
            />
          </div>

          {error && (
            <div className="alert alert-error">
              <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
              <span>{error}</span>
            </div>
          )}

          <div style={{ display: "flex", flexWrap: "wrap", gap: 12, alignItems: "center" }}>
            <button type="submit" className="primary-btn" disabled={generating}>
              {generating ? (
                <>
                  <Loader2 size={17} className="spin" /> Extracting with Qwen 2.5 3B...
                </>
              ) : (
                <>
                  Extract Structured Recipe <ArrowRight size={17} />
                </>
              )}
            </button>
            <span className="field-hint">
              Runs Qwen 2.5 3B + ingredient reconciliation + evidence validation.
            </span>
          </div>
        </form>
      </div>
    </div>
  );
}
