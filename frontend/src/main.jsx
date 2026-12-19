import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "./index.css";
import App from "./App.jsx";

window.__andaazDeferredInstallPrompt = window.__andaazDeferredInstallPrompt || null;
window.__andaazAppInstalled = Boolean(
  window.matchMedia?.("(display-mode: standalone)").matches ||
    window.navigator?.standalone === true
);

// Capture beforeinstallprompt & appinstalled immediately before React mounts
window.addEventListener("beforeinstallprompt", (event) => {
  event.preventDefault();
  window.__andaazDeferredInstallPrompt = event;
  window.dispatchEvent(new CustomEvent("andaaz-install-state"));
});

window.addEventListener("appinstalled", () => {
  window.__andaazDeferredInstallPrompt = null;
  window.__andaazAppInstalled = true;
  window.dispatchEvent(new CustomEvent("andaaz-install-state"));
});

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => {
    navigator.serviceWorker.register("/sw.js").catch(() => {
      // Service worker registration is optional in non-HTTPS environments
    });
  });
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>
);
