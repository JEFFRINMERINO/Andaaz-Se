export const API_BASE = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

export class ApiError extends Error {
  constructor(message, status, detail) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

function getAuthHeader() {
  try {
    const token = localStorage.getItem("andaaz_auth_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
  } catch {
    return {};
  }
}

async function requestJson(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      ...getAuthHeader(),
      ...(options.body && !(options.body instanceof FormData)
        ? { "Content-Type": "application/json" }
        : {}),
      ...(options.headers || {}),
    },
  });

  let payload;
  try {
    payload = await response.json();
  } catch {
    payload = null;
  }

  if (!response.ok) {
    const detail = payload?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : detail?.message || `Request failed with status ${response.status}`;
    throw new ApiError(message, response.status, detail);
  }

  return payload;
}

export function fetchHealth() {
  return requestJson("/api/health");
}

export function fetchDemoSamples() {
  return requestJson("/api/audio/samples");
}

export function uploadAudioWithProgress({
  file,
  languageCode,
  mockTranscript = null,
  onProgress = null,
}) {
  return new Promise((resolve, reject) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("language_code", languageCode);
    if (mockTranscript !== null && mockTranscript !== undefined) {
      formData.append("mock_transcript", mockTranscript);
    }

    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${API_BASE}/api/audio/upload`);

    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && typeof onProgress === "function") {
        const percent = Math.round((event.loaded / event.total) * 100);
        onProgress(percent);
      }
    };

    xhr.onload = () => {
      let payload;
      try {
        payload = JSON.parse(xhr.responseText);
      } catch {
        payload = null;
      }

      if (xhr.status >= 200 && xhr.status < 300) {
        if (typeof onProgress === "function") {
          onProgress(100);
        }
        resolve(payload);
        return;
      }

      const detail = payload?.detail;
      const message =
        typeof detail === "string"
          ? detail
          : detail?.message || `Upload failed with status ${xhr.status}`;
      reject(new ApiError(message, xhr.status, detail));
    };

    xhr.onerror = () => {
      reject(
        new ApiError(
          "Could not reach the Andaaz Se backend server. Ensure FastAPI is running on port 8000.",
          0,
          null
        )
      );
    };

    xhr.send(formData);
  });
}

export function fetchAudioStatus(jobId) {
  return requestJson(`/api/audio/${encodeURIComponent(jobId)}`);
}

export function submitDemoFallbackTranscript(jobId, transcript, source = "demo_sample") {
  return requestJson(`/api/audio/${encodeURIComponent(jobId)}/demo-transcript`, {
    method: "POST",
    body: JSON.stringify({ transcript, source }),
  });
}

export function generateRecipeWithValidation({
  transcript,
  languageCode,
  recipeName = "Unknown Recipe",
  audioReference = null,
}) {
  return requestJson("/api/recipes/generate-with-validation", {
    method: "POST",
    body: JSON.stringify({
      transcript,
      language_code: languageCode,
      recipe_name: recipeName || "Unknown Recipe",
      audio_reference: audioReference,
    }),
  });
}

export function validateRecipe({
  originalTranscript,
  originalLanguage,
  ingredients,
  steps,
}) {
  return requestJson("/api/recipes/validate", {
    method: "POST",
    body: JSON.stringify({
      original_transcript: originalTranscript,
      original_language: originalLanguage,
      ingredients,
      steps,
    }),
  });
}

export function translateRecipe({ recipe, targetLanguage }) {
  return requestJson("/api/recipes/translate", {
    method: "POST",
    body: JSON.stringify({
      recipe,
      target_language: targetLanguage,
    }),
  });
}

export function saveRecipe(recipe) {
  return requestJson("/api/recipes", {
    method: "POST",
    body: JSON.stringify(recipe),
  });
}

export function updateRecipe(recipeId, recipe) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}`, {
    method: "PUT",
    body: JSON.stringify(recipe),
  });
}

export function deleteRecipe(recipeId) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}`, {
    method: "DELETE",
  });
}

export function fetchRecipes({ q = "", languageCode = "" } = {}) {
  const params = new URLSearchParams();
  if (q && q.trim()) {
    params.set("q", q.trim());
  }
  if (languageCode && languageCode.trim()) {
    params.set("language_code", languageCode.trim());
  }
  const query = params.toString();
  return requestJson(`/api/recipes${query ? `?${query}` : ""}`);
}

export function fetchRecipeById(recipeId) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}`);
}

export function discoverRecipes({
  q = "",
  ingredient = "",
  languageCode = "",
  region = "",
  subRegion = "",
  category = "",
  dietaryType = "",
  provenance = "",
  familyCollection = "",
  favoritesOnly = false,
  page = 1,
  pageSize = 12,
} = {}) {
  const params = new URLSearchParams();
  if (q && q.trim()) params.set("q", q.trim());
  if (ingredient && ingredient.trim()) params.set("ingredient", ingredient.trim());
  if (languageCode) params.set("language_code", languageCode);
  if (region) params.set("region", region);
  if (subRegion) params.set("sub_region", subRegion);
  if (category) params.set("category", category);
  if (dietaryType) params.set("dietary_type", dietaryType);
  if (provenance) params.set("provenance", provenance);
  if (familyCollection) params.set("family_collection", familyCollection);
  if (favoritesOnly) params.set("favorites_only", "true");
  params.set("page", String(page));
  params.set("page_size", String(pageSize));
  return requestJson(`/api/recipes/discover?${params.toString()}`);
}

export function fetchRelatedRecipes(recipeId, limit = 4) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/related?limit=${limit}`);
}

export function checkDuplicateRecipe({
  recipeName,
  originalLanguage,
  originalTranscript = null,
  excludeRecipeId = null,
}) {
  return requestJson("/api/recipes/check-duplicate", {
    method: "POST",
    body: JSON.stringify({
      recipe_name: recipeName,
      original_language: originalLanguage,
      original_transcript: originalTranscript,
      exclude_recipe_id: excludeRecipeId,
    }),
  });
}

export function fetchFavorites() {
  return requestJson("/api/recipes/favorites");
}

export function addFavorite(recipeId) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/favorite`, {
    method: "POST",
  });
}

export function removeFavorite(recipeId) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/favorite`, {
    method: "DELETE",
  });
}

export function fetchAudioPlayback(jobId) {
  return requestJson(`/api/audio/${encodeURIComponent(jobId)}/playback`);
}

export function resolvePlaybackUrl(playbackUrl) {
  if (!playbackUrl) return "";
  if (playbackUrl.startsWith("http://") || playbackUrl.startsWith("https://")) {
    return playbackUrl;
  }
  return `${API_BASE}${playbackUrl}`;
}

export function scaleRecipe(recipeId, { baseServings, targetServings }) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/scale`, {
    method: "POST",
    body: JSON.stringify({
      base_servings: baseServings,
      target_servings: targetServings,
    }),
  });
}

export function fetchSubstitutions(recipeId) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/substitutions`);
}

export function askRecipeAssistant(recipeId, { question, responseLanguage = "en-IN" }) {
  return requestJson(`/api/recipes/${encodeURIComponent(recipeId)}/assistant`, {
    method: "POST",
    body: JSON.stringify({
      question,
      response_language: responseLanguage,
    }),
  });
}

export function fetchGlossary(q = "") {
  const query = q && q.trim() ? `?q=${encodeURIComponent(q.trim())}` : "";
  return requestJson(`/api/cooking/glossary${query}`);
}

export function registerAccount(payload) {
  return requestJson("/api/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loginAccount(payload) {
  return requestJson("/api/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchGoogleConfig() {
  return requestJson("/api/auth/google/config");
}

export function loginWithGoogle({
  idToken,
  preferredUiLanguage = "en",
  preferredRecipeLanguage = "original",
}) {
  return requestJson("/api/auth/google", {
    method: "POST",
    body: JSON.stringify({
      id_token: idToken,
      preferred_ui_language: preferredUiLanguage,
      preferred_recipe_language: preferredRecipeLanguage,
    }),
  });
}

export function fetchMyProfile() {
  return requestJson("/api/auth/me");
}

export function updateMyProfile(payload) {
  return requestJson("/api/auth/me", {
    method: "PUT",
    body: JSON.stringify(payload),
  });
}

export function fetchContributorProfile(userId) {
  return requestJson(`/api/contributors/${encodeURIComponent(userId)}`);
}

export function downloadBackup() {
  return requestJson("/api/recipes/backup");
}

export function uploadRecipeImage({ file, recipeId = null, visibility = "public" }) {
  const formData = new FormData();
  formData.append("file", file);
  if (recipeId) formData.append("recipe_id", recipeId);
  formData.append("visibility", visibility || "public");
  return requestJson("/api/recipes/upload-image", {
    method: "POST",
    body: formData,
  });
}
