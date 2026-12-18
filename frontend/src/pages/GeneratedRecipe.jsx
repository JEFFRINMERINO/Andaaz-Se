import { useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  Languages,
  Loader2,
  Plus,
  RefreshCw,
  Save,
  ShieldCheck,
  Sparkles,
  Trash2,
} from "lucide-react";
import {
  checkDuplicateRecipe,
  saveRecipe,
  translateRecipe,
  uploadRecipeImage,
  validateRecipe,
} from "../api/client";
import RecipeImage from "../components/RecipeImage";
import TranscriptSourceBadge from "../components/TranscriptSourceBadge";
import {
  CATEGORIES,
  DIETARY_TYPES,
  PROCESSING_STATUSES,
  REGIONS,
  SUB_REGIONS,
  SUPPORTED_LANGUAGES,
  getLanguageLabel,
} from "../constants/languages";
import { usePreferences } from "../context/usePreferences";
import { useWorkflow } from "../context/useWorkflow";

function renderStatusBadge(status, labelPrefix = "") {
  const map = {
    supported: { cls: "badge-supported", label: "Supported" },
    needs_review: { cls: "badge-needs_review", label: "Needs Review" },
    unsupported: { cls: "badge-unsupported", label: "Unsupported" },
    missing: { cls: "badge-missing", label: "Quantity Missing" },
  };
  const info = map[status] || { cls: "badge-neutral", label: status || "Unknown" };
  return (
    <span className={`badge ${info.cls}`}>
      {labelPrefix}
      {info.label}
    </span>
  );
}

export default function GeneratedRecipe() {
  const navigate = useNavigate();
  const {
    audioJob,
    draftRecipe,
    setDraftRecipe,
    evidenceValidation,
    setEvidenceValidation,
    stepValidation,
    setStepValidation,
    translationPreview,
    setTranslationPreview,
    clearWorkflow,
  } = useWorkflow();

  const [targetLang, setTargetLang] = useState("en-IN");
  const [translating, setTranslating] = useState(false);
  const [validating, setValidating] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [duplicateWarning, setDuplicateWarning] = useState(null);
  const [uploadingPhoto, setUploadingPhoto] = useState(false);
  const { user } = usePreferences();

  if (!draftRecipe) {
    return (
      <div className="page-container">
        <div className="empty-state">
          <Sparkles size={38} color="#a84e35" />
          <h3>No generated recipe in review</h3>
          <p>
            Start by recording or uploading audio, or enter a transcript in Transcript Review to
            generate a structured recipe with Qwen 2.5 3B.
          </p>
          <button
            type="button"
            className="primary-btn"
            style={{ marginTop: 14 }}
            onClick={() => navigate("/transcript-review")}
          >
            Go to Transcript Review
          </button>
        </div>
      </div>
    );
  }

  const updateIngredient = (idx, field, value) => {
    const next = draftRecipe.ingredients.map((item, i) =>
      i === idx ? { ...item, [field]: value } : item
    );
    setDraftRecipe({ ...draftRecipe, ingredients: next });
  };

  const addIngredient = () => {
    setDraftRecipe({
      ...draftRecipe,
      ingredients: [
        ...draftRecipe.ingredients,
        { name: "", quantity: null, unit: null, is_approximate: false },
      ],
    });
  };

  const removeIngredient = (idx) => {
    setDraftRecipe({
      ...draftRecipe,
      ingredients: draftRecipe.ingredients.filter((_, i) => i !== idx),
    });
  };

  const updateStep = (idx, instruction) => {
    const next = draftRecipe.steps.map((step, i) =>
      i === idx ? { ...step, instruction } : step
    );
    setDraftRecipe({ ...draftRecipe, steps: next });
  };

  const addStep = () => {
    setDraftRecipe({
      ...draftRecipe,
      steps: [
        ...draftRecipe.steps,
        { step_number: draftRecipe.steps.length + 1, instruction: "" },
      ],
    });
  };

  const removeStep = (idx) => {
    const next = draftRecipe.steps
      .filter((_, i) => i !== idx)
      .map((step, i) => ({ ...step, step_number: i + 1 }));
    setDraftRecipe({ ...draftRecipe, steps: next });
  };

  const cleanRecipeForApi = () => {
    const timeline = draftRecipe.heritage_timeline || {};
    const cleanedTimeline = {
      original_contributor: timeline.original_contributor?.trim() || null,
      recorded_by: timeline.recorded_by?.trim() || null,
      preserved_by: timeline.preserved_by?.trim() || null,
      recording_date: timeline.recording_date?.trim() || null,
      recipe_history: timeline.recipe_history?.trim() || null,
    };
    const hasTimeline = Object.values(cleanedTimeline).some(Boolean);
    const visibility = user ? draftRecipe.visibility || "public" : "public";
    const sharedList =
      visibility === "shared"
        ? (Array.isArray(draftRecipe.shared_with)
            ? draftRecipe.shared_with
            : String(draftRecipe.shared_with || "").split(",")
          )
            .map((s) => String(s).trim())
            .filter(Boolean)
        : [];

    return {
      ...draftRecipe,
      recipe_name: draftRecipe.recipe_name.trim() || "Unknown Recipe",
      ingredients: draftRecipe.ingredients
        .filter((item) => item.name && item.name.trim())
        .map((item) => ({
          name: item.name.trim(),
          quantity: item.quantity && String(item.quantity).trim() ? String(item.quantity).trim() : null,
          unit: item.unit && String(item.unit).trim() ? String(item.unit).trim() : null,
          is_approximate: Boolean(item.is_approximate),
        })),
      steps: draftRecipe.steps
        .filter((step) => step.instruction && step.instruction.trim())
        .map((step, index) => ({
          step_number: index + 1,
          instruction: step.instruction.trim(),
        })),
      translated_transcript:
        translationPreview?.translated_transcript || draftRecipe.translated_transcript || null,
      provenance:
        draftRecipe.provenance ||
        (audioJob?.is_mock ? "demonstration" : "family_contributed"),
      region: draftRecipe.region || null,
      sub_region: draftRecipe.sub_region || null,
      category: draftRecipe.category || null,
      dietary_type: draftRecipe.dietary_type || null,
      servings: Number(draftRecipe.servings) > 0 ? Number(draftRecipe.servings) : 4,
      cooking_time: draftRecipe.cooking_time?.trim() || null,
      occasion: draftRecipe.occasion?.trim() || null,
      family_collection: draftRecipe.family_collection?.trim() || null,
      family_attribution: draftRecipe.family_attribution?.trim() || null,
      recipe_story: draftRecipe.recipe_story?.trim() || null,
      heritage_timeline: hasTimeline ? cleanedTimeline : null,
      visibility,
      shared_with: sharedList,
    };
  };

  const handleRevalidate = async () => {
    setValidating(true);
    setError("");
    setNotice("");
    try {
      const cleaned = cleanRecipeForApi();
      const report = await validateRecipe({
        originalTranscript: cleaned.original_transcript,
        originalLanguage: cleaned.original_language,
        ingredients: cleaned.ingredients,
        steps: cleaned.steps,
      });
      setDraftRecipe(cleaned);
      setEvidenceValidation(report.evidence_validation || []);
      setStepValidation(report.step_validation || []);
      setNotice("Evidence validation updated against the original transcript.");
    } catch (err) {
      setError(err.message || "Validation failed.");
    } finally {
      setValidating(false);
    }
  };

  const handleTranslate = async () => {
    setTranslating(true);
    setError("");
    setNotice("");
    try {
      const cleaned = cleanRecipeForApi();
      const translated = await translateRecipe({
        recipe: cleaned,
        targetLanguage: targetLang,
      });
      setTranslationPreview(translated);
      setNotice(
        `Translated separately to ${getLanguageLabel(targetLang)}. Original transcript and extracted fields remain unchanged.`
      );
    } catch (err) {
      setError(err.message || "Translation failed.");
    } finally {
      setTranslating(false);
    }
  };

  const handlePhotoUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file || !draftRecipe) return;
    setUploadingPhoto(true);
    setError("");
    setNotice("");
    try {
      const uploaded = await uploadRecipeImage({
        file,
        recipeId: draftRecipe.recipe_id,
        visibility: user ? draftRecipe.visibility || "public" : "public",
      });
      setDraftRecipe({
        ...draftRecipe,
        image_url: uploaded.image_url,
        image_source: uploaded.image_source,
      });
      setNotice("Family recipe photograph uploaded to private S3 and linked to recipe.");
    } catch (err) {
      setError(err.message || "Could not upload photograph.");
    } finally {
      setUploadingPhoto(false);
    }
  };

  const handleSave = async (forceOverwrite = false) => {
    setSaving(true);
    setError("");
    setNotice("");
    try {
      const payload = cleanRecipeForApi();
      if (!forceOverwrite) {
        const dup = await checkDuplicateRecipe({
          recipeName: payload.recipe_name,
          originalLanguage: payload.original_language,
          originalTranscript: payload.original_transcript,
          excludeRecipeId: payload.recipe_id,
        });
        if (dup?.has_potential_duplicate) {
          setDuplicateWarning(dup.matches);
          setSaving(false);
          return;
        }
      }
      setDuplicateWarning(null);
      await saveRecipe(payload);
      const savedId = payload.recipe_id;
      clearWorkflow();
      navigate(`/recipes/${savedId}`);
    } catch (err) {
      setError(err.message || "Failed to save recipe.");
    } finally {
      setSaving(false);
    }
  };

  const needsReviewCount =
    evidenceValidation.filter(
      (v) =>
        v.ingredient_evidence?.status !== "supported" ||
        v.quantity_evidence?.status === "unsupported" ||
        v.quantity_evidence?.status === "needs_review"
    ).length +
    stepValidation.filter((s) => s.status !== "supported").length;

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <ShieldCheck size={14} /> AI EXTRACTION & HUMAN REVIEW
          </span>
          <h1>Review generated recipe</h1>
          <p>
            Inspect Qwen 2.5 3B output against the preserved original transcript. Review any
            flagged items before saving to your library.
          </p>
        </div>
        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <button
            type="button"
            className="secondary-btn"
            onClick={handleRevalidate}
            disabled={validating || saving}
          >
            {validating ? <Loader2 size={15} className="spin" /> : <RefreshCw size={15} />}
            Re-validate Evidence
          </button>
          <button
            type="button"
            className="primary-btn"
            onClick={() => handleSave(false)}
            disabled={saving}
          >
            {saving ? <Loader2 size={16} className="spin" /> : <Save size={16} />}
            Save Recipe
          </button>
        </div>
      </div>

      {needsReviewCount > 0 ? (
        <div className="alert alert-warn">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            <strong>{needsReviewCount} item(s) flagged for human review.</strong> Check the
            badges on ingredients and steps below—unknown regional ingredients or partial step
            matches should be verified against the original transcript.
          </div>
        </div>
      ) : (
        <div className="alert alert-success">
          <CheckCircle2 size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div>
            All extracted ingredients and cooking steps match textual evidence in the original
            transcript.
          </div>
        </div>
      )}

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <span>{error}</span>
        </div>
      )}

      {notice && (
        <div className="alert alert-info">
          <CheckCircle2 size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <span>{notice}</span>
        </div>
      )}

      {duplicateWarning && (
        <div className="alert alert-warn">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: 2 }} />
          <div style={{ flex: 1 }}>
            <strong>Potential duplicate recipe detected in archive:</strong>{" "}
            {duplicateWarning.map((m) => `${m.recipe_name} (${m.recipe_id})`).join(", ")}.
            <div style={{ display: "flex", gap: 8, marginTop: 10, flexWrap: "wrap" }}>
              <button
                type="button"
                className="primary-btn btn-sm"
                onClick={() => handleSave(true)}
                disabled={saving}
              >
                Save Anyway
              </button>
              <button
                type="button"
                className="secondary-btn btn-sm"
                onClick={() => setDuplicateWarning(null)}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="review-layout">
        {/* Left column: Preserved Original Transcript & Separate Translation */}
        <div style={{ display: "grid", gap: 18 }}>
          <div className="card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 8, marginBottom: 10 }}>
              <h2 className="card-title" style={{ margin: 0 }}>
                Original Transcript
              </h2>
              <TranscriptSourceBadge job={audioJob} />
            </div>
            <p className="card-subtitle" style={{ marginBottom: 12 }}>
              Language: <strong>{getLanguageLabel(draftRecipe.original_language)}</strong>
              {draftRecipe.audio_reference && (
                <>
                  {" "}
                  · Audio Ref: <code>{draftRecipe.audio_reference}</code>
                </>
              )}
            </p>
            <div className="transcript-box">{draftRecipe.original_transcript}</div>
          </div>

          <div className="card">
            <h2 className="card-title">
              <Languages size={18} /> Separate Translation
            </h2>
            <p className="card-subtitle">
              Translate for readability without altering the original transcript or extracted
              recipe text.
            </p>

            <div className="field-group">
              <label className="field-label" htmlFor="translate-target-lang">
                Target Language
              </label>
              <div style={{ display: "flex", gap: 8 }}>
                <select
                  id="translate-target-lang"
                  className="select"
                  value={targetLang}
                  onChange={(e) => setTargetLang(e.target.value)}
                  disabled={translating}
                >
                  {SUPPORTED_LANGUAGES.map((lang) => (
                    <option key={lang.code} value={lang.code}>
                      {lang.name} ({lang.code})
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  className="secondary-btn"
                  onClick={handleTranslate}
                  disabled={translating}
                >
                  {translating ? <Loader2 size={15} className="spin" /> : "Translate"}
                </button>
              </div>
            </div>

            {translationPreview && (
              <div style={{ marginTop: 12, display: "grid", gap: 10 }}>
                <div className="transcript-box">
                  <strong style={{ display: "block", marginBottom: 4 }}>
                    {translationPreview.translated_recipe_name} ({translationPreview.target_language})
                  </strong>
                  {translationPreview.translated_transcript}
                </div>
                {translationPreview.translated_ingredients?.length > 0 && (
                  <div style={{ fontSize: 13 }}>
                    <strong>Translated Ingredients:</strong>
                    <ul style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                      {translationPreview.translated_ingredients.map((ing, i) => (
                        <li key={i}>
                          {ing.name}
                          {ing.quantity ? ` — ${ing.quantity}` : ""}
                          {ing.unit ? ` ${ing.unit}` : ""}
                          {ing.is_approximate ? " (approx.)" : ""}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                {translationPreview.translated_steps?.length > 0 && (
                  <div style={{ fontSize: 13 }}>
                    <strong>Translated Steps:</strong>
                    <ol style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                      {translationPreview.translated_steps.map((s) => (
                        <li key={s.step_number}>{s.instruction}</li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Right column: Editable Recipe + Evidence Flags */}
        <div style={{ display: "grid", gap: 18 }}>
          <div className="card">
            <div className="two-col-grid">
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-name-input">
                  Recipe Name
                </label>
                <input
                  id="recipe-name-input"
                  className="input"
                  value={draftRecipe.recipe_name}
                  onChange={(e) =>
                    setDraftRecipe({ ...draftRecipe, recipe_name: e.target.value })
                  }
                />
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-status-select">
                  Review Status
                </label>
                <select
                  id="recipe-status-select"
                  className="select"
                  value={draftRecipe.processing_status}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      processing_status: e.target.value,
                    })
                  }
                >
                  {PROCESSING_STATUSES.map((st) => (
                    <option key={st.value} value={st.value}>
                      {st.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="two-col-grid" style={{ marginTop: 14 }}>
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-region-select">
                  Regional Origin (Optional)
                </label>
                <select
                  id="recipe-region-select"
                  className="select"
                  value={draftRecipe.region || ""}
                  onChange={(e) =>
                    setDraftRecipe({ ...draftRecipe, region: e.target.value || null })
                  }
                >
                  <option value="">Unspecified</option>
                  {REGIONS.map((r) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                </select>
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-subregion-select">
                  State / Culinary Tradition (Optional)
                </label>
                <select
                  id="recipe-subregion-select"
                  className="select"
                  value={draftRecipe.sub_region || ""}
                  onChange={(e) =>
                    setDraftRecipe({ ...draftRecipe, sub_region: e.target.value || null })
                  }
                >
                  <option value="">Unspecified</option>
                  {SUB_REGIONS.map((sr) => (
                    <option key={sr} value={sr}>{sr}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="two-col-grid" style={{ marginTop: 14 }}>
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-category-select">
                  Category (Optional)
                </label>
                <select
                  id="recipe-category-select"
                  className="select"
                  value={draftRecipe.category || ""}
                  onChange={(e) =>
                    setDraftRecipe({ ...draftRecipe, category: e.target.value || null })
                  }
                >
                  <option value="">Unspecified</option>
                  {CATEGORIES.map((c) => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-cooktime-input">
                  Cooking Time (Optional)
                </label>
                <input
                  id="recipe-cooktime-input"
                  className="input"
                  placeholder="e.g., 35 mins (leave empty if unknown)"
                  value={draftRecipe.cooking_time || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      cooking_time: e.target.value || null,
                    })
                  }
                />
              </div>
            </div>

            <div className="two-col-grid" style={{ marginTop: 14 }}>
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-dietary-select">
                  Dietary Type (Optional)
                </label>
                <select
                  id="recipe-dietary-select"
                  className="select"
                  value={draftRecipe.dietary_type || ""}
                  onChange={(e) =>
                    setDraftRecipe({ ...draftRecipe, dietary_type: e.target.value || null })
                  }
                >
                  <option value="">Unspecified</option>
                  {DIETARY_TYPES.map((d) => (
                    <option key={d.value} value={d.value}>{d.label}</option>
                  ))}
                </select>
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-servings-input">
                  Base Servings
                </label>
                <input
                  id="recipe-servings-input"
                  type="number"
                  min={1}
                  max={50}
                  className="input"
                  value={draftRecipe.servings || 4}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      servings: Math.max(1, Number(e.target.value) || 4),
                    })
                  }
                />
              </div>
            </div>

            <div className="two-col-grid" style={{ marginTop: 14 }}>
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-attribution-input">
                  Family Attribution (Optional, user-supplied)
                </label>
                <input
                  id="recipe-attribution-input"
                  className="input"
                  placeholder="e.g., Meera Iyer, Chennai"
                  value={draftRecipe.family_attribution || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      family_attribution: e.target.value || null,
                    })
                  }
                />
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-visibility-select">
                  Visibility {user ? "" : "(Sign in for Private / Shared)"}
                </label>
                <select
                  id="recipe-visibility-select"
                  className="select"
                  value={user ? draftRecipe.visibility || "public" : "public"}
                  disabled={!user}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      visibility: e.target.value,
                    })
                  }
                >
                  <option value="public">Public Heritage Archive</option>
                  <option value="private">Private Family Collection</option>
                  <option value="shared">Shared with Selected People</option>
                </select>
              </div>
            </div>

            {user && draftRecipe.visibility === "shared" && (
              <div className="field-group" style={{ marginTop: 14, marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-shared-with-input">
                  Share With Usernames (comma-separated)
                </label>
                <input
                  id="recipe-shared-with-input"
                  className="input"
                  placeholder="e.g., ananya, rohan"
                  value={
                    Array.isArray(draftRecipe.shared_with)
                      ? draftRecipe.shared_with.join(", ")
                      : draftRecipe.shared_with || ""
                  }
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      shared_with: e.target.value
                        .split(",")
                        .map((s) => s.trim())
                        .filter(Boolean),
                    })
                  }
                />
              </div>
            )}

            <div className="two-col-grid" style={{ marginTop: 14 }}>
              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-collection-input">
                  Family Collection (Optional)
                </label>
                <input
                  id="recipe-collection-input"
                  className="input"
                  placeholder="e.g., Paati's Tiffin Notebook"
                  value={draftRecipe.family_collection || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      family_collection: e.target.value || null,
                    })
                  }
                />
              </div>

              <div className="field-group" style={{ marginBottom: 0 }}>
                <label className="field-label" htmlFor="recipe-occasion-input">
                  Festival / Occasion (Optional)
                </label>
                <input
                  id="recipe-occasion-input"
                  className="input"
                  placeholder="e.g., Pongal, Diwali, Sunday Lunch"
                  value={draftRecipe.occasion || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      occasion: e.target.value || null,
                    })
                  }
                />
              </div>
            </div>

            <div className="field-group" style={{ marginTop: 14, marginBottom: 0 }}>
              <label className="field-label" htmlFor="recipe-story-input">
                Recipe Story / Memory (Optional, never AI-invented)
              </label>
              <textarea
                id="recipe-story-input"
                className="textarea"
                rows={2}
                placeholder="Share a genuine family memory or occasion if you wish..."
                value={draftRecipe.recipe_story || ""}
                onChange={(e) =>
                  setDraftRecipe({
                    ...draftRecipe,
                    recipe_story: e.target.value || null,
                  })
                }
              />
            </div>

            <div style={{ marginTop: 16, paddingTop: 14, borderTop: "1px solid #eee5d8" }}>
              <span className="field-label">
                Family Heritage Timeline (Optional — user-entered provenance only)
              </span>
              <div className="two-col-grid" style={{ marginTop: 8 }}>
                <input
                  className="input"
                  aria-label="Original contributor"
                  placeholder="Original contributor (e.g., Janaki Amma)"
                  value={draftRecipe.heritage_timeline?.original_contributor || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      heritage_timeline: {
                        ...(draftRecipe.heritage_timeline || {}),
                        original_contributor: e.target.value || null,
                      },
                    })
                  }
                />
                <input
                  className="input"
                  aria-label="Recorded by"
                  placeholder="Recorded by (e.g., Meera)"
                  value={draftRecipe.heritage_timeline?.recorded_by || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      heritage_timeline: {
                        ...(draftRecipe.heritage_timeline || {}),
                        recorded_by: e.target.value || null,
                      },
                    })
                  }
                />
                <input
                  className="input"
                  aria-label="Preserved by"
                  placeholder="Preserved by"
                  value={draftRecipe.heritage_timeline?.preserved_by || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      heritage_timeline: {
                        ...(draftRecipe.heritage_timeline || {}),
                        preserved_by: e.target.value || null,
                      },
                    })
                  }
                />
                <input
                  className="input"
                  type="date"
                  aria-label="Recording date"
                  value={draftRecipe.heritage_timeline?.recording_date || ""}
                  onChange={(e) =>
                    setDraftRecipe({
                      ...draftRecipe,
                      heritage_timeline: {
                        ...(draftRecipe.heritage_timeline || {}),
                        recording_date: e.target.value || null,
                      },
                    })
                  }
                />
              </div>
              <textarea
                className="textarea"
                rows={2}
                style={{ marginTop: 8 }}
                aria-label="Recipe history"
                placeholder="Recipe history / lineage notes (never invented)..."
                value={draftRecipe.heritage_timeline?.recipe_history || ""}
                onChange={(e) =>
                  setDraftRecipe({
                    ...draftRecipe,
                    heritage_timeline: {
                      ...(draftRecipe.heritage_timeline || {}),
                      recipe_history: e.target.value || null,
                    },
                  })
                }
              />
            </div>

            <div className="field-group" style={{ marginTop: 14, marginBottom: 0 }}>
              <span className="field-label">
                Family Recipe Photograph (Optional — stored in private S3)
              </span>
              <div style={{ display: "flex", alignItems: "center", gap: 14, flexWrap: "wrap", marginTop: 6 }}>
                <div style={{ width: 128, borderRadius: 10, overflow: "hidden" }}>
                  <RecipeImage recipe={draftRecipe} variant="card" />
                </div>
                <label className="secondary-btn btn-sm" style={{ cursor: "pointer" }}>
                  {uploadingPhoto ? <Loader2 size={14} className="spin" /> : null}
                  {draftRecipe.image_url ? "Replace Photograph" : "Upload Photograph"}
                  <input
                    type="file"
                    accept=".jpg,.jpeg,.png,.webp,image/*"
                    style={{ display: "none" }}
                    onChange={handlePhotoUpload}
                    disabled={uploadingPhoto}
                  />
                </label>
              </div>
            </div>
          </div>

          <div className="card">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 14,
              }}
            >
              <div>
                <h2 className="card-title" style={{ margin: 0 }}>
                  Ingredients ({draftRecipe.ingredients.length})
                </h2>
                <span className="field-hint">
                  Missing quantities stay empty (null); approximate expressions keep the Andaaz flag.
                </span>
              </div>
              <button
                type="button"
                className="secondary-btn btn-sm"
                onClick={addIngredient}
              >
                <Plus size={14} /> Add Ingredient
              </button>
            </div>

            {draftRecipe.ingredients.map((item, idx) => {
              const ev = evidenceValidation[idx];
              return (
                <div key={idx} className="ingredient-item-card">
                  <div className="ingredient-row-clean">
                    <input
                      className="input"
                      placeholder="Ingredient name"
                      value={item.name}
                      onChange={(e) => updateIngredient(idx, "name", e.target.value)}
                    />
                    <input
                      className="input"
                      placeholder="Quantity"
                      value={item.quantity ?? ""}
                      onChange={(e) =>
                        updateIngredient(idx, "quantity", e.target.value || null)
                      }
                    />
                    <input
                      className="input"
                      placeholder="Unit"
                      value={item.unit ?? ""}
                      onChange={(e) =>
                        updateIngredient(idx, "unit", e.target.value || null)
                      }
                    />
                    <label className="checkbox-label">
                      <input
                        type="checkbox"
                        checked={Boolean(item.is_approximate)}
                        onChange={(e) =>
                          updateIngredient(idx, "is_approximate", e.target.checked)
                        }
                      />
                      Approx.
                    </label>
                    <button
                      type="button"
                      className="ghost-btn btn-sm"
                      onClick={() => removeIngredient(idx)}
                      aria-label="Remove ingredient"
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>

                  <div className="evidence-line">
                    {item.is_approximate && (
                      <span className="badge badge-approx">Andaaz / Approximate</span>
                    )}
                    {ev?.ingredient_evidence &&
                      renderStatusBadge(ev.ingredient_evidence.status, "Name: ")}
                    {ev?.quantity_evidence &&
                      renderStatusBadge(ev.quantity_evidence.status, "Qty: ")}
                  </div>
                </div>
              );
            })}
          </div>

          <div className="card">
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 14,
              }}
            >
              <div>
                <h2 className="card-title" style={{ margin: 0 }}>
                  Cooking Steps ({draftRecipe.steps.length})
                </h2>
                <span className="field-hint">
                  Extracted verbatim from action sentences in the transcript.
                </span>
              </div>
              <button type="button" className="secondary-btn btn-sm" onClick={addStep}>
                <Plus size={14} /> Add Step
              </button>
            </div>

            {draftRecipe.steps.length === 0 ? (
              <p className="field-hint">No cooking steps extracted. Add steps manually if needed.</p>
            ) : (
              draftRecipe.steps.map((step, idx) => {
                const sv = stepValidation[idx];
                return (
                  <div key={idx} className="step-item-card">
                    <div className="step-row-header">
                      <span className="step-number-pill">Step {idx + 1}</span>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        {sv && renderStatusBadge(sv.status)}
                        <button
                          type="button"
                          className="ghost-btn btn-sm"
                          onClick={() => removeStep(idx)}
                          aria-label="Remove step"
                        >
                          <Trash2 size={15} />
                        </button>
                      </div>
                    </div>
                    <textarea
                      className="textarea"
                      rows={2}
                      value={step.instruction}
                      onChange={(e) => updateStep(idx, e.target.value)}
                    />
                    {sv?.reason && (
                      <div className="evidence-line">
                        <span>{sv.reason}</span>
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
