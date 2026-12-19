# Andaaz Se — Frontend

React 19 + Vite Single Page Application & installable Progressive Web App (PWA) featuring an interactive **Three.js / React Three Fiber 3D Indian Cooking Hero**, **Motion** animations, synchronized quote-and-food storytelling slider, and dual independent App/Recipe language preferences.

## Key Responsibilities

- **3D WebGL Cooking Centerpiece (`CookingPotHero3D.jsx`, `HeroPotCanvas.jsx`)**: Procedural hammered brass *handi*, simmering curry waves, rising bubbles, stirring wooden ladle, volumetric steam, and floating spices using `three` (`0.187`), `@react-three/fiber` (`9.8`), and `@react-three/drei` (`10.7`), code-split with `Suspense` and graceful WebGL fallback (`Hero3DFallback.jsx`).
- **Motion UI & Storytelling (`MotionPrimitives.jsx`, `QuoteStorySlider.jsx`)**: Page transitions, scroll-triggered reveals, shimmer loading skeletons, animated modals (`AnimatePresence`), and a 4-slide synchronized quote & photography slider with `prefers-reduced-motion` support (`motion` `^15.0.3`).
- **Independent Dual-Language UX**:
  - **App Display Language (`en`, `ta`, `hi`, `te`, `ml`, `kn`, `bn`)** via `i18n/translations.js`
  - **Recipe Content Language (`original` + 7 regional codes)** with 2-step `LanguageOnboardingModal.jsx` and per-recipe language override in `RecipeDetails.jsx`.
- **Voice, Upload & Cooking Workflows**: `RecordRecipe.jsx` (`MediaRecorder`), `UploadRecipe.jsx` (XHR upload progress), `TranscriptReview.jsx`, `GeneratedRecipe.jsx` (evidence flags), `RecipeLibrary.jsx` (discovery, filters, `/cookbook`), `AccountPage.jsx` (Google OAuth + contributor profiles + PWA install card), `GlossaryPage.jsx`, and `VoiceCookingMode.jsx`.
- **Installable PWA**: Configured in `public/manifest.webmanifest`, `public/sw.js`, `src/main.jsx` early `beforeinstallprompt`/`appinstalled` capture, and `PwaInstallModal.jsx`.

## Setup

```powershell
Set-Location frontend
npm.cmd install
```

Copy `.env.example` to `.env.local` and point `VITE_API_BASE_URL` to your running FastAPI server (default `http://127.0.0.1:8000` or `http://127.0.0.1:8001`):

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Run & Validate

```powershell
# Start development server
npm.cmd run dev -- --host localhost --port 5173

# Lint codebase
npm.cmd run lint

# Build production bundle into dist/
npm.cmd run build

# Preview production bundle
npm.cmd run preview -- --host localhost --port 4173
```
