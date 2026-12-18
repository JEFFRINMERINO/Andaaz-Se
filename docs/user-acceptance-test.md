# Andaaz Se — User Acceptance Test (UAT) Plan & Checklist

Use test contributor accounts and synthetic/sample audio or demo transcripts during UAT. Do not upload sensitive private family recordings during pre-production testing.

| # | Scenario | Steps | Expected Result | Verified Status |
|---|---|---|---|---|
| 1 | First-time user registration | Open Profile menu -> Contributor account -> Register username, display name, password | Account created, session persisted, header avatar updates | Automated (`test_auth`) + Browser E2E |
| 2 | Login & Logout | Sign out from Profile menu -> Sign back in via Account page | Token issued/cleared cleanly; private recipes appear only when signed in | Automated + Browser E2E |
| 3 | Interface language selection | Open Profile menu -> Change Interface select (`English` / `தமிழ்` / `हिन्दी`) -> Reload page | UI chrome switches immediately & persists across reload; recipe transcripts remain unaltered | Browser E2E |
| 4 | Recipe discovery | Browse Homepage (Hero, Quotes, Recently Added, Explore by Region, Festival, Popular) | 108+ recipes loaded from API with real WebP photos | Browser E2E (`localhost:4173`) |
| 5 | Recipe search & filters | Use header quick search, Library ingredient/region/`sub_region`/category/language/dietary filters | Filtered pagination & facet counts match backend query | Automated + Browser E2E |
| 6 | Tamil recipe extraction | Enter or speak `ta-IN` transcript on Transcript Review -> Extract with Qwen | Extracts Tamil dish name, ingredients, approximate quantities (`கொஞ்சம்`), and steps verbatim | Live AI Eval (`ta-IN`) |
| 7 | Hindi recipe upload / fallback | Upload `.wav`/`.mp3` with `hi-IN` on Upload Audio | Audio uploads to S3 (`s3_key`); Transcribe returns structured `SubscriptionRequiredException`; Demo Fallback loads Hindi transcript | Live S3 + Backend + Browser E2E |
| 8 | English recipe extraction | Enter English recipe with approximate measures (`"by andaaz"`, `"pinch"`) -> Extract | Approximate flag `is_approximate=true` preserved; missing measures remain `null` | Live AI Eval + Browser E2E |
| 9 | Transcript review & correction | Edit transcript or dish title before running Qwen extraction | Updated transcript preserved verbatim as `original_transcript` | Browser E2E |
| 10 | Separate Translation | Choose target language (`ta-IN`/`hi-IN`/`en-IN`) -> Translate | Translation renders in separate panel/field; `original_transcript` never overwritten | Automated (`6/6`) + Live E2E |
| 11 | Recipe saving | Set status (`draft`/`review`/`published`/`verified`), visibility, and click Save Recipe | Saved cleanly with duplicate check & redirect to Recipe Details | Automated + Browser E2E |
| 12 | Recipe editing | Open contributor recipe -> Click Edit Recipe -> Modify step/ingredient -> Save | Changes persisted via `PUT /api/recipes/{id}` | Automated + Browser E2E |
| 13 | Recipe photographs | Upload JPG/PNG/WebP photo on Review or Details page | Compressed to WebP, stored in S3 (`recipe-images/...`), rendered on hero & card; missing photo renders `/images/fallback-plate.webp` | Automated (`test_images`) + Browser E2E |
| 14 | Favorites | Toggle heart on Homepage card, Library card, or Details page -> Open topbar **Favourites** | `favorites` synced; `/library?favorites=true` shows favourited recipes | Automated + Browser E2E |
| 15 | Family story & heritage timeline | Fill attribution, family collection, occasion, story, original contributor, recorded by, date, history | Rendered inside `"Family Heritage Timeline & Original Audio"` card without fabrication | Automated + Browser E2E |
| 16 | Voice Cooking Mode & timers | Click **Voice Cooking Mode** on Recipe Details -> Step Next/Prev, Read Aloud, `1m`/`5m`/`10m` countdown timer | Speech/step controls and countdown timer operate without errors | Browser E2E |
| 17 | Quantity scaling | Click `+` / `-` Scale Servings on Recipe Details (`4 -> 6`) | Exact numbers scale proportionally; approximate/null amounts stay untouched | Automated + Browser E2E |
| 18 | Cooking assistant & Substitutions | Ask recipe question & inspect substitutions on Recipe Details | Replies grounded strictly in recipe context & clearly marked as AI guidance | Automated + Browser E2E |
| 19 | Mobile responsiveness (`390x844`) | Test Homepage, Library, Recipe Details, Mobile Drawer on mobile viewport | Zero horizontal overflow (`<= 390px`), stacked hero gradient, clean 1-col layout | Browser E2E |
| 20 | Private & Shared access (`Account A` vs `Account B`) | Save `private` and `shared` recipe as Account A; request with Account B & outsider C | Private returns `403` for B/C; Shared allows B when listed in `shared_with` and returns `403` for C | Automated (`test_heritage_security`) |
