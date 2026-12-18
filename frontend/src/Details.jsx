import { useEffect, useRef, useState } from 'react'
import { Mic, Trash2 } from 'lucide-react'
import { languages } from './recipes'
import Dialog from './Dialog'

export function DishPhoto({ photo, className }) {
  const image = useRef(null)
  useEffect(() => {
    if (!(photo instanceof Blob)) return
    const src = URL.createObjectURL(photo)
    image.current.src = src
    return () => URL.revokeObjectURL(src)
  }, [photo])
  return <img ref={image} className={className} src={typeof photo === 'string' ? photo : undefined} alt="" />
}

export function Player({ file }) {
  const player = useRef(null)
  useEffect(() => {
    const src = URL.createObjectURL(file)
    player.current.src = src
    return () => URL.revokeObjectURL(src)
  }, [file])
  return <audio ref={player} controls preload="metadata" aria-label="Original recording" />
}

export function RecipeText({ recipe }) {
  const { ingredients, steps, original_transcript, translated_transcript } = recipe
  return <>
    {ingredients.length > 0 && <>
      <h3>Ingredients</h3>
      <ul>{ingredients.map((i, index) => <li key={index}>
        {i.is_approximate && i.quantity ? 'About ' : ''}
        {[i.quantity, i.unit, i.name].filter(Boolean).join(' ')}
      </li>)}</ul>
    </>}
    {steps.length > 0 && <>
      <h3>Method</h3>
      <ol>{steps.map(step => <li key={step.step_number}>{step.instruction}</li>)}</ol>
    </>}
    {original_transcript && <>
      <h3>In their own words</h3>
      <p className="transcript" lang={recipe.original_language}>{original_transcript}</p>
    </>}
    {translated_transcript && <><h3>Translation</h3><p>{translated_transcript}</p></>}
  </>
}

export default function Details({ entry, close, remove }) {
  const { recipe, cook, audio, photo, sample } = entry
  const [confirm, setConfirm] = useState(false)
  const [error, setError] = useState('')
  return (
    <Dialog label={recipe.recipe_name} close={close}>
      {photo && <DishPhoto className="cover" photo={photo} />}
      <div className="overline">{sample ? 'Sample recipe' : 'Family recipe'}</div>
      <h2>{recipe.recipe_name}</h2>
      <p>{[cook, languages[recipe.original_language] || recipe.original_language].filter(Boolean).join(' · ')}</p>
      {audio && <><h3><Mic size={18} /> Original recording</h3><Player file={audio} /></>}
      <RecipeText recipe={recipe} />
      {audio && !entry.synced && (confirm ?
        <div className="confirm">
          <p>Delete this recipe and its recording from this browser?</p>
          <div className="actions">
            <button className="primary" onClick={() => remove(recipe.recipe_id).catch(() => setError('Unable to delete. Please retry.'))}>Delete permanently</button>
            <button className="secondary" onClick={() => setConfirm(false)}>Cancel</button>
          </div>
          {error && <p role="alert">{error}</p>}
        </div> :
        <button className="text remove" onClick={() => setConfirm(true)}><Trash2 /> Delete local recipe</button>
      )}
    </Dialog>
  )
}
