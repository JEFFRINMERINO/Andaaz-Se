import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import {
  AlertCircle,
  BookOpen,
  CheckCircle2,
  Download,
  Globe,
  Heart,
  Loader2,
  LogOut,
  Shield,
  Smartphone,
  Sparkles,
  User,
} from "lucide-react";
import {
  discoverRecipes,
  downloadBackup,
  fetchContributorProfile,
  fetchMyProfile,
  loginAccount,
  registerAccount,
  updateMyProfile,
} from "../api/client";
import GoogleSignInButton from "../components/GoogleSignInButton";
import RecipeImage from "../components/RecipeImage";
import {
  RECIPE_CONTENT_LANGUAGES,
  REGIONS,
  getLanguageShortName,
  getProvenanceLabel,
} from "../constants/languages";
import { usePreferences } from "../context/usePreferences";
import { UI_LANGUAGES } from "../i18n/translations";

export default function AccountPage() {
  const { userId } = useParams();
  const navigate = useNavigate();
  const {
    user,
    authToken,
    setAuthSession,
    logoutUser,
    favorites,
    uiLanguage,
    setUiLanguage,
    recipeLanguage,
    setRecipeLanguage,
    setOnboardingModalOpen,
    canInstallApp,
    isAppInstalled,
    installStatus,
    setInstallGuideOpen,
    triggerPwaInstall,
    t,
  } = usePreferences();

  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({
    username: "",
    password: "",
    display_name: "",
    region: "",
    bio: "",
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const [profileData, setProfileData] = useState(null);
  const [favoriteRecipes, setFavoriteRecipes] = useState([]);
  const [loadingProfile, setLoadingProfile] = useState(false);

  const viewingExternal = Boolean(userId && userId !== user?.user_id);

  useEffect(() => {
    let active = true;
    if (viewingExternal) {
      Promise.resolve().then(() => setLoadingProfile(true));
      fetchContributorProfile(userId)
        .then((data) => {
          if (active) setProfileData(data);
        })
        .catch((err) => {
          if (active) setError(err.message || "Contributor not found.");
        })
        .finally(() => {
          if (active) setLoadingProfile(false);
        });
      return () => {
        active = false;
      };
    }

    if (authToken) {
      Promise.resolve().then(() => setLoadingProfile(true));
      Promise.all([fetchMyProfile(), discoverRecipes({ favoritesOnly: true, pageSize: 100 })])
        .then(([me, favs]) => {
          if (!active) return;
          setProfileData(me);
          setFavoriteRecipes(favs?.items || []);
          setForm((prev) => ({
            ...prev,
            display_name: me.user?.display_name || "",
            region: me.user?.region || "",
            bio: me.user?.bio || "",
          }));
        })
        .catch((err) => {
          if (active && err?.status === 401) logoutUser();
        })
        .finally(() => {
          if (active) setLoadingProfile(false);
        });
    } else {
      discoverRecipes({ favoritesOnly: true, pageSize: 100 })
        .then((favs) => {
          if (active) setFavoriteRecipes(favs?.items || []);
        })
        .catch(() => {});
    }

    return () => {
      active = false;
    };
  }, [userId, viewingExternal, authToken, favorites.length, logoutUser]);

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    setNotice("");
    try {
      const res =
        mode === "register"
          ? await registerAccount({
              username: form.username,
              password: form.password,
              display_name: form.display_name,
              region: form.region || null,
              bio: form.bio || null,
              preferred_ui_language: uiLanguage,
              preferred_recipe_language: recipeLanguage,
            })
          : await loginAccount({
              username: form.username,
              password: form.password,
            });
      setAuthSession(res);
      setNotice(mode === "register" ? "Contributor account created!" : "Signed in.");
    } catch (err) {
      setError(err.message || "Authentication failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleProfileSave = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError("");
    setNotice("");
    try {
      const res = await updateMyProfile({
        display_name: form.display_name,
        region: form.region || null,
        bio: form.bio || null,
        preferred_ui_language: uiLanguage,
        preferred_recipe_language: recipeLanguage,
      });
      if (res?.user) {
        setAuthSession({ access_token: authToken, user: res.user });
      }
      setNotice("Profile and language preference saved.");
    } catch (err) {
      setError(err.message || "Could not update profile.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleExportBackup = async () => {
    try {
      const data = await downloadBackup();
      const blob = new Blob([JSON.stringify(data, null, 2)], {
        type: "application/json",
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `andaaz_se_backup_${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message || "Could not export backup.");
    }
  };

  if (viewingExternal) {
    return (
      <div className="page-container">
        <div className="page-header">
          <div>
            <span className="eyebrow">
              <User size={14} /> CONTRIBUTOR PROFILE
            </span>
            <h1>{profileData?.contributor?.display_name || "Contributor"}</h1>
            <p>
              {profileData?.contributor?.region || "Regional heritage contributor"} ·{" "}
              {profileData?.public_contributions_count ?? 0} public recipe(s)
            </p>
          </div>
        </div>
        {loadingProfile ? (
          <div className="card">
            <Loader2 size={18} className="spin" /> Loading contributor archive...
          </div>
        ) : error ? (
          <div className="alert alert-error">{error}</div>
        ) : (
          <>
            {profileData?.contributor?.bio && (
              <div className="card" style={{ marginBottom: 20 }}>
                <p style={{ margin: 0 }}>{profileData.contributor.bio}</p>
              </div>
            )}
            <div className="recipe-grid">
              {(profileData?.recipes || []).map((r) => (
                <div
                  key={r.recipe_id}
                  className="recipe-card"
                  onClick={() => navigate(`/recipes/${r.recipe_id}`)}
                  role="button"
                  tabIndex={0}
                >
                  <RecipeImage recipe={r} variant="card" />
                  <div className="recipe-info">
                    <div className="recipe-card-meta">
                      <span className="recipe-language">{getLanguageShortName(r.original_language)}</span>
                      <span className="badge badge-verified">{getProvenanceLabel(r.provenance)}</span>
                    </div>
                    <h3>{r.recipe_name}</h3>
                    <p className="recipe-excerpt">{r.original_transcript}</p>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    );
  }

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <Shield size={14} /> FAMILY HERITAGE ARCHIVE
          </span>
          <h1>Contributor Account & Favorites</h1>
          <p>
            Sign in to attribute family recipes, manage private vs. public heritage collections,
            persist your interface language, and export archive backups.
          </p>
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <button
            type="button"
            className="secondary-btn"
            onClick={() => setOnboardingModalOpen(true)}
          >
            <Sparkles size={16} /> Language Setup
          </button>
          {!isAppInstalled ? (
            <button type="button" className="primary-btn" onClick={triggerPwaInstall}>
              <Smartphone size={16} /> Install Andaaz Se
            </button>
          ) : (
            <span className="badge badge-verified" style={{ alignSelf: "center", padding: "8px 12px" }}>
              <CheckCircle2 size={15} /> Andaaz Se Installed
            </span>
          )}
          <button type="button" className="secondary-btn" onClick={handleExportBackup}>
            <Download size={16} /> Export JSON Backup
          </button>
          {user && (
            <button type="button" className="ghost-btn" onClick={logoutUser}>
              <LogOut size={16} /> Sign Out
            </button>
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

      <div className="card pwa-install-card" style={{ marginBottom: 20 }}>
        <div className="pwa-install-card-inner">
          <div>
            <span className="eyebrow">
              <Smartphone size={13} /> INSTALLABLE APP EXPERIENCE
            </span>
            <h2 className="card-title" style={{ marginTop: 4, marginBottom: 4 }}>
              {isAppInstalled ? "Andaaz Se is Installed" : "Install Andaaz Se on Your Device"}
            </h2>
            <p className="card-subtitle" style={{ marginBottom: 0 }}>
              {isAppInstalled
                ? "Running as an installed Progressive Web App. Offline kitchen shell & cached dish photos are active."
                : canInstallApp
                  ? "Your browser supports one-click installation. Install Andaaz Se for an app icon and standalone kitchen window."
                  : installStatus === "dismissed"
                    ? "The browser install prompt was dismissed. You can install manually anytime from Microsoft Edge (Menu → Apps → Install this site as an app) or Chrome."
                    : "If your browser does not display an automatic install bar (such as Microsoft Edge address bar icon or Menu → Apps → Install this site as an app), view step-by-step instructions."}
            </p>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center" }}>
            {isAppInstalled ? (
              <span className="badge badge-verified">
                <CheckCircle2 size={14} /> Installed
              </span>
            ) : canInstallApp ? (
              <button
                type="button"
                className="primary-btn"
                onClick={triggerPwaInstall}
              >
                <Download size={16} /> Install Andaaz Se
              </button>
            ) : (
              <button
                type="button"
                className="secondary-btn"
                onClick={() => setInstallGuideOpen(true)}
              >
                <Smartphone size={16} /> How to Install in Browser
              </button>
            )}
          </div>
        </div>
      </div>

      {!user ? (
        <div className="two-col-grid">
          <form className="card" onSubmit={handleAuthSubmit}>
            <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
              <button
                type="button"
                className={`filter-pill ${mode === "login" ? "active" : ""}`}
                onClick={() => setMode("login")}
              >
                Sign In
              </button>
              <button
                type="button"
                className={`filter-pill ${mode === "register" ? "active" : ""}`}
                onClick={() => setMode("register")}
              >
                Create Contributor Account
              </button>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="auth-username">Username</label>
              <input
                id="auth-username"
                className="input"
                value={form.username}
                onChange={(e) => setForm({ ...form, username: e.target.value })}
                placeholder="e.g., meera_kitchen"
                required
              />
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="auth-password">Password</label>
              <input
                id="auth-password"
                type="password"
                className="input"
                value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })}
                placeholder="Minimum 6 characters"
                required
              />
            </div>

            {mode === "register" && (
              <>
                <div className="field-group">
                  <label className="field-label" htmlFor="auth-display">Display Name</label>
                  <input
                    id="auth-display"
                    className="input"
                    value={form.display_name}
                    onChange={(e) => setForm({ ...form, display_name: e.target.value })}
                    placeholder="Your name or family archive name"
                    required
                  />
                </div>
                <div className="field-group">
                  <label className="field-label" htmlFor="auth-region">Region (Optional)</label>
                  <select
                    id="auth-region"
                    className="select"
                    value={form.region}
                    onChange={(e) => setForm({ ...form, region: e.target.value })}
                  >
                    <option value="">Select region</option>
                    {REGIONS.map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
                </div>
              </>
            )}

            <button type="submit" className="primary-btn" disabled={submitting}>
              {submitting ? <Loader2 size={16} className="spin" /> : null}
              {mode === "register" ? "Create Account" : "Sign In"}
            </button>

            <div className="account-google-divider">
              <span>or</span>
            </div>

            <GoogleSignInButton onSuccess={() => setNotice("Signed in with Google.")} />
          </form>

          <div style={{ display: "grid", gap: 18 }}>
            <div className="card">
              <h2 className="card-title">
                <Globe size={18} /> Language Preferences
              </h2>
              <p className="card-subtitle">
                Customize your interface language independently from the language used to display recipe ingredients and steps.
              </p>

              <div className="field-group">
                <label className="field-label" htmlFor="guest-ui-lang">
                  {t("uiLanguageLabel")}
                </label>
                <select
                  id="guest-ui-lang"
                  className="select"
                  value={uiLanguage}
                  onChange={(e) => setUiLanguage(e.target.value)}
                >
                  {UI_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.label} ({l.nativeLabel})
                    </option>
                  ))}
                </select>
              </div>

              <div className="field-group">
                <label className="field-label" htmlFor="guest-recipe-lang">
                  {t("recipeLanguageLabel")}
                </label>
                <select
                  id="guest-recipe-lang"
                  className="select"
                  value={recipeLanguage}
                  onChange={(e) => setRecipeLanguage(e.target.value)}
                >
                  {RECIPE_CONTENT_LANGUAGES.map((l) => (
                    <option key={l.code} value={l.code}>
                      {l.name} ({l.nativeName})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="card">
              <h2 className="card-title">
                <Heart size={18} /> Saved Favorites ({favoriteRecipes.length})
              </h2>
              <p className="card-subtitle">
                Guest favorites are saved locally; sign in to keep per-contributor favorites and
                private family collections.
              </p>
              {favoriteRecipes.length === 0 ? (
                <p className="field-hint">No favorite recipes marked yet.</p>
              ) : (
                <div className="sample-list">
                  {favoriteRecipes.map((r) => (
                    <button
                      type="button"
                      key={r.recipe_id}
                      className="sample-item"
                      onClick={() => navigate(`/recipes/${r.recipe_id}`)}
                    >
                      <strong>{r.recipe_name}</strong>
                      <span>{r.region || getLanguageShortName(r.original_language)}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      ) : (
        <div className="two-col-grid">
          <form className="card" onSubmit={handleProfileSave}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 8 }}>
              {user.avatar_url && (
                <img
                  src={user.avatar_url}
                  alt={user.display_name || user.username}
                  className="account-avatar-lg"
                />
              )}
              <div>
                <h2 className="card-title" style={{ marginBottom: 4 }}>
                  Contributor Profile ({user.username})
                </h2>
                <p className="card-subtitle" style={{ marginBottom: 0 }}>
                  Contributions: <strong>{profileData?.stats?.total_contributions ?? 0}</strong> ·
                  Public: <strong>{profileData?.stats?.public_contributions ?? 0}</strong> ·
                  Private: <strong>{profileData?.stats?.private_contributions ?? 0}</strong>
                </p>
              </div>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="prof-display">Display Name</label>
              <input
                id="prof-display"
                className="input"
                value={form.display_name}
                onChange={(e) => setForm({ ...form, display_name: e.target.value })}
              />
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="prof-region">Region</label>
              <select
                id="prof-region"
                className="select"
                value={form.region}
                onChange={(e) => setForm({ ...form, region: e.target.value })}
              >
                <option value="">Unspecified</option>
                {REGIONS.map((r) => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="prof-ui-lang">
                {t("uiLanguageLabel")}
              </label>
              <select
                id="prof-ui-lang"
                className="select"
                value={uiLanguage}
                onChange={(e) => setUiLanguage(e.target.value)}
              >
                {UI_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.label} ({l.nativeLabel})
                  </option>
                ))}
              </select>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="prof-recipe-lang">
                {t("recipeLanguageLabel")}
              </label>
              <select
                id="prof-recipe-lang"
                className="select"
                value={recipeLanguage}
                onChange={(e) => setRecipeLanguage(e.target.value)}
              >
                {RECIPE_CONTENT_LANGUAGES.map((l) => (
                  <option key={l.code} value={l.code}>
                    {l.name} ({l.nativeName})
                  </option>
                ))}
              </select>
            </div>

            <div className="field-group">
              <label className="field-label" htmlFor="prof-bio">Family Culinary Note (Optional)</label>
              <textarea
                id="prof-bio"
                className="textarea"
                rows={3}
                value={form.bio}
                onChange={(e) => setForm({ ...form, bio: e.target.value })}
              />
            </div>

            <button type="submit" className="primary-btn" disabled={submitting}>
              Save Profile
            </button>
          </form>

          <div style={{ display: "grid", gap: 18 }}>
            <div className="card">
              <h2 className="card-title">
                <BookOpen size={18} /> My Contributed Recipes ({profileData?.contributions?.length || 0})
              </h2>
              {(profileData?.contributions || []).length === 0 ? (
                <p className="field-hint">You haven't contributed any recipes yet.</p>
              ) : (
                <div className="sample-list">
                  {profileData.contributions.map((r) => (
                    <button
                      type="button"
                      key={r.recipe_id}
                      className="sample-item"
                      onClick={() => navigate(`/recipes/${r.recipe_id}`)}
                    >
                      <strong>
                        {r.recipe_name} · {r.visibility === "private" ? "Private" : "Public"}
                      </strong>
                      <span>{r.region || getLanguageShortName(r.original_language)}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>

            <div className="card">
              <h2 className="card-title">
                <Heart size={18} /> Saved Favorites ({favoriteRecipes.length})
              </h2>
              {favoriteRecipes.length === 0 ? (
                <p className="field-hint">No favorites saved yet.</p>
              ) : (
                <div className="sample-list">
                  {favoriteRecipes.map((r) => (
                    <button
                      type="button"
                      key={r.recipe_id}
                      className="sample-item"
                      onClick={() => navigate(`/recipes/${r.recipe_id}`)}
                    >
                      <strong>{r.recipe_name}</strong>
                      <span>{getProvenanceLabel(r.provenance)}</span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
