import { useCallback, useEffect, useState } from "react";
import {
  addFavorite,
  fetchFavorites,
  fetchMyProfile,
  removeFavorite,
  updateMyProfile,
} from "../api/client";
import { UI_STRINGS } from "../i18n/translations";
import { PreferencesContext } from "./usePreferences";

const PREFS_KEY = "andaaz_se_prefs_v1";
const VALID_UI_LANGS = ["en", "ta", "hi", "te", "ml", "kn", "bn"];
const VALID_RECIPE_LANGS = [
  "original",
  "en-IN",
  "ta-IN",
  "hi-IN",
  "te-IN",
  "ml-IN",
  "kn-IN",
  "bn-IN",
];

function loadPrefs() {
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    return {
      uiLanguage: VALID_UI_LANGS.includes(parsed.uiLanguage) ? parsed.uiLanguage : "en",
      recipeLanguage: VALID_RECIPE_LANGS.includes(parsed.recipeLanguage)
        ? parsed.recipeLanguage
        : "original",
      onboardingCompleted: Boolean(parsed.onboardingCompleted),
      fontSize: ["normal", "large", "xlarge"].includes(parsed.fontSize)
        ? parsed.fontSize
        : "normal",
      highContrast: Boolean(parsed.highContrast),
      authToken: parsed.authToken || null,
      user: parsed.user || null,
    };
  } catch {
    return {
      uiLanguage: "en",
      recipeLanguage: "original",
      onboardingCompleted: false,
      fontSize: "normal",
      highContrast: false,
      authToken: null,
      user: null,
    };
  }
}

export function PreferencesProvider({ children }) {
  const initial = loadPrefs();
  const [uiLanguage, setUiLanguageState] = useState(initial.uiLanguage);
  const [recipeLanguage, setRecipeLanguageState] = useState(initial.recipeLanguage);
  const [onboardingCompleted, setOnboardingCompletedState] = useState(
    initial.onboardingCompleted
  );
  const [onboardingModalOpen, setOnboardingModalOpen] = useState(false);
  const [fontSize, setFontSize] = useState(initial.fontSize);
  const [highContrast, setHighContrast] = useState(initial.highContrast);
  const [authToken, setAuthToken] = useState(initial.authToken);
  const [user, setUser] = useState(initial.user);
  const [favorites, setFavorites] = useState([]);
  const [installPromptEvent, setInstallPromptEvent] = useState(null);

  useEffect(() => {
    try {
      localStorage.setItem(
        PREFS_KEY,
        JSON.stringify({
          uiLanguage,
          recipeLanguage,
          onboardingCompleted,
          fontSize,
          highContrast,
          authToken,
          user,
        })
      );
      if (authToken) {
        localStorage.setItem("andaaz_auth_token", authToken);
      } else {
        localStorage.removeItem("andaaz_auth_token");
      }
    } catch {
      // Ignore storage errors
    }
  }, [
    uiLanguage,
    recipeLanguage,
    onboardingCompleted,
    fontSize,
    highContrast,
    authToken,
    user,
  ]);

  useEffect(() => {
    document.documentElement.setAttribute("data-font-size", fontSize);
    document.documentElement.setAttribute(
      "data-contrast",
      highContrast ? "high" : "standard"
    );
    document.documentElement.lang = uiLanguage;
  }, [fontSize, highContrast, uiLanguage]);

  useEffect(() => {
    const onBeforeInstall = (e) => {
      e.preventDefault();
      setInstallPromptEvent(e);
    };
    window.addEventListener("beforeinstallprompt", onBeforeInstall);
    return () => window.removeEventListener("beforeinstallprompt", onBeforeInstall);
  }, []);

  const refreshFavorites = useCallback(async () => {
    try {
      const list = await fetchFavorites();
      setFavorites(Array.isArray(list) ? list : []);
    } catch {
      setFavorites([]);
    }
  }, []);

  useEffect(() => {
    Promise.resolve().then(() => refreshFavorites());
  }, [authToken, refreshFavorites]);

  const setUiLanguage = async (nextLang) => {
    if (!VALID_UI_LANGS.includes(nextLang)) return;
    setUiLanguageState(nextLang);
    if (authToken) {
      try {
        const res = await updateMyProfile({ preferred_ui_language: nextLang });
        if (res?.user) setUser(res.user);
      } catch {
        // Ignore offline error while keeping local persistence
      }
    }
  };

  const setRecipeLanguage = async (nextRecipeLang) => {
    if (!VALID_RECIPE_LANGS.includes(nextRecipeLang)) return;
    setRecipeLanguageState(nextRecipeLang);
    if (authToken) {
      try {
        const res = await updateMyProfile({ preferred_recipe_language: nextRecipeLang });
        if (res?.user) setUser(res.user);
      } catch {
        // Ignore offline error while keeping local persistence
      }
    }
  };

  const completeOnboarding = async ({ appLang, recLang }) => {
    const finalApp = VALID_UI_LANGS.includes(appLang) ? appLang : uiLanguage;
    const finalRec = VALID_RECIPE_LANGS.includes(recLang) ? recLang : recipeLanguage;
    setUiLanguageState(finalApp);
    setRecipeLanguageState(finalRec);
    setOnboardingCompletedState(true);
    setOnboardingModalOpen(false);

    if (authToken) {
      try {
        const res = await updateMyProfile({
          preferred_ui_language: finalApp,
          preferred_recipe_language: finalRec,
          onboarding_completed: true,
        });
        if (res?.user) setUser(res.user);
      } catch {
        // Keep saved in localStorage
      }
    }
  };

  const triggerPwaInstall = async () => {
    if (!installPromptEvent) return false;
    installPromptEvent.prompt();
    const choice = await installPromptEvent.userChoice;
    if (choice?.outcome === "accepted") {
      setInstallPromptEvent(null);
      return true;
    }
    return false;
  };

  const setAuthSession = ({ access_token, user: userObj }) => {
    const nextUi =
      userObj?.preferred_ui_language && VALID_UI_LANGS.includes(userObj.preferred_ui_language)
        ? userObj.preferred_ui_language
        : uiLanguage;
    const nextRec =
      userObj?.preferred_recipe_language &&
      VALID_RECIPE_LANGS.includes(userObj.preferred_recipe_language)
        ? userObj.preferred_recipe_language
        : recipeLanguage;
    const nextOnboard =
      typeof userObj?.onboarding_completed === "boolean"
        ? userObj.onboarding_completed || onboardingCompleted
        : onboardingCompleted;

    try {
      if (access_token) {
        localStorage.setItem("andaaz_auth_token", access_token);
      }
      localStorage.setItem(
        PREFS_KEY,
        JSON.stringify({
          uiLanguage: nextUi,
          recipeLanguage: nextRec,
          onboardingCompleted: nextOnboard,
          fontSize,
          highContrast,
          authToken: access_token,
          user: userObj,
        })
      );
    } catch {
      // Ignore storage errors
    }
    setAuthToken(access_token);
    setUser(userObj);
    setUiLanguageState(nextUi);
    setRecipeLanguageState(nextRec);
    setOnboardingCompletedState(nextOnboard);
  };

  const logoutUser = () => {
    try {
      localStorage.removeItem("andaaz_auth_token");
    } catch {
      // Ignore storage errors
    }
    setAuthToken(null);
    setUser(null);
  };

  const refreshUser = async () => {
    if (!authToken) return null;
    try {
      const profile = await fetchMyProfile();
      if (profile?.user) setUser(profile.user);
      return profile;
    } catch {
      logoutUser();
      return null;
    }
  };

  const toggleFavorite = async (recipeId) => {
    const isFav = favorites.includes(recipeId);
    try {
      const res = isFav ? await removeFavorite(recipeId) : await addFavorite(recipeId);
      setFavorites(res.favorites || []);
    } catch {
      // Ignore error
    }
  };

  const t = (key) => UI_STRINGS[uiLanguage]?.[key] || UI_STRINGS.en[key] || key;

  return (
    <PreferencesContext.Provider
      value={{
        uiLanguage,
        setUiLanguage,
        recipeLanguage,
        setRecipeLanguage,
        onboardingCompleted,
        onboardingModalOpen,
        setOnboardingModalOpen,
        completeOnboarding,
        canInstallApp: Boolean(installPromptEvent),
        triggerPwaInstall,
        fontSize,
        setFontSize,
        highContrast,
        setHighContrast,
        authToken,
        user,
        setAuthSession,
        logoutUser,
        refreshUser,
        favorites,
        toggleFavorite,
        refreshFavorites,
        t,
      }}
    >
      {children}
    </PreferencesContext.Provider>
  );
}
