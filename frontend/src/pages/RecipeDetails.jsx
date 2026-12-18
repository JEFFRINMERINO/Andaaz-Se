import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  AlertCircle,
  ArrowLeft,
  CheckCircle2,
  Heart,
  Languages,
  Loader2,
  Lock,
  MessageSquare,
  Minus,
  Plus,
  Send,
  ShieldCheck,
  Sparkles,
  Trash2,
  Volume2,
  VolumeX,
} from "lucide-react";
import {
  askRecipeAssistant,
  deleteRecipe,
  fetchAudioPlayback,
  fetchRecipeById,
  fetchRelatedRecipes,
  fetchSubstitutions,
  resolvePlaybackUrl,
  scaleRecipe,
  translateRecipe,
  updateRecipe,
  uploadRecipeImage,
} from "../api/client";
import RecipeImage from "../components/RecipeImage";
import VoiceCookingMode from "../components/VoiceCookingMode";
import { speakText, stopSpeaking } from "../utils/speech";
import {
  SUPPORTED_LANGUAGES,
  getLanguageLabel,
  getLanguageShortName,
  getProvenanceLabel,
} from "../constants/languages";
import { usePreferences } from "../context/usePreferences";
import { useWorkflow } from "../context/useWorkflow";

export default function RecipeDetails() {
  const { recipeId } = useParams();
  const navigate = useNavigate();
  const { setDraftRecipe, setEvidenceValidation, setStepValidation } = useWorkflow();
  const { favorites, toggleFavorite, user, t } = usePreferences();

  const [recipe, setRecipe] = useState(null);
  const [loadedId, setLoadedId] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [targetLang, setTargetLang] = useState("en-IN");
  const [translating, setTranslating] = useState(false);
  const [translationResult, setTranslationResult] = useState(null);
  const [updatingStatus, setUpdatingStatus] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [uploadingPhoto, setUploadingPhoto] = useState(false);

  // Intelligent cooking & heritage states
  const [audioPlaybackUrl, setAudioPlaybackUrl] = useState("");
  const [targetServings, setTargetServings] = useState(4);
  const [scaledIngredients, setScaledIngredients] = useState(null);
  const [substitutions, setSubstitutions] = useState([]);
  const [related, setRelated] = useState([]);
  const [voiceModeOpen, setVoiceModeOpen] = useState(false);
  const [isReadingAloud, setIsReadingAloud] = useState(false);
  const [question, setQuestion] = useState("");
  const [assistantReply, setAssistantReply] = useState(null);
  const [askingAssistant, setAskingAssistant] = useState(false);

  const loading = loadedId !== recipeId;

  useEffect(() => {
    let active = true;
    fetchRecipeById(recipeId)
      .then((data) => {
        if (!active) return;
        setRecipe(data);
        setError("");
        setTargetLang(data.original_language === "en-IN" ? "hi-IN" : "en-IN");
        setTargetServings(data.servings || 4);
        setScaledIngredients(null);
        setTranslationResult(null);
        setAssistantReply(null);
        setAudioPlaybackUrl("");
        setLoadedId(recipeId);

        fetchSubstitutions(recipeId)
          .then((s) => {
            if (active) setSubstitutions(s.substitutions || []);
          })
          .catch(() => {});

        fetchRelatedRecipes(recipeId)
          .then((rel) => {
            if (active) setRelated(rel || []);
          })
          .catch(() => {});

        if (data.audio_reference) {
          fetchAudioPlayback(data.audio_reference)
            .then((pb) => {
              if (active && pb?.playback_url) {
                setAudioPlaybackUrl(resolvePlaybackUrl(pb.playback_url));
              }
            })
            .catch(() => {});
        }
      })
      .catch((err) => {
        if (active) {
          setRecipe(null);
          setError(err.message || "Recipe not found.");
          setLoadedId(recipeId);
        }
      });

    return () => {
      active = false;
      stopSpeaking();
    };
  }, [recipeId]);

  const handleToggleVerified = async () => {
    if (!recipe) return;
    setUpdatingStatus(true);
    setError("");
    setNotice("");
    const nextStatus = recipe.processing_status === "verified" ? "draft" : "verified";
    try {
      const updated = await updateRecipe(recipe.recipe_id, {
        ...recipe,
        processing_status: nextStatus,
      });
      setRecipe(updated);
      setNotice(`Recipe status updated to "${nextStatus}".`);
    } catch (err) {
      setError(err.message || "Could not update recipe status.");
    } finally {
      setUpdatingStatus(false);
    }
  };

  const handleToggleVisibility = async () => {
    if (!recipe) return;
    setUpdatingStatus(true);
    setError("");
    const nextVis = recipe.visibility === "private" ? "public" : "private";
    try {
      const updated = await updateRecipe(recipe.recipe_id, {
        ...recipe,
        visibility: nextVis,
      });
      setRecipe(updated);
      setNotice(`Visibility set to "${nextVis}".`);
    } catch (err) {
      setError(err.message || "Could not update visibility.");
    } finally {
      setUpdatingStatus(false);
    }
  };

  const handleScaleChange = async (nextServings) => {
    if (!recipe || nextServings < 1 || nextServings > 50) return;
    setTargetServings(nextServings);
    try {
      const res = await scaleRecipe(recipe.recipe_id, {
        baseServings: recipe.servings || 4,
        targetServings: nextServings,
      });
      setScaledIngredients(res.ingredients || null);
    } catch {
      // Ignore transient scale error
    }
  };

  const handleReadAloud = () => {
    if (!recipe) return;
    if (isReadingAloud) {
      stopSpeaking();
      setIsReadingAloud(false);
      return;
    }
    const text = [
      recipe.recipe_name,
      ...(recipe.steps || []).map((s) => `Step ${s.step_number}. ${s.instruction}`),
    ].join(". ");
    setIsReadingAloud(true);
    const ok = speakText(text, recipe.original_language, () =>
      setIsReadingAloud(false)
    );
    if (!ok) {
      setIsReadingAloud(false);
      setError("Read-aloud speech synthesis is unavailable in this browser.");
    }
  };

  const handleAskAssistant = async (e, preset = null) => {
    if (e) e.preventDefault();
    const qText = (preset ?? question).trim();
    if (!qText || !recipe) return;
    if (preset) setQuestion(preset);
    setAskingAssistant(true);
    setError("");
    try {
      const res = await askRecipeAssistant(recipe.recipe_id, {
        question: qText,
        responseLanguage: recipe.original_language,
      });
      setAssistantReply(res);
    } catch (err) {
      setError(err.message || "Cooking assistant failed.");
    } finally {
      setAskingAssistant(false);
    }
  };

  const handleTranslate = async () => {
    if (!recipe) return;
    setTranslating(true);
    setError("");
    setNotice("");
    try {
      const translated = await translateRecipe({
        recipe,
        targetLanguage: targetLang,
      });
      setTranslationResult(translated);
      setNotice(
        `Translated separately into ${getLanguageLabel(targetLang)}. Original transcript remains preserved.`
      );
    } catch (err) {
      setError(err.message || "Translation failed.");
    } finally {
      setTranslating(false);
    }
  };

  const handleSaveTranslation = async () => {
    if (!recipe || !translationResult) return;
    setUpdatingStatus(true);
    setError("");
    try {
      const updated = await updateRecipe(recipe.recipe_id, {
        ...recipe,
        translated_transcript: translationResult.translated_transcript,
      });
      setRecipe(updated);
      setNotice("Saved translated transcript alongside the preserved original.");
    } catch (err) {
      setError(err.message || "Could not save translation.");
    } finally {
      setUpdatingStatus(false);
    }
  };

  const handleOpenInReview = () => {
    if (!recipe) return;
    setDraftRecipe(recipe);
    setEvidenceValidation([]);
    setStepValidation([]);
    navigate("/recipe-review");
  };

  const handleDelete = async () => {
    if (!recipe) return;
    if (!window.confirm(`Delete "${recipe.recipe_name}" from the Recipe Library?`)) {
      return;
    }
    setDeleting(true);
    try {
      await deleteRecipe(recipe.recipe_id);
      navigate("/library");
    } catch (err) {
      setError(err.message || "Could not delete recipe.");
      setDeleting(false);
    }
  };

  const handlePhotoUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file || !recipe) return;
    setUploadingPhoto(true);
    setError("");
    setNotice("");
    try {
      const uploaded = await uploadRecipeImage({
        file,
        recipeId: recipe.recipe_id,
        visibility: recipe.visibility || "public",
      });
      const updated = await updateRecipe(recipe.recipe_id, {
        ...recipe,
        image_url: uploaded.image_url,
        image_source: uploaded.image_source,
      });
      setRecipe(updated);
      setNotice("Family recipe photograph compressed and saved to private S3.");
    } catch (err) {
      setError(err.message || "Could not upload photograph.");
    } finally {
      setUploadingPhoto(false);
    }
  };

  if (loading) {
    return (
      <div className="page-container">
        <div className="card" style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Loader2 size={18} className="spin" />
          <span>Loading recipe details...</span>
        </div>
      </div>
    );
  }

  if (error && !recipe) {
    return (
      <div className="page-container">
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
        <button
          type="button"
          className="secondary-btn"
          onClick={() => navigate("/library")}
        >
          <ArrowLeft size={16} /> Back to Recipe Library
        </button>
      </div>
    );
  }

  const isFav = favorites.includes(recipe.recipe_id);
  const canEditOwner =
    recipe.provenance === "curated_collection" && !recipe.contributor_id
      ? false
      : !recipe.contributor_id || (user && user.user_id === recipe.contributor_id);
  const timeline = recipe.heritage_timeline || {};
  const hasHeritageSection = Boolean(
    recipe.family_attribution ||
      recipe.recipe_story ||
      recipe.occasion ||
      recipe.family_collection ||
      audioPlaybackUrl ||
      timeline.original_contributor ||
      timeline.recorded_by ||
      timeline.preserved_by ||
      timeline.recording_date ||
      timeline.recipe_history
  );

  return (
    <div className="page-container">
      {voiceModeOpen && (
        <VoiceCookingMode
          recipe={recipe}
          onClose={() => setVoiceModeOpen(false)}
        />
      )}

      <div style={{ marginBottom: 14 }}>
        <button
          type="button"
          className="ghost-btn"
          onClick={() => navigate("/library")}
        >
          <ArrowLeft size={16} /> Back to Recipe Library
        </button>
      </div>

      <RecipeImage recipe={recipe} variant="hero" eager />

      <div className="page-header">
        <div>
          <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap", marginBottom: 6 }}>
            <span className="badge badge-aws">{getLanguageLabel(recipe.original_language)}</span>
            <span
              className={`badge ${
                recipe.processing_status === "verified" ? "badge-verified" : "badge-draft"
              }`}
            >
              {recipe.processing_status}
            </span>
            <span className="badge badge-demo">{getProvenanceLabel(recipe.provenance)}</span>
            {recipe.region && <span className="badge badge-neutral">{recipe.region}</span>}
            {recipe.sub_region && recipe.sub_region !== recipe.region && (
              <span className="badge badge-neutral">{recipe.sub_region}</span>
            )}
            {recipe.category && <span className="badge badge-neutral">{recipe.category}</span>}
            {recipe.cooking_time && (
              <span className="badge badge-neutral">{recipe.cooking_time}</span>
            )}
            {recipe.occasion && (
              <span className="badge badge-demo">{recipe.occasion}</span>
            )}
            {recipe.visibility === "private" && (
              <span className="badge badge-unsupported">
                <Lock size={11} /> Private
              </span>
            )}
            {recipe.visibility === "shared" && (
              <span className="badge badge-aws">Shared Family</span>
            )}
          </div>
          <h1>{recipe.recipe_name}</h1>
          <p>
            Recipe ID: <code>{recipe.recipe_id}</code>
            {recipe.contributor_id && (
              <>
                {" "}
                · Contributed by{" "}
                <Link
                  to={`/contributors/${recipe.contributor_id}`}
                  style={{ color: "#a84e35", fontWeight: 600, textDecoration: "underline" }}
                >
                  {recipe.contributor_name || recipe.contributor_id}
                </Link>
              </>
            )}
          </p>
        </div>

        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button
            type="button"
            className="primary-btn"
            onClick={() => setVoiceModeOpen(true)}
          >
            <Sparkles size={16} /> {t("voiceCookingMode")}
          </button>
          <button
            type="button"
            className="secondary-btn"
            onClick={handleReadAloud}
          >
            {isReadingAloud ? <VolumeX size={16} /> : <Volume2 size={16} />}
            {isReadingAloud ? t("stopReading") : t("readAloud")}
          </button>
          <button
            type="button"
            className={`secondary-btn ${isFav ? "active" : ""}`}
            onClick={() => toggleFavorite(recipe.recipe_id)}
            aria-label={isFav ? "Remove from favorites" : "Add to favorites"}
          >
            <Heart size={16} fill={isFav ? "#c2332a" : "none"} color={isFav ? "#c2332a" : "currentColor"} />
          </button>
          {canEditOwner && (
            <>
              <button
                type="button"
                className="secondary-btn"
                onClick={handleToggleVerified}
                disabled={updatingStatus}
              >
                <ShieldCheck size={16} />
                {recipe.processing_status === "verified" ? "Mark as Draft" : "Mark as Verified"}
              </button>
              {user && recipe.contributor_id === user.user_id && (
                <button
                  type="button"
                  className="secondary-btn"
                  onClick={handleToggleVisibility}
                  disabled={updatingStatus}
                >
                  {recipe.visibility === "private" ? "Make Public" : "Make Private"}
                </button>
              )}
              <button
                type="button"
                className="secondary-btn"
                onClick={handleOpenInReview}
              >
                Edit Recipe
              </button>
              <label className="secondary-btn" style={{ cursor: "pointer" }}>
                {uploadingPhoto ? <Loader2 size={15} className="spin" /> : null}
                {recipe.image_url ? "Replace Photo" : "Upload Family Photo"}
                <input
                  type="file"
                  accept=".jpg,.jpeg,.png,.webp,image/*"
                  style={{ display: "none" }}
                  onChange={handlePhotoUpload}
                  disabled={uploadingPhoto}
                />
              </label>
              <button
                type="button"
                className="danger-btn"
                onClick={handleDelete}
                disabled={deleting}
              >
                <Trash2 size={16} /> Delete
              </button>
            </>
          )}
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      {notice && (
        <div className="alert alert-success">
          <CheckCircle2 size={18} />
          <span>{notice}</span>
        </div>
      )}

      {hasHeritageSection && (
        <div className="card" style={{ marginBottom: 20 }}>
          <h2 className="card-title">Family Heritage Timeline &amp; Original Audio</h2>
          {recipe.family_collection && (
            <p style={{ margin: "4px 0", fontSize: 13 }}>
              <strong>Family Collection:</strong> {recipe.family_collection}
            </p>
          )}
          {recipe.family_attribution && (
            <p style={{ margin: "6px 0" }}>
              <strong>Family Attribution:</strong> {recipe.family_attribution}
            </p>
          )}
          {recipe.recipe_story && (
            <p style={{ margin: "6px 0", lineHeight: 1.6, color: "#5e4b3c" }}>
              {recipe.recipe_story}
            </p>
          )}
          {(timeline.original_contributor ||
            timeline.recorded_by ||
            timeline.preserved_by ||
            timeline.recording_date ||
            timeline.recipe_history) && (
            <div className="heritage-timeline-grid">
              {timeline.original_contributor && (
                <div className="timeline-node">
                  <span>Original Contributor</span>
                  <strong>{timeline.original_contributor}</strong>
                </div>
              )}
              {timeline.recorded_by && (
                <div className="timeline-node">
                  <span>Recorded By</span>
                  <strong>{timeline.recorded_by}</strong>
                </div>
              )}
              {timeline.preserved_by && (
                <div className="timeline-node">
                  <span>Preserved By</span>
                  <strong>{timeline.preserved_by}</strong>
                </div>
              )}
              {timeline.recording_date && (
                <div className="timeline-node">
                  <span>Recording Date</span>
                  <strong>{timeline.recording_date}</strong>
                </div>
              )}
              {recipe.region && (
                <div className="timeline-node">
                  <span>Origin &amp; Language</span>
                  <strong>
                    {recipe.sub_region || recipe.region} · {getLanguageShortName(recipe.original_language)}
                  </strong>
                </div>
              )}
              {timeline.recipe_history && (
                <div className="timeline-node full">
                  <span>Recipe History</span>
                  <p>{timeline.recipe_history}</p>
                </div>
              )}
            </div>
          )}
          {audioPlaybackUrl && (
            <div style={{ marginTop: 12 }}>
              <span className="field-label" style={{ display: "block", marginBottom: 6 }}>
                Original Preserved Audio
              </span>
              <audio controls src={audioPlaybackUrl} style={{ width: "100%" }} />
            </div>
          )}
        </div>
      )}

      <div className="two-col-grid">
        <div className="card">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: 10, marginBottom: 10 }}>
            <h2 className="card-title" style={{ margin: 0 }}>
              Ingredients ({recipe.ingredients?.length || 0})
            </h2>
            <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
              <span className="field-hint">{t("scaleServings")}:</span>
              <button
                type="button"
                className="secondary-btn btn-sm"
                aria-label="Decrease servings"
                onClick={() => handleScaleChange(targetServings - 1)}
                disabled={targetServings <= 1}
              >
                <Minus size={13} />
              </button>
              <strong style={{ minWidth: 26, textAlign: "center" }}>{targetServings}</strong>
              <button
                type="button"
                className="secondary-btn btn-sm"
                aria-label="Increase servings"
                onClick={() => handleScaleChange(targetServings + 1)}
              >
                <Plus size={13} />
              </button>
            </div>
          </div>
          <p className="card-subtitle">
            Approximate quantities (“Andaaz”) and unspecified amounts are preserved without
            inventing numbers during scaling.
          </p>

          {(scaledIngredients || recipe.ingredients || []).length === 0 ? (
            <p className="field-hint">No ingredients recorded.</p>
          ) : (
            <div style={{ display: "grid", gap: 10 }}>
              {(scaledIngredients || recipe.ingredients).map((item, idx) => {
                const qty =
                  scaledIngredients !== null ? item.scaled_quantity : item.quantity;
                return (
                  <div
                    key={idx}
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "center",
                      gap: 10,
                      padding: "10px 12px",
                      borderRadius: 10,
                      border: "1px solid #eee5d8",
                      background: "#fff",
                    }}
                  >
                    <div>
                      <strong style={{ fontSize: 15 }}>{item.name}</strong>
                      <div style={{ fontSize: 13, color: "#7d6a5a", marginTop: 2 }}>
                        {qty
                          ? `${qty}${item.unit ? ` ${item.unit}` : ""}`
                          : "Quantity not specified"}
                      </div>
                    </div>
                    {item.is_approximate && (
                      <span className="badge badge-approx">Andaaz / Approximate</span>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="card-title">Cooking Steps ({recipe.steps?.length || 0})</h2>
          <p className="card-subtitle">Ordered instructions preserved from the original story.</p>

          {recipe.steps?.length === 0 ? (
            <p className="field-hint">No cooking steps recorded.</p>
          ) : (
            <div style={{ display: "grid", gap: 10 }}>
              {recipe.steps.map((step) => (
                <div key={step.step_number} className="step-item-card" style={{ marginBottom: 0 }}>
                  <span className="step-number-pill">Step {step.step_number}</span>
                  <p style={{ margin: "8px 0 0", lineHeight: 1.6 }}>{step.instruction}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Intelligent Cooking: Substitutions & Grounded Assistant */}
      <div className="two-col-grid" style={{ marginTop: 20 }}>
        <div className="card">
          <h2 className="card-title">{t("substitutionsTitle")}</h2>
          <p className="card-subtitle">
            Traditional culinary swaps for key ingredients (no nutritional or medical claims).
          </p>
          {substitutions.length === 0 ? (
            <p className="field-hint">No predefined substitutions matched for these ingredients.</p>
          ) : (
            <div style={{ display: "grid", gap: 12 }}>
              {substitutions.map((group) => (
                <div key={group.canonical_group} className="step-item-card" style={{ marginBottom: 0 }}>
                  <strong>{group.ingredient}</strong>
                  <ul style={{ margin: "6px 0 0", paddingLeft: 18, fontSize: 13.5, lineHeight: 1.5 }}>
                    {group.substitutes.map((s) => (
                      <li key={s.name}>
                        <strong>{s.name}</strong> ({s.ratio}) — {s.note}
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card">
          <h2 className="card-title">
            <MessageSquare size={18} /> {t("assistantTitle")}
          </h2>
          <p className="card-subtitle">
            Ask questions grounded strictly in this recipe's ingredients, steps, and culinary swaps.
          </p>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 10 }}>
            {[
              "Which ingredients are approximate?",
              "What substitutions work?",
              "Summarize the cooking order",
            ].map((preset) => (
              <button
                key={preset}
                type="button"
                className="filter-pill"
                style={{ fontSize: 12, padding: "5px 10px" }}
                onClick={() => handleAskAssistant(null, preset)}
                disabled={askingAssistant}
              >
                {preset}
              </button>
            ))}
          </div>

          <form onSubmit={handleAskAssistant} style={{ display: "flex", gap: 8 }}>
            <input
              className="input"
              aria-label="Ask cooking assistant"
              placeholder="Ask about a step, ingredient swap, or approximate amount..."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              disabled={askingAssistant}
            />
            <button type="submit" className="primary-btn btn-sm" disabled={askingAssistant}>
              {askingAssistant ? <Loader2 size={15} className="spin" /> : <Send size={15} />}
            </button>
          </form>

          {assistantReply && (
            <div className="transcript-box" style={{ marginTop: 12 }}>
              <div style={{ fontSize: 11.5, color: "#8c7968", marginBottom: 4 }}>
                Grounded mode: <code>{assistantReply.mode}</code>
              </div>
              {assistantReply.answer}
            </div>
          )}
        </div>
      </div>

      {/* Preserved Transcript & Separate Translation */}
      <div className="two-col-grid" style={{ marginTop: 20 }}>
        <div className="card">
          <h2 className="card-title">Preserved Original Transcript</h2>
          <p className="card-subtitle">
            Stored verbatim in {getLanguageLabel(recipe.original_language)}.
          </p>
          <div className="transcript-box">{recipe.original_transcript}</div>
        </div>

        <div className="card">
          <h2 className="card-title">
            <Languages size={18} /> Translation (Separate View)
          </h2>
          <p className="card-subtitle">
            Translate on demand without overwriting the original transcript.
          </p>

          {recipe.translated_transcript && (
            <div className="transcript-box" style={{ marginBottom: 14 }}>
              <strong style={{ display: "block", marginBottom: 4, fontSize: 12.5 }}>
                Saved Translation:
              </strong>
              {recipe.translated_transcript}
            </div>
          )}

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            <select
              className="select"
              style={{ maxWidth: 220 }}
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
              {translating ? (
                <>
                  <Loader2 size={15} className="spin" /> Translating...
                </>
              ) : (
                "Translate with Qwen"
              )}
            </button>
          </div>

          {translationResult && (
            <div style={{ marginTop: 14 }}>
              <div className="transcript-box">
                <strong style={{ display: "block", marginBottom: 4 }}>
                  {translationResult.translated_recipe_name} ({translationResult.target_language})
                </strong>
                {translationResult.translated_transcript}
              </div>
              {translationResult.translated_ingredients?.length > 0 && (
                <div style={{ marginTop: 10, fontSize: 13.5 }}>
                  <strong>Translated Ingredients:</strong>
                  <ul style={{ margin: "6px 0 0", paddingLeft: 20 }}>
                    {translationResult.translated_ingredients.map((ing, i) => (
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
              {translationResult.translated_steps?.length > 0 && (
                <ol style={{ marginTop: 10, paddingLeft: 20, fontSize: 13.5, lineHeight: 1.6 }}>
                  {translationResult.translated_steps.map((s) => (
                    <li key={s.step_number}>{s.instruction}</li>
                  ))}
                </ol>
              )}
              {canEditOwner && (
                <button
                  type="button"
                  className="primary-btn btn-sm"
                  style={{ marginTop: 10 }}
                  onClick={handleSaveTranslation}
                  disabled={updatingStatus}
                >
                  Save Translation to Recipe
                </button>
              )}
            </div>
          )}
        </div>
      </div>

      {related.length > 0 && (
        <div style={{ marginTop: 28 }}>
          <div className="section-heading" style={{ marginTop: 0 }}>
            <div>
              <h2>{t("relatedTitle")}</h2>
              <p>Connected by region, category, or shared ingredients.</p>
            </div>
          </div>
          <div className="recipe-grid">
            {related.map((rel) => (
              <div
                key={rel.recipe_id}
                className="recipe-card"
                onClick={() => navigate(`/recipes/${rel.recipe_id}`)}
                role="button"
                tabIndex={0}
              >
                <RecipeImage recipe={rel} variant="card" />
                <div className="recipe-info">
                  <div className="recipe-card-meta">
                    <span className="recipe-language">
                      {getLanguageShortName(rel.original_language)}
                    </span>
                    {rel.region && <span className="badge badge-neutral">{rel.region}</span>}
                  </div>
                  <h3>{rel.recipe_name}</h3>
                  <p className="recipe-excerpt">{rel.original_transcript}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
