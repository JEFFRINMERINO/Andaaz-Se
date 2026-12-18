import { useEffect, useState } from "react";
import { AlertTriangle, ArrowRight, CheckCircle2, Cloud, Loader2, Sparkles } from "lucide-react";
import { fetchDemoSamples, submitDemoFallbackTranscript } from "../api/client";
import { getLanguageLabel } from "../constants/languages";

export default function DemoFallbackPanel({
  jobId,
  s3Key,
  languageCode,
  awsErrorReason,
  onFallbackReady,
}) {
  const [samples, setSamples] = useState([]);
  const [loadingSamples, setLoadingSamples] = useState(true);
  const [transcript, setTranscript] = useState("");
  const [sourceType, setSourceType] = useState("manual_entry");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchDemoSamples()
      .then((data) => {
        if (active) {
          setSamples(data.samples || []);
        }
      })
      .catch(() => {
        if (active) {
          setSamples([]);
        }
      })
      .finally(() => {
        if (active) {
          setLoadingSamples(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const languageSamples = samples.filter((s) => s.language_code === languageCode);
  const otherSamples = samples.filter((s) => s.language_code !== languageCode);

  const handleSelectSample = (sample) => {
    setTranscript(sample.transcript);
    setSourceType("demo_sample");
    setError("");
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!transcript.trim()) {
      setError("Please enter or choose a demonstration transcript before continuing.");
      return;
    }

    setSubmitting(true);
    setError("");
    try {
      const updatedJob = await submitDemoFallbackTranscript(
        jobId,
        transcript.trim(),
        sourceType
      );
      onFallbackReady(updatedJob);
    } catch (err) {
      setError(err.message || "Could not apply demonstration transcript.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card" style={{ marginTop: 20, borderColor: "#e6b87d" }}>
      <div className="alert alert-warn">
        <AlertTriangle size={20} style={{ flexShrink: 0, marginTop: 2 }} />
        <div>
          <strong>Amazon Transcribe Unavailable — Demonstration Fallback Active</strong>
          <div style={{ marginTop: 4 }}>
            {awsErrorReason ||
              "AWS Transcribe returned SubscriptionRequiredException for this account."}
          </div>
          {s3Key && (
            <div style={{ marginTop: 6, fontSize: 12.5, display: "flex", alignItems: "center", gap: 6 }}>
              <CheckCircle2 size={14} />
              <span>
                Your audio was safely stored in Amazon S3: <code>{s3Key}</code>
              </span>
            </div>
          )}
        </div>
      </div>

      <h3 className="card-title">
        <Sparkles size={18} /> Continue with Demonstration Transcript
      </h3>
      <p className="card-subtitle">
        This fallback is clearly marked as demonstration/manual text (never as an actual AWS
        transcription) so you can continue to transcript review and Qwen 2.5 3B recipe extraction.
      </p>

      {loadingSamples ? (
        <p className="field-hint">
          <Loader2 size={14} className="spin" /> Loading sample transcripts...
        </p>
      ) : (
        <div className="field-group">
          <span className="field-label">
            Load a sample transcript ({getLanguageLabel(languageCode)} shown first)
          </span>
          <div className="sample-list">
            {[...languageSamples, ...otherSamples].slice(0, 4).map((sample) => (
              <button
                type="button"
                key={sample.id}
                className="sample-item"
                onClick={() => handleSelectSample(sample)}
              >
                <strong>
                  {sample.title} · {sample.language_code}
                </strong>
                <span>{sample.transcript}</span>
              </button>
            ))}
          </div>
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="field-group">
          <label className="field-label" htmlFor="demo-fallback-transcript">
            Demonstration Transcript ({getLanguageLabel(languageCode)})
          </label>
          <textarea
            id="demo-fallback-transcript"
            className="textarea"
            rows={5}
            value={transcript}
            onChange={(e) => {
              setTranscript(e.target.value);
              setSourceType("manual_entry");
            }}
            placeholder="Enter or paste a cooking transcript in English, Tamil, or Hindi..."
          />
        </div>

        {error && (
          <div className="alert alert-error">
            <span>{error}</span>
          </div>
        )}

        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, alignItems: "center" }}>
          <button type="submit" className="primary-btn" disabled={submitting}>
            {submitting ? (
              <>
                <Loader2 size={16} className="spin" /> Preparing Review...
              </>
            ) : (
              <>
                Continue to Transcript Review <ArrowRight size={16} />
              </>
            )}
          </button>
          <span className="field-hint" style={{ display: "inline-flex", alignItems: "center", gap: 5 }}>
            <Cloud size={14} /> Audio Job ID: <code>{jobId}</code>
          </span>
        </div>
      </form>
    </div>
  );
}
