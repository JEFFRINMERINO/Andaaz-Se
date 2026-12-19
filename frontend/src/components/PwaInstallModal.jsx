import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import {
  CheckCircle2,
  Compass,
  Download,
  Info,
  MonitorSmartphone,
  Smartphone,
  X,
} from "lucide-react";
import { usePreferences } from "../context/usePreferences";

export default function PwaInstallModal() {
  const {
    canInstallApp,
    isAppInstalled,
    installStatus,
    installGuideOpen,
    setInstallGuideOpen,
    triggerPwaInstall,
  } = usePreferences();

  const [swReady, setSwReady] = useState(false);

  useEffect(() => {
    if (!installGuideOpen || !("serviceWorker" in navigator)) return undefined;
    let active = true;
    navigator.serviceWorker
      .getRegistration()
      .then((reg) => {
        if (active) setSwReady(Boolean(reg?.active || reg?.installing || reg?.waiting));
      })
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [installGuideOpen]);

  return (
    <AnimatePresence>
      {installGuideOpen && (
        <motion.div
          className="onboarding-backdrop"
          role="dialog"
          aria-modal="true"
          aria-label="Install Andaaz Se application"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
          onClick={(e) => {
            if (e.target === e.currentTarget) setInstallGuideOpen(false);
          }}
        >
          <motion.div
            className="onboarding-modal pwa-guide-modal"
            initial={{ opacity: 0, scale: 0.96, y: 14 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 10 }}
            transition={{ duration: 0.24, ease: [0.22, 1, 0.36, 1] }}
          >
        <div className="onboarding-head">
          <div>
            <span className="eyebrow">
              <Smartphone size={13} /> PROGRESSIVE WEB APP
            </span>
            <h2>Install Andaaz Se</h2>
            <p>
              Keep Andaaz Se right on your desktop dock or home screen for fast kitchen access.
            </p>
          </div>
          <button
            type="button"
            className="header-icon-btn"
            aria-label="Close install instructions"
            onClick={() => setInstallGuideOpen(false)}
          >
            <X size={18} />
          </button>
        </div>

        <div className="pwa-status-chips">
          <span className="badge badge-verified">
            <CheckCircle2 size={12} /> Web Manifest Ready
          </span>
          <span className={`badge ${swReady ? "badge-verified" : "badge-draft"}`}>
            <CheckCircle2 size={12} /> Service Worker {swReady ? "Active" : "Checking"}
          </span>
          {isAppInstalled ? (
            <span className="badge badge-aws">Installed Mode Active</span>
          ) : canInstallApp ? (
            <span className="badge badge-verified">One-Click Prompt Ready</span>
          ) : (
            <span className="badge badge-demo">Manual Browser Install</span>
          )}
        </div>

        {isAppInstalled ? (
          <div className="alert alert-success" style={{ marginTop: 14 }}>
            <CheckCircle2 size={18} />
            <span>
              Andaaz Se is already installed on this device. Open it directly from your desktop Apps list or home screen.
            </span>
          </div>
        ) : canInstallApp ? (
          <div className="pwa-direct-box">
            <p style={{ margin: "0 0 12px" }}>
              Your browser is ready to install Andaaz Se immediately.
            </p>
            <button
              type="button"
              className="primary-btn"
              onClick={triggerPwaInstall}
            >
              <Download size={16} /> Install Andaaz Se Now
            </button>
          </div>
        ) : (
          <div className="pwa-browser-steps">
            <div className="alert alert-info" style={{ marginBottom: 14 }}>
              <Info size={17} style={{ flexShrink: 0, marginTop: 2 }} />
              <div style={{ fontSize: 13 }}>
                Your browser has not exposed a one-click install prompt right now
                {installStatus === "dismissed" ? " (prompt was recently dismissed)" : ""}.
                You can install directly from the browser menu:
              </div>
            </div>

            <div className="pwa-step-card">
              <div className="pwa-step-title">
                <MonitorSmartphone size={16} color="#b84a27" />
                <strong>Microsoft Edge (Desktop)</strong>
              </div>
              <ol>
                <li>
                  Click the <strong>App available</strong> icon on the right side of the address bar, or open the{" "}
                  <strong>Settings and more (&hellip;)</strong> menu.
                </li>
                <li>
                  Choose <strong>Apps</strong> &rarr; <strong>Install this site as an app</strong> (or{" "}
                  <strong>Install Andaaz Se</strong>).
                </li>
                <li>
                  Click <strong>Install</strong> to open Andaaz Se in its own standalone app window.
                </li>
              </ol>
            </div>

            <div className="pwa-step-card">
              <div className="pwa-step-title">
                <Compass size={16} color="#b84a27" />
                <strong>Google Chrome &amp; Mobile Browsers</strong>
              </div>
              <ol>
                <li>
                  <strong>Chrome Desktop:</strong> Click the install icon in the address bar, or{" "}
                  <strong>Menu &rarr; Cast, save, and share &rarr; Install page as app&hellip;</strong>
                </li>
                <li>
                  <strong>Android Chrome / Edge:</strong> Tap <strong>Menu (⋮) &rarr; Add to Home screen / Install app</strong>.
                </li>
                <li>
                  <strong>iPhone / iPad Safari:</strong> Tap the <strong>Share</strong> icon &rarr;{" "}
                  <strong>Add to Home Screen</strong>.
                </li>
              </ol>
            </div>

            <p className="field-hint" style={{ marginTop: 10 }}>
              Tip: Browser install options do not appear inside InPrivate / Incognito windows, on non-localhost HTTP links, or if the app is already installed in Edge.
            </p>
          </div>
        )}

        <div className="onboarding-actions" style={{ marginTop: 18 }}>
          <button
            type="button"
            className="secondary-btn"
            onClick={() => setInstallGuideOpen(false)}
          >
            Close
          </button>
        </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
