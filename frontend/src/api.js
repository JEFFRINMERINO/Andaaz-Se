const base = import.meta.env.VITE_API_URL?.replace(/\/$/, '')
export const connected = Boolean(base)

async function request(path, signal, data) {
  const form = data instanceof FormData
  const response = await fetch(base + '/api/' + path, {
    signal: AbortSignal.any([signal, AbortSignal.timeout(30000)]),
    method: data ? 'POST' : 'GET',
    headers: form || !data ? {} : { 'Content-Type': 'application/json' },
    body: form ? data : JSON.stringify(data),
  })
  if (!response.ok) throw new Error('Recipe service error (' + response.status + '). Please try again.')
  return response.json()
}

export const loadRecipes = signal => request('recipes', signal)
export const saveRecipe = (recipe, signal) => request('recipes', signal, recipe)

export async function extract(file, language, name, signal) {
  const form = new FormData()
  form.append('file', file)
  form.append('language_code', language)
  let job = await request('audio/upload', signal, form)
  for (let i = 0; i < 30; i++) {
    if (job.status === 'failed') throw new Error('Transcription failed. Please check your recording.')
    if (job.status === 'transcribed' && job.transcript?.trim()) {
      return request('recipes/generate', signal, {
        transcript: job.transcript, language_code: language,
        recipe_name: name.trim(), audio_reference: job.job_id,
      })
    }
    await new Promise(resolve => setTimeout(resolve, 2000))
    signal.throwIfAborted()
    job = await request('audio/' + encodeURIComponent(job.job_id), signal)
  }
  throw new Error('No transcript received yet. You can still save the recording locally.')
}
