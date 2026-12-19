import { useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { motion } from "motion/react";
import {
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Heart,
  Mic,
  Search,
} from "lucide-react";
import { discoverRecipes } from "../api/client";
import { RecipeCardSkeleton, StaggerGrid } from "../components/MotionPrimitives";
import RecipeImage from "../components/RecipeImage";
import {
  CATEGORIES,
  DIETARY_TYPES,
  REGIONS,
  SUB_REGIONS,
  SUPPORTED_LANGUAGES,
  getLanguageShortName,
  getProvenanceLabel,
} from "../constants/languages";
import { usePreferences } from "../context/usePreferences";

export default function RecipeLibrary({ cookbookMode = false }) {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { favorites, toggleFavorite, user, t } = usePreferences();

  const urlQuery = searchParams.get("q") || "";
  const urlFavs = searchParams.get("favorites") === "true";
  const urlRegion = searchParams.get("region") || "";
  const urlSubRegion = searchParams.get("sub_region") || "";
  const urlCategory = searchParams.get("category") || "";
  const urlLang = searchParams.get("lang") || "";

  const [searchQuery, setSearchQuery] = useState(urlQuery);
  const [ingredientFilter, setIngredientFilter] = useState("");
  const [selectedLanguage, setSelectedLanguage] = useState(urlLang);
  const [selectedRegion, setSelectedRegion] = useState(urlRegion);
  const [selectedSubRegion, setSelectedSubRegion] = useState(urlSubRegion);
  const [selectedCategory, setSelectedCategory] = useState(urlCategory);
  const [selectedDietary, setSelectedDietary] = useState("");
  const [selectedProvenance, setSelectedProvenance] = useState(
    cookbookMode ? "family_contributed" : ""
  );
  const [favoritesOnly, setFavoritesOnly] = useState(urlFavs);
  const [page, setPage] = useState(1);

  useEffect(() => {
    const id = Promise.resolve().then(() => {
      setFavoritesOnly(urlFavs);
      setSearchQuery(searchParams.has("q") ? urlQuery : "");
      setSelectedRegion(urlRegion);
      setSelectedSubRegion(urlSubRegion);
      setSelectedCategory(urlCategory);
      setSelectedLanguage(urlLang);
      setSelectedProvenance(cookbookMode ? "family_contributed" : "");
      setPage(1);
    });
    return () => {
      void id;
    };
  }, [
    urlQuery,
    urlFavs,
    urlRegion,
    urlSubRegion,
    urlCategory,
    urlLang,
    cookbookMode,
    searchParams,
  ]);

  const [data, setData] = useState({
    items: [],
    total: 0,
    page: 1,
    total_pages: 1,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      setLoading(true);
      setError("");
      discoverRecipes({
        q: searchQuery,
        ingredient: ingredientFilter,
        languageCode: selectedLanguage,
        region: selectedRegion,
        subRegion: selectedSubRegion,
        category: selectedCategory,
        dietaryType: selectedDietary,
        provenance: selectedProvenance,
        favoritesOnly,
        page,
        pageSize: 12,
      })
        .then((resp) => {
          if (active) setData(resp);
        })
        .catch((err) => {
          if (active) setError(err.message || "Failed to load recipe library.");
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }, 180);

    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [
    searchQuery,
    ingredientFilter,
    selectedLanguage,
    selectedRegion,
    selectedSubRegion,
    selectedCategory,
    selectedDietary,
    selectedProvenance,
    favoritesOnly,
    page,
  ]);

  const resetAll = () => {
    setSearchQuery("");
    setIngredientFilter("");
    setSelectedLanguage("");
    setSelectedRegion("");
    setSelectedSubRegion("");
    setSelectedCategory("");
    setSelectedDietary("");
    setSelectedProvenance(cookbookMode ? "family_contributed" : "");
    setFavoritesOnly(false);
    setPage(1);
  };

  const hasFilters =
    searchQuery ||
    ingredientFilter ||
    selectedLanguage ||
    selectedRegion ||
    selectedSubRegion ||
    selectedCategory ||
    selectedDietary ||
    (!cookbookMode && selectedProvenance) ||
    favoritesOnly;

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <BookOpen size={14} /> {cookbookMode ? "FAMILY COOKBOOK" : "ARCHIVE & DISCOVERY"}
          </span>
          <h1>
            {cookbookMode
              ? user
                ? `${user.display_name || user.username} — ${t("navCookbook")}`
                : t("navCookbook")
              : favoritesOnly
                ? t("navFavourites")
                : t("libraryTitle")}
          </h1>
          <p>
            {cookbookMode
              ? "Family-contributed dishes, voice stories, and preserved kitchen traditions."
              : t("librarySub")}
          </p>
        </div>
        <button
          type="button"
          className="primary-btn"
          onClick={() => navigate("/record")}
        >
          <Mic size={16} /> {t("recordBtn")}
        </button>
      </div>

      <div className="card" style={{ marginBottom: 20 }}>
        <div className="two-col-grid" style={{ gap: 12 }}>
          <div className="search-box">
            <Search size={17} />
            <input
              type="search"
              className="input"
              aria-label="Search recipes"
              placeholder={t("searchPlaceholder")}
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                setPage(1);
              }}
            />
          </div>

          <input
            type="search"
            className="input"
            aria-label="Filter by ingredient"
            placeholder={t("ingredientPlaceholder")}
            value={ingredientFilter}
            onChange={(e) => {
              setIngredientFilter(e.target.value);
              setPage(1);
            }}
          />
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
            gap: 10,
            marginTop: 12,
          }}
        >
          <select
            className="select"
            aria-label="Filter by region"
            value={selectedRegion}
            onChange={(e) => {
              setSelectedRegion(e.target.value);
              setPage(1);
            }}
          >
            <option value="">{t("allRegions")}</option>
            {REGIONS.map((r) => (
              <option key={r} value={r}>{r}</option>
            ))}
          </select>

          <select
            className="select"
            aria-label="Filter by state or tradition"
            value={selectedSubRegion}
            onChange={(e) => {
              setSelectedSubRegion(e.target.value);
              setPage(1);
            }}
          >
            <option value="">All Traditions / States</option>
            {SUB_REGIONS.map((sr) => (
              <option key={sr} value={sr}>{sr}</option>
            ))}
          </select>

          <select
            className="select"
            aria-label="Filter by category"
            value={selectedCategory}
            onChange={(e) => {
              setSelectedCategory(e.target.value);
              setPage(1);
            }}
          >
            <option value="">{t("allCategories")}</option>
            {CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>

          <select
            className="select"
            aria-label="Filter by dietary type"
            value={selectedDietary}
            onChange={(e) => {
              setSelectedDietary(e.target.value);
              setPage(1);
            }}
          >
            <option value="">{t("allDietary")}</option>
            {DIETARY_TYPES.map((d) => (
              <option key={d.value} value={d.value}>{d.label}</option>
            ))}
          </select>

          <select
            className="select"
            aria-label="Filter by provenance"
            value={selectedProvenance}
            onChange={(e) => {
              setSelectedProvenance(e.target.value);
              setPage(1);
            }}
          >
            <option value="">{t("allProvenance")}</option>
            <option value="family_contributed">Family Contributed</option>
            <option value="curated_collection">Curated Collection</option>
            <option value="demonstration">Demonstration</option>
          </select>
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 10,
            marginTop: 14,
          }}
        >
          <div className="filter-pills" role="group" aria-label="Filter by language">
            <button
              type="button"
              className={`filter-pill ${selectedLanguage === "" ? "active" : ""}`}
              onClick={() => {
                setSelectedLanguage("");
                setPage(1);
              }}
            >
              {t("allLanguages")}
            </button>
            {SUPPORTED_LANGUAGES.map((lang) => (
              <button
                type="button"
                key={lang.code}
                className={`filter-pill ${selectedLanguage === lang.code ? "active" : ""}`}
                onClick={() => {
                  setSelectedLanguage(lang.code);
                  setPage(1);
                }}
              >
                {lang.name} ({lang.nativeName})
              </button>
            ))}
            <button
              type="button"
              className={`filter-pill ${favoritesOnly ? "active" : ""}`}
              onClick={() => {
                setFavoritesOnly((v) => !v);
                setPage(1);
              }}
            >
              <Heart size={13} style={{ verticalAlign: "middle", marginRight: 4 }} />
              {t("favoritesOnly")}
            </button>
          </div>

          <span className="field-hint">
            Showing {data.items.length} of {data.total} recipe(s)
          </span>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <RecipeCardSkeleton count={6} />
      ) : data.items.length === 0 ? (
        <div className="empty-state">
          <BookOpen size={36} color="#a84e35" />
          <h3>No matching recipes found</h3>
          <p>
            {hasFilters
              ? "Try clearing one or more filters."
              : "Your recipe archive is currently empty."}
          </p>
          {hasFilters && (
            <button
              type="button"
              className="secondary-btn"
              style={{ marginTop: 12 }}
              onClick={resetAll}
            >
              {t("resetFilters")}
            </button>
          )}
        </div>
      ) : (
        <>
          <StaggerGrid className="recipe-grid">
            {data.items.map((recipe) => {
              const approxCount = (recipe.ingredients || []).filter(
                (i) => i.is_approximate
              ).length;
              const isFav = favorites.includes(recipe.recipe_id);

              return (
                <motion.div
                  key={recipe.recipe_id}
                  className="recipe-card"
                  variants={{
                    hidden: { opacity: 0, y: 16, scale: 0.985 },
                    visible: {
                      opacity: 1,
                      y: 0,
                      scale: 1,
                      transition: { duration: 0.36, ease: [0.22, 1, 0.36, 1] },
                    },
                  }}
                  whileHover={{ y: -5, transition: { duration: 0.2, ease: "easeOut" } }}
                  whileTap={{ scale: 0.99 }}
                  onClick={() => navigate(`/recipes/${recipe.recipe_id}`)}
                  role="button"
                  tabIndex={0}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      navigate(`/recipes/${recipe.recipe_id}`);
                    }
                  }}
                >
                  <div style={{ position: "relative" }}>
                    <RecipeImage recipe={recipe} variant="card" />
                    <span className="recipe-card-badge-overlay">
                      {[recipe.region, recipe.category].filter(Boolean).join(" · ") ||
                        `${recipe.ingredients?.length || 0} ingredients`}
                      {approxCount > 0 ? ` · ${approxCount} approx.` : ""}
                    </span>
                  </div>

                  <div className="recipe-info">
                    <div className="recipe-card-meta">
                      <span className="recipe-language">
                        {getLanguageShortName(recipe.original_language)}
                      </span>
                      <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
                        <span
                          className={`badge ${
                            recipe.provenance === "curated_collection"
                              ? "badge-aws"
                              : recipe.provenance === "demonstration"
                                ? "badge-demo"
                                : "badge-verified"
                          }`}
                        >
                          {getProvenanceLabel(recipe.provenance)}
                        </span>
                        <motion.button
                          type="button"
                          className={`fav-icon-btn ${isFav ? "active" : ""}`}
                          aria-label={isFav ? "Remove favorite" : "Add favorite"}
                          whileTap={{ scale: 1.2 }}
                          onClick={(e) => {
                            e.stopPropagation();
                            toggleFavorite(recipe.recipe_id);
                          }}
                        >
                          <Heart size={14} fill={isFav ? "currentColor" : "none"} />
                        </motion.button>
                      </div>
                    </div>

                    <h3>{recipe.recipe_name}</h3>
                    <p className="recipe-excerpt">{recipe.original_transcript}</p>

                    <div className="recipe-card-footer">
                      <span>
                        {recipe.ingredients?.length || 0} ing · {recipe.steps?.length || 0} steps
                        {recipe.cooking_time ? ` · ${recipe.cooking_time}` : ""}
                        {recipe.difficulty ? ` · ${recipe.difficulty}` : ""}
                      </span>
                      <span style={{ color: "#a84e35", fontWeight: 600 }}>
                        View →
                      </span>
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </StaggerGrid>

          {data.total_pages > 1 && (
            <div className="pagination-bar" role="navigation" aria-label="Pagination">
              <button
                type="button"
                className="secondary-btn btn-sm"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                <ChevronLeft size={15} /> Previous
              </button>
              <span style={{ fontSize: 13.5, fontWeight: 600 }}>
                Page {data.page} of {data.total_pages}
              </span>
              <button
                type="button"
                className="secondary-btn btn-sm"
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => Math.min(data.total_pages, p + 1))}
              >
                Next <ChevronRight size={15} />
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
