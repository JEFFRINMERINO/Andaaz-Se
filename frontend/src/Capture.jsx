import { useEffect, useRef, useState } from 'react'
import { Mic, Square, Upload } from 'lucide-react'
import Dialog from './Dialog'
import { Player, RecipeText } from './Details'
import { languages, manualRecipe, audioError } from './recipes'
import { connected, extract, saveRecipe } from './api'
import { saveLocal } from './storage'

function release(stream) {
  stream?.getTracks().forEach(track => track.stop())
}

function Recorder({ accept, report, setLocked }) {
  const active = useRef(null)
  const [state, setState] = useState('idle')
  const [elapsed, setElapsed] = useState(0)

  useEffect(() => () => {
    const session = active.current
    active.current = null
    release(session?.stream)
    clearInterval(session?.timer)
  }, [])

  async function start() {
    report('')
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      report('Recording needs a supported browser on HTTPS or localhost. You can upload audio instead.')
      return
    }
    setState('requesting')
    setLocked(true)
    const session = {}
    active.current = session
    function finish(error) {
      clearInterval(session.timer)
      release(session.stream)
      if (active.current !== session) return
      active.current = null
      setLocked(false)
      setState('idle')
      if (error) report(error)
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      if (active.current !== session) return release(stream)
      session.stream = stream
      const recorder = new MediaRecorder(stream)
      session.recorder = recorder
      const chunks = []
      let size = 0
      recorder.ondataavailable = e => {
        chunks.push(e.data)
        size += e.data.size
        if (size >= 19 * 1024 * 1024 && recorder.state === 'recording') recorder.stop()
      }
      recorder.onerror = () => finish('Recording interrupted. Please try again.')
      recorder.onstop = () => {
        if (active.current !== session) return
        const type = recorder.mimeType.split(';')[0]
        const ext = type.includes('mp4') ? 'm4a' : type.split('/')[1]
        finish()
        accept(new File(chunks, 'recipe.' + ext, { type }))
      }
      recorder.start(1000)
      setState('recording')
      const startTime = Date.now()
      setElapsed(0)
      session.timer = setInterval(() => setElapsed(Math.floor((Date.now() - startTime) / 1000)), 500)
    } catch {
      finish('Could not access the microphone. Allow microphone access or upload an audio file.')
    }
  }

  return <div className="input-area">
    {state === 'recording' ? <>
      <strong>{String(Math.floor(elapsed / 60)).padStart(2, '0')}:{String(elapsed % 60).padStart(2, '0')}</strong>
      <button className="primary" type="button" onClick={() => active.current.recorder.stop()}><Square fill="currentColor" />Stop recording</button>
    </> : <>
      <button type="button" className="primary" disabled={state !== 'idle'} onClick={start}>
        <Mic />{state === 'idle' ? 'Start recording' : 'Waiting for microphone…'}
      </button>
      <small>Include the ingredients and how to cook them.</small>
    </>}
  </div>
}

export default function Capture({ mode, close, saved }) {
  const [tab, setTab] = useState(mode)
  const [locked, setLocked] = useState(false)
  const [file, setFile] = useState(null)
  const [photo, setPhoto] = useState(null)
  const [language, setLanguage] = useState('hi-IN')
  const [name, setName] = useState('')
  const [cook, setCook] = useState('')
  const [generated, setGenerated] = useState(null)
  const [busy, setBusy] = useState('')
  const [error, report] = useState('')
  const request = useRef(null)
  const [id] = useState(() => crypto.randomUUID())

  useEffect(() => () => request.current?.abort(), [])

  function accept(audio) {
    const message = audioError(audio)
    report(message)
    if (!message) setFile(audio)
  }
  async function perform(task, action) {
    if (!name.trim()) return report('Enter a recipe name.')
    const controller = new AbortController()
    request.current = controller
    setBusy(task)
    report('')
    try {
      await action(controller.signal)
    } catch (err) {
      if (!controller.signal.aborted) report(err.message || 'Something went wrong. Please retry.')
    } finally {
      setBusy('')
    }
  }
  function submit(event) {
    event.preventDefault()
    const fields = new FormData(event.currentTarget)
    perform('Saving…', async signal => {
      const recipe = generated ? { ...generated, recipe_name: name.trim() }
        : manualRecipe(id, name, language, fields.get('transcript'), fields.get('ingredients'), fields.get('method'))
      const entry = { recipe, photo, audio: file, cook: cook.trim(), created: Date.now(), synced: Boolean(generated) }
      if (generated) await saveRecipe(recipe, signal)
      try { await saveLocal(entry) }
      catch { throw new Error((generated ? 'Recipe sent to the service. ' : '') + 'Recording could not be saved. Check browser storage space.') }
      if (!signal.aborted) saved(entry)
    })
  }
  return <Dialog label="Add a recipe" close={close} dismissBackdrop={!file && !locked}>
    <h2>{file ? 'Recipe details' : 'Add a recipe'}</h2>
    <form onSubmit={submit}>
      {!file && <div className="tabs">
        {['record', 'upload'].map(option =>
          <button key={option} type="button" disabled={locked} aria-pressed={tab === option}
            onClick={() => { setTab(option); report('') }}>
            {option === 'record' ? <><Mic />Record</> : <><Upload />Upload audio</>}
          </button>)}
      </div>}
      <label>Spoken language
        <select disabled={!!busy || !!generated || locked} value={language} onChange={e => setLanguage(e.target.value)}>
          {Object.entries(languages).map(([code, label]) => <option key={code} value={code}>{label}</option>)}
        </select>
      </label>
      {!file ? tab === 'record' ?
        <Recorder accept={accept} report={report} setLocked={setLocked} /> :
        <label className="input-area">
          <Upload size={30} />Choose an audio file
          <input type="file" accept=".mp3,.wav,.ogg,.webm,.m4a" onChange={e => {
            if (e.target.files.length) accept(e.target.files[0])
            e.target.value = ''
          }} />
          <small>MP3, WAV, OGG, WebM or M4A · Up to 20 MB</small>
        </label>
        : <>
          <div>
            <Player file={file} />
            <button type="button" disabled={!!busy} className="text" onClick={() => {
              setFile(null); setGenerated(null); report('')
            }}>Replace recording</button>
          </div>
          <label>Recipe name<input required maxLength={100} disabled={!!busy} value={name}
            onChange={e => setName(e.target.value)} placeholder="e.g. Sunday biryani" /></label>
          <label>Cook’s name (optional)<input value={cook} maxLength={55} disabled={!!busy}
            onChange={e => setCook(e.target.value)} placeholder="e.g. Amma" /></label>
          {connected && !generated && <>
            <button disabled={!!busy} type="button" className="secondary" onClick={() =>
              perform('Transcribing…', async signal => setGenerated(await extract(file, language, name, signal)))}>
              Send audio for transcription
            </button>
            <small>This uploads your recording to the configured recipe service. The development backend may return sample text.</small>
          </>}
          {generated && <div>
            <h3>Review before saving</h3>
            <RecipeText recipe={generated} />
            <button className="text" type="button" disabled={!!busy} onClick={() => setGenerated(null)}>Discard generated text</button>
          </div>}
          <label>Dish photo (optional, stored locally)
            <input type="file" accept="image/jpeg,image/webp,image/png" disabled={!!busy} onChange={event => {
              const input = event.target
              const image = input.files[0]
              if (image && (!['image/jpeg', 'image/png', 'image/webp'].includes(image.type) || image.size > 5 * 1024 * 1024)) {
                input.value = ''
                setPhoto(null)
                report('Choose a JPEG, PNG or WebP photo under 5 MB.')
              } else {
                report('')
                setPhoto(image)
              }
            }} />
          </label>
          <details hidden={!!generated}>
            <summary>Add recipe notes (optional)</summary>
            <label>Original transcript<textarea name="transcript" rows="3" /></label>
            <label>Ingredients, one per line<textarea name="ingredients" rows="3" /></label>
            <label>Method, one step per line<textarea name="method" rows="3" /></label>
          </details>
          <button className="primary" type="submit" disabled={!!busy}>{busy || (generated ? 'Save to recipe service' : 'Save recipe')}</button>
        </>}
      {error && <p role="alert">{error}</p>}
      <small>{generated ? 'Recipe text is sent to the server. Playback is available on this browser.' :
        'Saved in this browser only. Keep a copy of important recordings.'}</small>
    </form>
  </Dialog>
}
