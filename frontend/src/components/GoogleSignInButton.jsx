import { useEffect, useRef, useState } from "react";
import { AlertCircle, Info } from "lucide-react";
import { fetchGoogleConfig, loginWithGoogle } from "../api/client";
import { usePreferences } from "../context/usePreferences";

export default function GoogleSignInButton({ onSuccess }) {
  const {
    uiLanguage,
    recipeLanguage,
    setAuthSession,
  } = usePreferences();

  const [config, setConfig] = useState(null);
  const [loadingConfig, setLoadingConfig] = useState(true);
  const [showSetupNote, setShowSetupNote] = useState(false);
  const [error, setError] = useState("");
  const [signingIn, setSigningIn] = useState(false);
  const btnContainerRef = useRef(null);

  useEffect(() => {
    let active = true;
    fetchGoogleConfig()
      .then((res) => {
        if (active) setConfig(res);
      })
      .catch(() => {
        const envClient = import.meta.env.VITE_GOOGLE_CLIENT_ID || "";
        if (active) {
          setConfig({
            configured: Boolean(envClient),
            client_id: envClient || null,
          });
        }
      })
      .finally(() => {
        if (active) setLoadingConfig(false);
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!config?.configured || !config?.client_id || !btnContainerRef.current) {
      return undefined;
    }

    let cancelled = false;
    const renderGoogleBtn = () => {
      if (cancelled || !window.google?.accounts?.id || !btnContainerRef.current) return;
      window.google.accounts.id.initialize({
        client_id: config.client_id,
        callback: async (response) => {
          if (!response?.credential) return;
          setSigningIn(true);
          setError("");
          try {
            const authRes = await loginWithGoogle({
              idToken: response.credential,
              preferredUiLanguage: uiLanguage,
              preferredRecipeLanguage: recipeLanguage,
            });
            setAuthSession(authRes);
            onSuccess?.(authRes);
          } catch (err) {
            setError(err.message || "Google sign-in verification failed.");
          } finally {
            setSigningIn(false);
          }
        },
      });
      btnContainerRef.current.innerHTML = "";
      window.google.accounts.id.renderButton(btnContainerRef.current, {
        type: "standard",
        theme: "outline",
        size: "large",
        text: "continue_with",
        shape: "pill",
        width: 290,
      });
    };

    if (window.google?.accounts?.id) {
      renderGoogleBtn();
      return () => {
        cancelled = true;
      };
    }

    const existingScript = document.querySelector('script[src="https://accounts.google.com/gsi/client"]');
    const script = existingScript || document.createElement("script");
    if (!existingScript) {
      script.src = "https://accounts.google.com/gsi/client";
      script.async = true;
      script.defer = true;
      document.head.appendChild(script);
    }
    script.addEventListener("load", renderGoogleBtn);

    return () => {
      cancelled = true;
      script.removeEventListener("load", renderGoogleBtn);
    };
  }, [config, uiLanguage, recipeLanguage, setAuthSession, onSuccess]);

  if (loadingConfig) {
    return null;
  }

  return (
    <div style={{ marginBottom: 16 }}>
      {config?.configured ? (
        <div>
          <div ref={btnContainerRef} style={{ minHeight: 42 }} />
          {signingIn && <p className="field-hint">Verifying Google ID token...</p>}
        </div>
      ) : (
        <div className="google-unconfigured-box">
          <button
            type="button"
            className="secondary-btn"
            style={{ width: "100%", justifyContent: "center" }}
            onClick={() => setShowSetupNote((v) => !v)}
          >
            <svg width="17" height="17" viewBox="0 0 24 24" aria-hidden="true">
              <path
                fill="#EA4335"
                d="M12 10.2v3.9h5.4c-.2 1.3-.9 2.4-2 3.1l3.2 2.5c1.9-1.7 3-4.3 3-7.3 0-.7-.1-1.5-.2-2.2H12z"
              />
              <path
                fill="#34A853"
                d="M12 22c2.7 0 5-.9 6.6-2.4l-3.2-2.5c-.9.6-2 .9-3.4.9-2.6 0-4.9-1.8-5.7-4.2H3v2.6C4.6 19.7 8 22 12 22z"
              />
              <path
                fill="#4A90E2"
                d="M6.3 13.8c-.2-.6-.3-1.2-.3-1.8s.1-1.2.3-1.8V7.6H3C2.4 8.9 2 10.4 2 12s.4 3.1 1 4.4l3.3-2.6z"
              />
              <path
                fill="#FBBC05"
                d="M12 6c1.5 0 2.8.5 3.9 1.5l2.9-2.9C17 3 14.7 2 12 2 8 2 4.6 4.3 3 7.6l3.3 2.6C7.1 7.8 9.4 6 12 6z"
              />
            </svg>
            Continue with Google (Requires Client ID)
          </button>

          {showSetupNote && (
            <div className="alert alert-info" style={{ marginTop: 10 }}>
              <Info size={16} style={{ flexShrink: 0, marginTop: 2 }} />
              <div style={{ fontSize: 12.5 }}>
                Google Sign-In is disabled because <code>GOOGLE_CLIENT_ID</code> is not set in the
                backend environment. Configure a Google OAuth 2.0 Web Client ID in{" "}
                <code>backend/.env</code> (no mock login is used).
              </div>
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="alert alert-error" style={{ marginTop: 10 }}>
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}
    </div>
  );
}
