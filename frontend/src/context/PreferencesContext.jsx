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

function loadPrefs() {
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    const parsed = raw ? JSON.parse(raw) : {};
    return {
      uiLanguage: ["en", "ta", "hi"].includes(parsed.uiLanguage) ? parsed.uiLanguage : "en",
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
  const [fontSize, setFontSize] = useState(initial.fontSize);
  const [highContrast, setHighContrast] = useState(initial.highContrast);
  const [authToken, setAuthToken] = useState(initial.authToken);
  const [user, setUser] = useState(initial.user);
  const [favorites, setFavorites] = useState([]);

  useEffect(() => {
    try {
      localStorage.setItem(
        PREFS_KEY,
        JSON.stringify({ uiLanguage, fontSize, highContrast, authToken, user })
      );
      if (authToken) {
        localStorage.setItem("andaaz_auth_token", authToken);
      } else {
        localStorage.removeItem("andaaz_auth_token");
      }
    } catch {
      // Ignore storage errors
    }
  }, [uiLanguage, fontSize, highContrast, authToken, user]);

  useEffect(() => {
    document.documentElement.setAttribute("data-font-size", fontSize);
    document.documentElement.setAttribute(
      "data-contrast",
      highContrast ? "high" : "standard"
    );
    document.documentElement.lang = uiLanguage;
  }, [fontSize, highContrast, uiLanguage]);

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
    if (!["en", "ta", "hi"].includes(nextLang)) return;
    setUiLanguageState(nextLang);
    if (authToken) {
      try {
        const res = await updateMyProfile({ preferred_ui_language: nextLang });
        if (res?.user) setUser(res.user);
      } catch {
        // Ignore network errors while persisting preference locally
      }
    }
  };

  const setAuthSession = ({ access_token, user: userObj }) => {
    try {
      if (access_token) {
        localStorage.setItem("andaaz_auth_token", access_token);
      }
      localStorage.setItem(
        PREFS_KEY,
        JSON.stringify({
          uiLanguage:
            userObj?.preferred_ui_language && ["en", "ta", "hi"].includes(userObj.preferred_ui_language)
              ? userObj.preferred_ui_language
              : uiLanguage,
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
    if (userObj?.preferred_ui_language && ["en", "ta", "hi"].includes(userObj.preferred_ui_language)) {
      setUiLanguageState(userObj.preferred_ui_language);
    }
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
