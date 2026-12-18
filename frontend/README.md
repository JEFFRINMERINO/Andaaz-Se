# Andaaz Se frontend

React and Vite client for recording, reviewing and organising family recipes.

## Local development

Use Node 24 and npm. From the frontend folder run

```sh
npm ci
npm run dev
```

Use localhost or HTTPS for microphone access. Keep the same URL and port to access saved recordings. Configure production hosting to serve index.html for /library and /favourites.

## Data and integration

By default the app works without a backend. IndexedDB holds the recipe, recording and optional photo. Local storage holds preferences and favourites. Clearing browser data removes local entries. Use the profile menu to hide the four illustrative recipes. The recording flow does not synthesize transcript text or guess quantities.

To enable the optional service, set `VITE_API_URL=http://localhost:8000` in frontend/.env and restart Vite. Use an API origin without /api, with CORS configured to allow the frontend origin. Do not put secrets in client configuration.

The adapter follows origin/feature/backend. It loads GET /api/recipes and only sends audio after selecting **Send audio for transcription**. It posts file and language_code to /api/audio/upload, polls /api/audio/{job_id}, then posts the transcript to /api/recipes/generate. Review the result before using POST /api/recipes. Photos and cook names stay local. The development backend uses mock jobs and may require a separate status update. Check actual language support with the speech provider before a live demo.

## Checks

```sh
npm run lint
node --test src/recipes.test.js
npm run build
```

## Photography

Locally bundled WebP versions of [Pexels](https://www.pexels.com/license/) photos, cropped responsively in CSS.

- [Family meal](https://www.pexels.com/photo/person-holding-stainless-steel-bowl-with-brown-beans-9345658/)
- [Chicken curry](https://www.pexels.com/photo/stainless-steel-bowl-with-chicken-dish-9609844/)
- [Dosa](https://www.pexels.com/photo/close-up-of-food-12392915/)
- [Biryani](https://www.pexels.com/photo/a-flatlay-of-a-rice-meal-in-a-stainless-steel-bowl-9609869/)
- [Gulab jamun](https://www.pexels.com/photo/close-up-photo-of-gulab-jamun-11887844/)
