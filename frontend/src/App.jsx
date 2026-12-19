import { useEffect, useRef, useState } from "react";
import { AnimatePresence, MotionConfig, motion } from "motion/react";
import {
  NavLink,
  Route,
  Routes,
  useLocation,
  useNavigate,
} from "react-router-dom";
import {
  BookMarked,
  BookOpen,
  ChefHat,
  ChevronDown,
  Compass,
  Contrast,
  Download,
  FileText,
  Heart,
  House,
  Languages,
  LogOut,
  Menu,
  Mic,
  Search,
  Sparkles,
  Type,
  Upload,
  User,
  X,
} from "lucide-react";

import { fetchHealth } from "./api/client";
import LanguageOnboardingModal from "./components/LanguageOnboardingModal";
import { PageTransition } from "./components/MotionPrimitives";
import PwaInstallModal from "./components/PwaInstallModal";
import { RECIPE_CONTENT_LANGUAGES } from "./constants/languages";
import { PreferencesProvider } from "./context/PreferencesContext";
import { usePreferences } from "./context/usePreferences";
import { WorkflowProvider } from "./context/WorkflowContext";
import { useWorkflow } from "./context/useWorkflow";
import { UI_LANGUAGES } from "./i18n/translations";
import AccountPage from "./pages/AccountPage";
import Dashboard from "./pages/Dashboard";
import GeneratedRecipe from "./pages/GeneratedRecipe";
import GlossaryPage from "./pages/GlossaryPage";
import RecipeDetails from "./pages/RecipeDetails";
import RecipeLibrary from "./pages/RecipeLibrary";
import RecordRecipe from "./pages/RecordRecipe";
import TranscriptReview from "./pages/TranscriptReview";
import UploadRecipe from "./pages/UploadRecipe";
import "./App.css";

function HandiPotMark() {
  return (
    <svg
      width="30"
      height="30"
      viewBox="0 0 36 36"
      fill="none"
      aria-hidden="true"
      className="brand-pot-svg"
    >
      <path
        d="M12 10c-1.8-1.6-1.8-3.4 0-5M18 9c-1.8-1.6-1.8-3.4 0-5M24 10c-1.8-1.6-1.8-3.4 0-5"
        stroke="#c04d28"
        strokeWidth="2.1"
        strokeLinecap="round"
      />
      <path
        d="M7 16.5h22"
        stroke="#9b3a1c"
        strokeWidth="2.6"
        strokeLinecap="round"
      />
      <path
        d="M8.5 18.5h19c0 6.5-3.8 11-9.5 11s-9.5-4.5-9.5-11Z"
        fill="#c04d28"
      />
      <path
        d="M11 21h14"
        stroke="#f7e6d6"
        strokeWidth="1.4"
        strokeLinecap="round"
        opacity="0.7"
      />
    </svg>
  );
}

function AppShell() {
  const location = useLocation();
  const navigate = useNavigate();
  const { draftRecipe, audioJob } = useWorkflow();
  const {
    uiLanguage,
    setUiLanguage,
    recipeLanguage,
    setRecipeLanguage,
    onboardingModalOpen,
    setOnboardingModalOpen,
    canInstallApp,
    isAppInstalled,
    triggerPwaInstall,
    fontSize,
    setFontSize,
    highContrast,
    setHighContrast,
    user,
    logoutUser,
    t,
  } = usePreferences();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileOpen, setProfileOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [quickSearch, setQuickSearch] = useState("");
  const [health, setHealth] = useState(null);
  const [healthError, setHealthError] = useState(false);

  const profileRef = useRef(null);
  const searchInputRef = useRef(null);

  useEffect(() => {
    fetchHealth()
      .then((data) => {
        setHealth(data);
        setHealthError(false);
      })
      .catch(() => {
        setHealthError(true);
      });
  }, []);

  useEffect(() => {
    const onPointerDown = (e) => {
      if (profileRef.current && !profileRef.current.contains(e.target)) {
        setProfileOpen(false);
      }
    };
    const onKeyDown = (e) => {
      if (e.key === "Escape") {
        setProfileOpen(false);
        setSearchOpen(false);
        setMobileMenuOpen(false);
      }
    };
    document.addEventListener("mousedown", onPointerDown);
    document.addEventListener("keydown", onKeyDown);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      document.removeEventListener("keydown", onKeyDown);
    };
  }, []);

  useEffect(() => {
    if (searchOpen && searchInputRef.current) {
      searchInputRef.current.focus();
    }
  }, [searchOpen]);

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);

  const closeAllMenus = () => {
    setMobileMenuOpen(false);
    setProfileOpen(false);
  };

  const cycleFontSize = () => {
    const order = ["normal", "large", "xlarge"];
    const next = order[(order.indexOf(fontSize) + 1) % order.length];
    setFontSize(next);
  };

  const handleQuickSearchSubmit = (e) => {
    e.preventDefault();
    const trimmed = quickSearch.trim();
    setSearchOpen(false);
    navigate(trimmed ? `/library?q=${encodeURIComponent(trimmed)}` : "/library");
  };

  const params = new URLSearchParams(location.search);
  const isFavoritesTab =
    location.pathname === "/library" && params.get("favorites") === "true";
  const isCookbookTab =
    location.pathname === "/cookbook" ||
    (location.pathname === "/library" && params.get("provenance") === "family_contributed");
  const isExploreTab =
    (location.pathname === "/library" && !isFavoritesTab && !isCookbookTab) ||
    location.pathname.startsWith("/recipes/");
  const isProfileTab =
    location.pathname === "/account" || location.pathname.startsWith("/contributors/");

  const userInitial = user?.display_name
    ? user.display_name.trim().charAt(0).toUpperCase()
    : null;

  return (
    <div className="app-shell">
      <LanguageOnboardingModal
        isOpen={onboardingModalOpen}
        onClose={() => setOnboardingModalOpen(false)}
      />
      <PwaInstallModal />

      <header className="site-header">
        <div className="site-header-inner">
          <div className="header-left-group">
            <button
              type="button"
              className="mobile-menu-trigger"
              aria-label="Open menu"
              onClick={() => setMobileMenuOpen(true)}
            >
              <Menu size={20} />
            </button>

            <NavLink to="/" className="brand-logo-link" onClick={closeAllMenus}>
              <HandiPotMark />
              <span className="brand-wordmark">Andaaz Se</span>
            </NavLink>
          </div>

          <nav className="primary-nav-tabs" aria-label="Primary navigation">
            <NavLink
              to="/"
              end
              className={({ isActive }) =>
                `primary-nav-link ${isActive ? "active" : ""}`
              }
            >
              <House size={16} />
              <span>{t("navHome")}</span>
            </NavLink>

            <NavLink
              to="/library"
              className={`primary-nav-link ${isExploreTab ? "active" : ""}`}
            >
              <Compass size={16} />
              <span>{t("navExplore")}</span>
            </NavLink>

            <NavLink
              to="/cookbook"
              className={`primary-nav-link ${isCookbookTab ? "active" : ""}`}
            >
              <BookOpen size={16} />
              <span>{t("navCookbook")}</span>
            </NavLink>

            <NavLink
              to="/library?favorites=true"
              className={`primary-nav-link ${isFavoritesTab ? "active" : ""}`}
            >
              <Heart size={16} />
              <span>{t("navFavourites")}</span>
            </NavLink>
          </nav>

          <div className="header-right-actions">
            <button
              type="button"
              className={`header-icon-btn ${searchOpen ? "active" : ""}`}
              aria-label="Search recipes"
              aria-expanded={searchOpen}
              onClick={() => setSearchOpen((prev) => !prev)}
            >
              <Search size={19} />
            </button>

            {!isAppInstalled ? (
              <button
                type="button"
                className="header-install-btn"
                onClick={triggerPwaInstall}
                aria-label="Install Andaaz Se"
                title={
                  canInstallApp
                    ? "Install Andaaz Se app"
                    : "How to install Andaaz Se in your browser"
                }
              >
                <Download size={15} />
                <span className="header-install-text">Install Andaaz Se</span>
              </button>
            ) : (
              <span className="header-installed-pill" title="Andaaz Se is installed as an app">
                <Sparkles size={13} />
                <span className="header-install-text">Installed</span>
              </span>
            )}

            <button
              type="button"
              className="header-lang-chip"
              aria-label="Configure app and recipe languages"
              onClick={() => setOnboardingModalOpen(true)}
              title="App & Recipe Languages"
            >
              <Languages size={14} />
              <span>{uiLanguage.toUpperCase()}</span>
              <span aria-hidden="true">/</span>
              <span>
                {recipeLanguage === "original"
                  ? "ORIG"
                  : recipeLanguage.split("-")[0].toUpperCase()}
              </span>
            </button>

            <div className="profile-dropdown-wrap" ref={profileRef}>
              <button
                type="button"
                className="profile-pill-btn"
                aria-label="User menu and settings"
                aria-expanded={profileOpen}
                onClick={() => setProfileOpen((prev) => !prev)}
              >
                <span className="profile-avatar-circle">
                  {user?.avatar_url ? (
                    <img src={user.avatar_url} alt="" className="profile-avatar-img" />
                  ) : (
                    userInitial || <User size={15} />
                  )}
                </span>
                <ChevronDown size={14} className="profile-chevron" />
              </button>

              <AnimatePresence>
                {profileOpen && (
                  <motion.div
                    className="profile-menu"
                    role="menu"
                    initial={{ opacity: 0, y: -6, scale: 0.97 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: -6, scale: 0.97 }}
                    transition={{ duration: 0.18, ease: [0.22, 1, 0.36, 1] }}
                  >
                  <div className="profile-menu-header">
                    <strong>{user ? user.display_name : "Kitchen Guest"}</strong>
                    <span>
                      {user
                        ? user.email || `@${user.username}`
                        : "Sign in to save private family recipes"}
                    </span>
                  </div>

                  <div className="profile-menu-group">
                    <NavLink
                      to="/account"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <User size={15} />
                      <span>{t("navAccount")}</span>
                    </NavLink>
                    <NavLink
                      to="/record"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <Mic size={15} />
                      <span>{t("navRecord")}</span>
                    </NavLink>
                    <NavLink
                      to="/upload"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <Upload size={15} />
                      <span>{t("navUpload")}</span>
                    </NavLink>
                    <NavLink
                      to="/transcript-review"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <FileText size={15} />
                      <span>{t("navTranscript")}</span>
                      {audioJob?.transcript && <span className="nav-badge">1</span>}
                    </NavLink>
                    <NavLink
                      to="/recipe-review"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <Sparkles size={15} />
                      <span>{t("navGenerated")}</span>
                      {draftRecipe && <span className="nav-badge">Draft</span>}
                    </NavLink>
                    <NavLink
                      to="/glossary"
                      className="profile-menu-item"
                      onClick={closeAllMenus}
                    >
                      <BookMarked size={15} />
                      <span>{t("navGlossary")}</span>
                    </NavLink>
                  </div>

                  <div className="profile-menu-prefs">
                    <div className="profile-pref-row">
                      <label htmlFor="ui-lang-select">{t("uiLanguageLabel")}</label>
                      <select
                        id="ui-lang-select"
                        className="a11y-btn"
                        aria-label="Interface language"
                        value={uiLanguage}
                        onChange={(e) => setUiLanguage(e.target.value)}
                      >
                        {UI_LANGUAGES.map((l) => (
                          <option key={l.code} value={l.code}>
                            {l.nativeLabel}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="profile-pref-row">
                      <label htmlFor="recipe-lang-select">{t("recipeLanguageLabel")}</label>
                      <select
                        id="recipe-lang-select"
                        className="a11y-btn"
                        aria-label="Default recipe language"
                        value={recipeLanguage}
                        onChange={(e) => setRecipeLanguage(e.target.value)}
                      >
                        {RECIPE_CONTENT_LANGUAGES.map((l) => (
                          <option key={l.code} value={l.code}>
                            {l.nativeName}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="profile-pref-row">
                      <span>{t("fontSize")} & Contrast</span>
                      <div style={{ display: "flex", gap: 6 }}>
                        <button
                          type="button"
                          className={`a11y-btn ${fontSize !== "normal" ? "active" : ""}`}
                          onClick={cycleFontSize}
                          title={t("fontSize")}
                          aria-label={`Cycle text size (current: ${fontSize})`}
                        >
                          <Type size={13} />{" "}
                          {fontSize === "normal"
                            ? "A"
                            : fontSize === "large"
                              ? "A+"
                              : "A++"}
                        </button>
                        <button
                          type="button"
                          className={`a11y-btn ${highContrast ? "active" : ""}`}
                          onClick={() => setHighContrast((v) => !v)}
                          aria-pressed={highContrast}
                          aria-label={t("highContrast")}
                          title={t("highContrast")}
                        >
                          <Contrast size={13} />
                        </button>
                      </div>
                    </div>

                    {!isAppInstalled ? (
                      <button
                        type="button"
                        className="secondary-btn btn-sm"
                        style={{ justifyContent: "center" }}
                        onClick={() => {
                          closeAllMenus();
                          triggerPwaInstall();
                        }}
                      >
                        <Download size={14} />{" "}
                        {canInstallApp ? "Install Andaaz Se" : "Install Andaaz Se (How-To)"}
                      </button>
                    ) : (
                      <div
                        className="badge badge-verified"
                        style={{ justifyContent: "center", width: "100%", padding: "6px 10px" }}
                      >
                        Andaaz Se Installed
                      </div>
                    )}

                    <div className="profile-status-row">
                      {healthError ? (
                        <span className="status-pill err">
                          <span className="status-dot" /> Backend Offline
                        </span>
                      ) : health ? (
                        <span
                          className={`status-pill ${
                            health.ollama_reachable ? "ok" : "warn"
                          }`}
                        >
                          <span className="status-dot" />
                          {health.ollama_reachable
                            ? "Qwen 2.5 3B Ready"
                            : "Backend Online · Ollama Offline"}
                        </span>
                      ) : (
                        <span className="status-pill">Connecting...</span>
                      )}

                      {user && (
                        <button
                          type="button"
                          className="profile-signout-btn"
                          onClick={() => {
                            logoutUser();
                            closeAllMenus();
                          }}
                        >
                          <LogOut size={13} /> Sign out
                        </button>
                      )}
                    </div>
                  </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>

        <AnimatePresence>
          {searchOpen && (
            <motion.div
              className="header-search-bar"
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
            >
              <form onSubmit={handleQuickSearchSubmit} className="header-search-form">
                <Search size={17} color="#7d6a5a" />
                <input
                  ref={searchInputRef}
                  type="search"
                  className="header-search-input"
                  aria-label="Quick search recipes"
                  placeholder={t("searchPlaceholder")}
                  value={quickSearch}
                  onChange={(e) => setQuickSearch(e.target.value)}
                />
                <button type="submit" className="primary-btn" style={{ padding: "8px 16px" }}>
                  Search
                </button>
                <button
                  type="button"
                  className="header-icon-btn"
                  aria-label="Close search"
                  onClick={() => setSearchOpen(false)}
                >
                  <X size={17} />
                </button>
              </form>
            </motion.div>
          )}
        </AnimatePresence>
      </header>

      {/* Mobile slide-over kitchen workflows drawer */}
      <div
        className={`mobile-drawer-backdrop ${mobileMenuOpen ? "open" : ""}`}
        onClick={closeAllMenus}
      />
      <aside
        className={`mobile-drawer ${mobileMenuOpen ? "open" : ""}`}
        aria-label="Mobile navigation"
      >
        <div className="mobile-drawer-head">
          <div className="brand-logo-link">
            <HandiPotMark />
            <span className="brand-wordmark">Andaaz Se</span>
          </div>
          <button
            type="button"
            className="header-icon-btn"
            aria-label="Close navigation"
            onClick={closeAllMenus}
          >
            <X size={18} />
          </button>
        </div>

        <nav className="mobile-drawer-nav">
          <NavLink to="/" end onClick={closeAllMenus}>
            <House size={17} /> {t("navHome")}
          </NavLink>
          <NavLink
            to="/library"
            className={() => (isExploreTab ? "active" : "")}
            onClick={closeAllMenus}
          >
            <Compass size={17} /> {t("navExplore")}
          </NavLink>
          <NavLink
            to="/cookbook"
            className={() => (isCookbookTab ? "active" : "")}
            onClick={closeAllMenus}
          >
            <BookOpen size={17} /> {t("navCookbook")}
          </NavLink>
          <NavLink
            to="/library?favorites=true"
            className={() => (isFavoritesTab ? "active" : "")}
            onClick={closeAllMenus}
          >
            <Heart size={17} /> {t("navFavourites")}
          </NavLink>
          <hr className="mobile-drawer-divider" />
          <NavLink to="/record" onClick={closeAllMenus}>
            <Mic size={17} /> {t("navRecord")}
          </NavLink>
          <NavLink to="/upload" onClick={closeAllMenus}>
            <Upload size={17} /> {t("navUpload")}
          </NavLink>
          <NavLink to="/transcript-review" onClick={closeAllMenus}>
            <FileText size={17} /> {t("navTranscript")}
            {audioJob?.transcript && <span className="nav-badge">1</span>}
          </NavLink>
          <NavLink to="/recipe-review" onClick={closeAllMenus}>
            <Sparkles size={17} /> {t("navGenerated")}
            {draftRecipe && <span className="nav-badge">Draft</span>}
          </NavLink>
          <NavLink to="/glossary" onClick={closeAllMenus}>
            <BookMarked size={17} /> {t("navGlossary")}
          </NavLink>
          <NavLink to="/account" onClick={closeAllMenus}>
            <User size={17} /> {user ? user.display_name : t("navProfile")}
          </NavLink>
          <button
            type="button"
            className="mobile-drawer-action-btn"
            onClick={() => {
              closeAllMenus();
              setOnboardingModalOpen(true);
            }}
          >
            <Languages size={17} /> Language Setup
          </button>
          {!isAppInstalled && (
            <button
              type="button"
              className="mobile-drawer-action-btn"
              onClick={() => {
                closeAllMenus();
                triggerPwaInstall();
              }}
            >
              <Download size={17} /> Install Andaaz Se
            </button>
          )}
        </nav>
      </aside>

      <main className="main-content with-mobile-bottom-nav">
        <AnimatePresence mode="wait" initial={false}>
          <PageTransition key={location.pathname}>
            <Routes location={location}>
              <Route path="/" element={<Dashboard />} />
              <Route path="/record" element={<RecordRecipe />} />
              <Route path="/upload" element={<UploadRecipe />} />
              <Route path="/transcript-review" element={<TranscriptReview />} />
              <Route path="/recipe-review" element={<GeneratedRecipe />} />
              <Route path="/library" element={<RecipeLibrary />} />
              <Route path="/cookbook" element={<RecipeLibrary cookbookMode />} />
              <Route path="/recipes/:recipeId" element={<RecipeDetails />} />
              <Route path="/glossary" element={<GlossaryPage />} />
              <Route path="/account" element={<AccountPage />} />
              <Route path="/contributors/:userId" element={<AccountPage />} />
              <Route path="*" element={<Dashboard />} />
            </Routes>
          </PageTransition>
        </AnimatePresence>
      </main>

      {/* Mobile App Bottom Navigation Bar */}
      <nav className="mobile-bottom-nav" aria-label="App bottom navigation">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `bottom-nav-item ${isActive ? "active" : ""}`
          }
        >
          <House size={20} />
          <span>{t("navHome")}</span>
        </NavLink>

        <NavLink
          to="/library"
          className={`bottom-nav-item ${isExploreTab ? "active" : ""}`}
        >
          <Compass size={20} />
          <span>{t("navExplore")}</span>
        </NavLink>

        <NavLink
          to="/cookbook"
          className={`bottom-nav-item ${isCookbookTab ? "active" : ""}`}
        >
          <ChefHat size={20} />
          <span>{t("navCookbook")}</span>
        </NavLink>

        <NavLink
          to="/library?favorites=true"
          className={`bottom-nav-item ${isFavoritesTab ? "active" : ""}`}
        >
          <Heart size={20} />
          <span>{t("navFavourites")}</span>
        </NavLink>

        <NavLink
          to="/account"
          className={`bottom-nav-item ${isProfileTab ? "active" : ""}`}
        >
          <User size={20} />
          <span>{t("navProfile")}</span>
        </NavLink>
      </nav>
    </div>
  );
}

export default function App() {
  return (
    <MotionConfig reducedMotion="user">
      <PreferencesProvider>
        <WorkflowProvider>
          <AppShell />
        </WorkflowProvider>
      </PreferencesProvider>
    </MotionConfig>
  );
}
