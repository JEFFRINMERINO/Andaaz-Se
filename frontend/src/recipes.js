export const languages = {
  'hi-IN': 'Hindi', 'ta-IN': 'Tamil', 'en-IN': 'English', 'ml-IN': 'Malayalam',
  'te-IN': 'Telugu', 'bn-IN': 'Bengali', 'kn-IN': 'Kannada', 'mr-IN': 'Marathi',
  'gu-IN': 'Gujarati', 'pa-IN': 'Punjabi', 'ur-IN': 'Urdu',
}

export function filterEntries(entries, search, language) {
  const term = search.trim().toLowerCase()
  return entries.filter(({ recipe: r, cook }) =>
    (!language || language === r.original_language) &&
    [r.recipe_name, cook, languages[r.original_language], ...r.ingredients.map(i => i.name)]
      .some(value => value?.toLowerCase().includes(term)))
}

export function audioError(file) {
  if (!file?.size) return 'Choose a non-empty audio file.'
  if (file.size > 20 * 1024 * 1024) return 'Choose a recording under 20 MB.'
  if (!/\.(mp3|wav|ogg|webm|m4a)$/i.test(file.name) ||
      (file.type && !/^(audio\/|video\/webm|application\/ogg)/.test(file.type)))
    return 'Choose an MP3, WAV, OGG, WebM or M4A audio file.'
}

export function manualRecipe(id, name, language, transcript, ingredients, method) {
  const lines = s => s.split('\n').map(line => line.trim()).filter(Boolean)
  return {
    recipe_id: id, recipe_name: name.trim(), original_language: language,
    original_transcript: transcript, translated_transcript: null,
    ingredients: lines(ingredients).map(name => ({ name, quantity: null, unit: null, is_approximate: false })),
    steps: lines(method).map((instruction, index) => ({ step_number: index + 1, instruction })),
    audio_reference: null, processing_status: 'draft',
  }
}
