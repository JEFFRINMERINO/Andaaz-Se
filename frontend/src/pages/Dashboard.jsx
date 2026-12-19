import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "motion/react";
import {
  ArrowRight,
  BookOpen,
  Clock,
  Compass,
  FileText,
  Globe,
  Heart,
  Mic,
  Search,
  Sparkles,
  Upload,
} from "lucide-react";
import { fetchHealth, fetchRecipes } from "../api/client";
import CookingPotHero3D from "../components/CookingPotHero3D";
import {
  FloatingHeritageAccent,
  RecipeCardSkeleton,
  RevealSection,
  StaggerGrid,
} from "../components/MotionPrimitives";
import QuoteStorySlider from "../components/QuoteStorySlider";
import RecipeImage from "../components/RecipeImage";
import {
  SUB_REGIONS,
  getLanguageLabel,
  getLanguageShortName,
  getProvenanceLabel,
} from "../constants/languages";
import { usePreferences } from "../context/usePreferences";

const HERO_EASE = [0.22, 1, 0.36, 1];

const REGION_TAGLINES = {
  "Tamil Nadu": "Tiffin staples, sambar, rasam & filter kaapi",
  Kerala: "Appam, Malabar parotta, sadya & coconut stews",
  Karnataka: "Crispy dosas, bisi bele bath & Mysore sweets",
  "Andhra Pradesh": "Fiery avakaya pickles, gongura & biryanis",
  Telangana: "Tamarind pulihora, spiced chutneys & millet fare",
  "North India": "Parathas, slow-simmered dals, paneer & festive mithai",
  "West India": "Dhokla, modak, thali staples & Kokum drinks",
  "East India": "Mustard curries, pithas, chhena sweets & pickles",
};

export default function Dashboard() {
  const navigate = useNavigate();
  const {
    favorites,
    toggleFavorite,
    recipeLanguage,
    onboardingCompleted,
    setOnboardingModalOpen,
    t,
  } = usePreferences();
  const [recipes, setRecipes] = useState([]);
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [homeQuery, setHomeQuery] = useState("");

  useEffect(() => {
    let active = true;
    Promise.allSettled([fetchRecipes(), fetchHealth()])
      .then(([recipesRes, healthRes]) => {
        if (!active) return;
        if (recipesRes.status === "fulfilled") {
          setRecipes(recipesRes.value || []);
        } else {
          setError(recipesRes.reason?.message || "Could not load saved recipes.");
        }
        if (healthRes.status === "fulfilled") {
          setHealth(healthRes.value);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const uniqueLanguages = new Set(
    recipes.map((r) => r.original_language).filter(Boolean)
  );
  const familyWithPhoto = recipes.filter(
    (r) => r.provenance === "family_contributed" && Boolean(r.image_url)
  );
  const curatedWithPhoto = recipes.filter(
    (r) => r.provenance === "curated_collection" && Boolean(r.image_url)
  );

  // Showcase distinct regional dishes & newly photographed family contributions first on Homepage
  const regionalFeaturedIds = [
    "cur_si_bf_01",
    "cur_ni_dn_03",
    "cur_ni_ln_01",
    "cur_ei_ln_01",
    "cur_wi_sn_01",
    "cur_ni_sn_01",
  ];
  const signaturePick = regionalFeaturedIds
    .map((id) => curatedWithPhoto.find((r) => r.recipe_id === id))
    .filter(Boolean);
  const remaining = recipes.filter(
    (r) =>
      !(r.provenance === "family_contributed" && Boolean(r.image_url)) &&
      !regionalFeaturedIds.includes(r.recipe_id)
  );
  const recentRecipes = [
    ...familyWithPhoto.reverse(),
    ...signaturePick,
    ...remaining,
  ].slice(0, 6);

  const recentIdSet = new Set(recentRecipes.map((r) => r.recipe_id));

  // Festival & Seasonal recipes (from real API data)
  const festivalRecipes = recipes
    .filter((r) => r.category === "Festival" && Boolean(r.image_url))
    .slice(0, 3);

  // Popular recipes (user favorites first, then distinct curated favorites across India)
  const popularSignatureIds = [
    "cur_si_bf_02",
    "cur_ni_bf_02",
    "cur_wi_ln_02",
    "cur_ei_sw_01",
    "cur_ni_sw_02",
    "cur_si_ln_02",
  ];
  const favoritedObjects = recipes.filter((r) => favorites.includes(r.recipe_id));
  const popularCurated = popularSignatureIds
    .map((id) => curatedWithPhoto.find((r) => r.recipe_id === id))
    .filter((r) => r && !recentIdSet.has(r.recipe_id));
  const popularRecipes = [
    ...favoritedObjects,
    ...popularCurated.filter((r) => !favorites.includes(r.recipe_id)),
  ].slice(0, 3);

  const popularIdSet = new Set(popularRecipes.map((r) => r.recipe_id));
  const languageMatched =
    recipeLanguage && recipeLanguage !== "original"
      ? recipes.filter(
          (r) =>
            r.original_language === recipeLanguage &&
            !recentIdSet.has(r.recipe_id)
        )
      : [];
  const recommendedPool = recipes.filter(
    (r) =>
      Boolean(r.image_url) &&
      !recentIdSet.has(r.recipe_id) &&
      !popularIdSet.has(r.recipe_id)
  );
  const recommendedRecipes = [
    ...languageMatched,
    ...recommendedPool.filter((r) => r.original_language !== recipeLanguage),
  ].slice(0, 3);

  // Genuine Family Heritage Stories (only real contributor-written stories, never fabricated)
  const familyStories = recipes
    .filter(
      (r) =>
        r.provenance === "family_contributed" &&
        (r.recipe_story || r.family_attribution || r.heritage_timeline?.recipe_history)
    )
    .slice(-3)
    .reverse();

  const countBySubRegion = (sr) =>
    recipes.filter((r) => r.sub_region === sr || r.region === sr).length;

  const findRegionSample = (sr) =>
    recipes.find((r) => (r.sub_region === sr || r.region === sr) && Boolean(r.image_url)) ||
    null;

  const handleHomeSearch = (e) => {
    e.preventDefault();
    const q = homeQuery.trim();
    navigate(q ? `/library?q=${encodeURIComponent(q)}` : "/library");
  };

  const heroPrefixLines = t("heroLeadPrefix").split("\n");

  const renderRecipeCard = (recipe) => {
    const isFav = favorites.includes(recipe.recipe_id);
    const regionLabel =
      recipe.sub_region || recipe.region || getProvenanceLabel(recipe.provenance);
    const description = recipe.recipe_story || recipe.original_transcript || "";

    return (
      <motion.article
        key={recipe.recipe_id}
        className="recipe-card"
        variants={{
          hidden: { opacity: 0, y: 18, scale: 0.985 },
          visible: {
            opacity: 1,
            y: 0,
            scale: 1,
            transition: { duration: 0.42, ease: HERO_EASE },
          },
        }}
        whileHover={{ y: -5, transition: { duration: 0.2, ease: "easeOut" } }}
        whileTap={{ scale: 0.99 }}
        onClick={() => navigate(`/recipes/${recipe.recipe_id}`)}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            navigate(`/recipes/${recipe.recipe_id}`);
          }
        }}
      >
        <div className="recipe-card-media">
          <RecipeImage recipe={recipe} variant="card" />
          <motion.button
            type="button"
            className={`card-fav-btn ${isFav ? "active" : ""}`}
            aria-label={isFav ? "Remove from favourites" : "Add to favourites"}
            aria-pressed={isFav}
            whileHover={{ scale: 1.08 }}
            whileTap={{ scale: 0.86 }}
            onClick={(e) => {
              e.stopPropagation();
              toggleFavorite(recipe.recipe_id);
            }}
          >
            <Heart size={15} fill={isFav ? "currentColor" : "none"} />
          </motion.button>
        </div>

        <div className="recipe-info">
          <div className="recipe-card-meta">
            <span className="recipe-cuisine-tag">{regionLabel}</span>
            <span className="recipe-language">
              {getLanguageShortName(recipe.original_language)}
            </span>
            {recipe.cooking_time && (
              <span className="recipe-time-tag">
                <Clock size={12} /> {recipe.cooking_time}
              </span>
            )}
          </div>

          <h3>{recipe.recipe_name}</h3>
          <p className="recipe-excerpt">{description}</p>
        </div>
      </motion.article>
    );
  };

  return (
    <div className="page-container home-page-container">
      {/* A. Interactive 3D Hero Centerpiece */}
      <section className="hero-banner hero-3d-layout" aria-label="Andaaz Se Heritage Hero">
        <FloatingHeritageAccent variant="leaf" className="hero-float-motif" />

        <motion.div
          className="hero-banner-content"
          initial="hidden"
          animate="visible"
          variants={{
            hidden: {},
            visible: { transition: { staggerChildren: 0.08 } },
          }}
        >
          <motion.span
            className="hero-eyebrow-pill"
            variants={{
              hidden: { opacity: 0, y: 10 },
              visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: HERO_EASE } },
            }}
          >
            <Sparkles size={13} /> {t("heroEyebrow")}
          </motion.span>

          <motion.h1
            className="hero-headline"
            variants={{
              hidden: { opacity: 0, y: 16 },
              visible: { opacity: 1, y: 0, transition: { duration: 0.52, ease: HERO_EASE } },
            }}
          >
            {heroPrefixLines.map((line, i) => (
              <span key={i}>
                {line}
                {i < heroPrefixLines.length - 1 && <br />}
              </span>
            ))}
            <em className="hero-story-accent">{t("heroLeadAccent")}</em>
          </motion.h1>

          <motion.p
            className="hero-subtitle"
            variants={{
              hidden: { opacity: 0, y: 14 },
              visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: HERO_EASE } },
            }}
          >
            {t("heroDesc")}
          </motion.p>

          <motion.div
            className="hero-cta-row"
            variants={{
              hidden: { opacity: 0, y: 12 },
              visible: { opacity: 1, y: 0, transition: { duration: 0.48, ease: HERO_EASE } },
            }}
          >
            <motion.button
              type="button"
              className="hero-btn-primary"
              whileHover={{ y: -2 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => navigate("/library")}
            >
              <Compass size={17} /> {t("exploreLibraryBtn")}
            </motion.button>
            <motion.button
              type="button"
              className="hero-btn-outline"
              whileHover={{ y: -2 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => navigate("/record")}
            >
              <Mic size={17} /> {t("recordBtn")}
            </motion.button>
            <motion.button
              type="button"
              className="hero-btn-ghost"
              whileHover={{ y: -1 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => navigate("/upload")}
            >
              <Upload size={15} /> {t("uploadBtn")}
            </motion.button>
          </motion.div>
        </motion.div>

        <div className="hero-3d-column">
          <CookingPotHero3D />
        </div>
      </section>

      {/* Food-Discovery Search Bar & Welcome Personalization Strip */}
      <RevealSection className="home-discovery-bar" aria-label="Search heritage recipes" style={{ marginTop: 24 }}>
        <form className="home-search-card" onSubmit={handleHomeSearch}>
          <Search size={19} className="home-search-icon" aria-hidden="true" />
          <input
            type="search"
            className="home-search-input"
            aria-label="Search traditional dishes, ingredients, or regions"
            placeholder={t("searchPlaceholder")}
            value={homeQuery}
            onChange={(e) => setHomeQuery(e.target.value)}
          />
          <motion.button
            type="submit"
            className="primary-btn btn-sm"
            whileTap={{ scale: 0.96 }}
          >
            {t("navExplore")}
          </motion.button>
        </form>

        {!onboardingCompleted && (
          <div className="welcome-onboard-banner">
            <div className="welcome-onboard-copy">
              <Globe size={18} color="#b84a27" />
              <div>
                <strong>{t("onboardingWelcome")}</strong>
                <span>
                  Set your App Display Language and Recipe Language independently.
                </span>
              </div>
            </div>
            <button
              type="button"
              className="secondary-btn btn-sm"
              onClick={() => setOnboardingModalOpen(true)}
            >
              Choose Languages
            </button>
          </div>
        )}
      </RevealSection>

      {/* Special Feature: Synchronized Quote & Food Slider */}
      <QuoteStorySlider />

      {error && (
        <div className="alert alert-error" style={{ marginBottom: 20 }}>
          <span>{error}</span>
        </div>
      )}

      {/* C. Featured & Recently Added Recipes */}
      <RevealSection className="recent-section">
        <div className="recent-section-head">
          <h2>{t("recentHeading")}</h2>
          <button
            type="button"
            className="view-all-link"
            onClick={() => navigate("/library")}
          >
            <span>{t("viewAllRecipes")}</span>
            <ArrowRight size={16} />
          </button>
        </div>

        {loading ? (
          <RecipeCardSkeleton count={6} />
        ) : recentRecipes.length === 0 ? (
          <div className="empty-state">
            <BookOpen size={36} color="#b84a27" />
            <h3>No recipes preserved yet</h3>
            <p>
              Record an audio story, upload a clip, or enter a multilingual transcript
              to extract and save your first family recipe.
            </p>
            <button
              type="button"
              className="primary-btn"
              style={{ marginTop: 14 }}
              onClick={() => navigate("/record")}
            >
              <Mic size={16} /> Preserve First Recipe
            </button>
          </div>
        ) : (
          <StaggerGrid className="recipe-grid">
            {recentRecipes.map(renderRecipeCard)}
          </StaggerGrid>
        )}
      </RevealSection>

      {/* B. Regional Cuisine Explorer */}
      <RevealSection className="home-band" aria-label="Explore by region">
        <div className="recent-section-head">
          <div>
            <span className="eyebrow">
              <Compass size={13} /> CULINARY GEOGRAPHY
            </span>
            <h2 style={{ marginTop: 4 }}>{t("exploreRegionsHeading")}</h2>
          </div>
          <button
            type="button"
            className="view-all-link"
            onClick={() => navigate("/library")}
          >
            <span>Browse all traditions</span>
            <ArrowRight size={16} />
          </button>
        </div>

        <StaggerGrid className="region-explore-grid">
          {SUB_REGIONS.map((sr) => {
            const sample = findRegionSample(sr);
            return (
              <motion.button
                key={sr}
                type="button"
                className="region-tile"
                variants={{
                  hidden: { opacity: 0, y: 14 },
                  visible: { opacity: 1, y: 0, transition: { duration: 0.36, ease: HERO_EASE } },
                }}
                whileHover={{ y: -4, transition: { duration: 0.18 } }}
                whileTap={{ scale: 0.985 }}
                onClick={() => navigate(`/library?sub_region=${encodeURIComponent(sr)}`)}
              >
                {sample && (
                  <div className="region-tile-thumb">
                    <RecipeImage recipe={sample} variant="card" />
                  </div>
                )}
                <div className="region-tile-top">
                  <strong>{sr}</strong>
                  <span className="region-count-pill">
                    {loading ? "—" : countBySubRegion(sr)}
                  </span>
                </div>
                <p>{REGION_TAGLINES[sr] || "Traditional regional recipes"}</p>
              </motion.button>
            );
          })}
        </StaggerGrid>
      </RevealSection>

      {/* Festival & Seasonal Collections */}
      {festivalRecipes.length > 0 && (
        <RevealSection className="home-band" aria-label="Festival and seasonal collections">
          <div className="recent-section-head">
            <div>
              <span className="eyebrow">
                <Sparkles size={13} /> CELEBRATION & TRADITION
              </span>
              <h2 style={{ marginTop: 4 }}>{t("festivalHeading")}</h2>
            </div>
            <button
              type="button"
              className="view-all-link"
              onClick={() => navigate("/library?category=Festival")}
            >
              <span>All festival recipes</span>
              <ArrowRight size={16} />
            </button>
          </div>

          <StaggerGrid className="recipe-grid">
            {festivalRecipes.map(renderRecipeCard)}
          </StaggerGrid>
        </RevealSection>
      )}

      {/* Popular Recipes */}
      {popularRecipes.length > 0 && (
        <RevealSection className="home-band" aria-label="Popular recipes">
          <div className="recent-section-head">
            <div>
              <span className="eyebrow">
                <Heart size={13} /> ARCHIVE HIGHLIGHTS
              </span>
              <h2 style={{ marginTop: 4 }}>{t("popularHeading")}</h2>
            </div>
            <button
              type="button"
              className="view-all-link"
              onClick={() => navigate("/library?favorites=true")}
            >
              <span>Your favourites</span>
              <ArrowRight size={16} />
            </button>
          </div>

          <StaggerGrid className="recipe-grid">
            {popularRecipes.map(renderRecipeCard)}
          </StaggerGrid>
        </RevealSection>
      )}

      {/* Recommended for Your Kitchen */}
      {recommendedRecipes.length > 0 && (
        <RevealSection className="home-band" aria-label="Recommended recipes">
          <div className="recent-section-head">
            <div>
              <span className="eyebrow">
                <Sparkles size={13} />{" "}
                {recipeLanguage !== "original"
                  ? `PREFERENCE: ${getLanguageLabel(recipeLanguage).toUpperCase()}`
                  : "CURATED DISCOVERY"}
              </span>
              <h2 style={{ marginTop: 4 }}>{t("recommendedHeading")}</h2>
            </div>
            <button
              type="button"
              className="view-all-link"
              onClick={() =>
                navigate(
                  recipeLanguage !== "original"
                    ? `/library?lang=${encodeURIComponent(recipeLanguage)}`
                    : "/library"
                )
              }
            >
              <span>{t("viewAllRecipes")}</span>
              <ArrowRight size={16} />
            </button>
          </div>

          <StaggerGrid className="recipe-grid">
            {recommendedRecipes.map(renderRecipeCard)}
          </StaggerGrid>
        </RevealSection>
      )}

      {/* D. Family Heritage Section (Emotional Preservation Narrative + Real Stories) */}
      <RevealSection className="home-band" aria-label="Family heritage stories">
        <div className="recent-section-head">
          <div>
            <span className="eyebrow">
              <FileText size={13} /> VOICES &amp; MEMORIES
            </span>
            <h2 style={{ marginTop: 4 }}>{t("storiesHeading")}</h2>
          </div>
          <button
            type="button"
            className="view-all-link"
            onClick={() => navigate("/account")}
          >
            <span>Contributor archive</span>
            <ArrowRight size={16} />
          </button>
        </div>

        <div className="heritage-mission-banner">
          <div className="heritage-mission-copy">
            <h3>Why digital preservation matters</h3>
            <p>
              Indian home cooking is rarely written down in strict tablespoons. It lives in elders&apos;
              voices, regional names, sensory cues, and &ldquo;andaaz&rdquo; measurements. Andaaz Se
              preserves original transcripts verbatim alongside translations so family memory outlives the moment.
            </p>
          </div>
          <div className="heritage-mission-pillars">
            <div className="heritage-pillar">
              <strong>Original Voices Intact</strong>
              <span>Regional scripts &amp; spoken transcripts never overwritten</span>
            </div>
            <div className="heritage-pillar">
              <strong>Andaaz Preserved</strong>
              <span>Approximate hand-measures kept honest without invented numbers</span>
            </div>
          </div>
        </div>

        {familyStories.length > 0 && (
          <StaggerGrid className="story-grid" style={{ marginTop: 18 }}>
            {familyStories.map((r) => (
              <motion.article
                key={r.recipe_id}
                className="story-card"
                variants={{
                  hidden: { opacity: 0, y: 16 },
                  visible: { opacity: 1, y: 0, transition: { duration: 0.4, ease: HERO_EASE } },
                }}
                whileHover={{ y: -4 }}
                onClick={() => navigate(`/recipes/${r.recipe_id}`)}
                role="button"
                tabIndex={0}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    navigate(`/recipes/${r.recipe_id}`);
                  }
                }}
              >
                <div className="story-card-photo">
                  <RecipeImage recipe={r} variant="card" />
                </div>
                <div className="story-card-body">
                  <span className="recipe-language">
                    {r.family_attribution || r.contributor_name || "Family Contribution"}
                  </span>
                  <h3>{r.recipe_name}</h3>
                  <p>
                    {r.recipe_story || r.heritage_timeline?.recipe_history}
                  </p>
                </div>
              </motion.article>
            ))}
          </StaggerGrid>
        )}
      </RevealSection>

      {/* E. Final Call to Action */}
      <RevealSection className="home-band final-cta-section" aria-label="Preserve a family recipe call to action">
        <div className="final-cta-card">
          <FloatingHeritageAccent variant="cardamom" className="cta-float-motif" />
          <div className="final-cta-copy">
            <span className="eyebrow" style={{ color: "#f1b785" }}>
              <Sparkles size={13} /> PASS IT ON BEFORE IT FADES
            </span>
            <h2>Preserve a dish in your family&apos;s own voice today.</h2>
            <p>
              Sit beside your mother, father, or grandparents, press record in their native language,
              and let Andaaz Se structure ingredients, steps, and memories without losing a single detail.
            </p>
          </div>
          <div className="final-cta-actions">
            <motion.button
              type="button"
              className="hero-btn-primary"
              whileHover={{ y: -2 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => navigate("/record")}
            >
              <Mic size={17} /> {t("recordBtn")}
            </motion.button>
            <motion.button
              type="button"
              className="hero-btn-outline"
              whileHover={{ y: -2 }}
              whileTap={{ scale: 0.97 }}
              onClick={() => navigate("/upload")}
            >
              <Upload size={16} /> {t("uploadBtn")}
            </motion.button>
            <button
              type="button"
              className="hero-btn-ghost"
              onClick={() => navigate("/transcript-review")}
            >
              <FileText size={15} /> {t("enterTranscriptBtn")}
            </button>
          </div>
        </div>
      </RevealSection>

      {/* 10. Elegant Editorial Footer */}
      <footer className="home-heritage-footer expanded">
        <div className="footer-brand-col">
          <strong className="footer-title">Andaaz Se</strong>
          <p>
            Preserving multilingual Indian culinary heritage — keeping original
            voices, stories, and approximate “andaaz” measures intact.
          </p>
          <div className="home-footer-meta">
            <span>
              <strong>{loading ? "—" : recipes.length}</strong> recipes preserved
            </span>
            <span aria-hidden="true">·</span>
            <span>
              <strong>{loading ? "—" : uniqueLanguages.size || 3}</strong> languages
            </span>
            {health && (
              <>
                <span aria-hidden="true">·</span>
                <span>
                  AI: <strong>{health.ai_model}</strong> (
                  {health.ollama_reachable ? "ready" : "offline"})
                </span>
              </>
            )}
          </div>
        </div>

        <div className="footer-links-col">
          <strong>Kitchen Workflows</strong>
          <button type="button" className="text-action-btn" onClick={() => navigate("/record")}>
            Record a recipe
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/upload")}>
            Upload audio
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/transcript-review")}>
            {t("enterTranscriptBtn")}
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/glossary")}>
            {t("navGlossary")}
          </button>
        </div>

        <div className="footer-links-col">
          <strong>Collections</strong>
          <button type="button" className="text-action-btn" onClick={() => navigate("/library")}>
            My cookbook
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/library?category=Festival")}>
            Festival specials
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/library?favorites=true")}>
            Favourites
          </button>
          <button type="button" className="text-action-btn" onClick={() => navigate("/account")}>
            Contributor profile
          </button>
        </div>
      </footer>
    </div>
  );
}
