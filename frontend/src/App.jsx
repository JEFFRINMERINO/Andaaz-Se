import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { ArrowRight, BookOpen, ChevronDown, Heart, House, Languages, Mic, Plus, Search } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Capture from './Capture'
import Dialog from './Dialog'
import Details, { DishPhoto } from './Details'
import { samples } from './samples'
import { filterEntries, languages } from './recipes'
import { listLocal, removeLocal } from './storage'
import { connected, loadRecipes } from './api'
import './App.css'

function Header({ profile, open }) {
  return <header>
    <div className="wrap bar">
      <Link to="/" className="brand"><img src="/favicon.svg" alt="" />Andaaz Se</Link>
      <nav>
        <NavLink to="/"><House />Home</NavLink>
        <NavLink to="/library"><BookOpen />My cookbook</NavLink>
        <NavLink to="/favourites"><Heart />Favourites</NavLink>
      </nav>
      <div className="tools">
        <Link to="/library?search" className="circle" aria-label="Search recipes"><Search /></Link>
        <button className="profile" aria-label="Cookbook settings" onClick={() => open('settings')}>
          <span>{profile.name.slice(0, 1).toUpperCase()}</span><ChevronDown size={16} />
        </button>
      </div>
    </div>
  </header>
}

function Card({ entry, favourite, toggle, open }) {
  const { recipe, photo, cook, audio } = entry
  return <article>
    <button className="recipe" onClick={() => open(entry)}>
      <span className="photo">
        {photo ? <DishPhoto photo={photo} /> : <img className="pot" src="/favicon.svg" alt="" />}
      </span>
      <strong>{recipe.recipe_name}</strong>
      <span className="meta">
        {audio ? <Mic /> : <Languages />}
        {languages[recipe.original_language] || recipe.original_language}
        {cook && <><span className="dot">·</span>{cook}</>}
      </span>
    </button>
    <button className="circle favourite" aria-label={'Favourite ' + recipe.recipe_name}
      aria-pressed={favourite} onClick={() => toggle(recipe.recipe_id)}>
      <Heart fill={favourite ? 'currentColor' : 'none'} />
    </button>
  </article>
}

function Collection({ entries, home, favourites, toggle, open, focus }) {
  const [term, setTerm] = useState('')
  const [language, setLanguage] = useState('')
  const shown = home ? entries.slice(0, 4) : filterEntries(entries, term, language)
  return <section className="collection">
    <div className="heading">
      {home ? <>
        <h2>Recently added</h2>
        <Link className="text" to="/library">View all recipes <ArrowRight /></Link>
      </> : <>
        <h1>{favourites ? 'Favourites' : 'My cookbook'}</h1>
        <button className="primary" onClick={() => open('record')}><Plus />Add recipe</button>
      </>}
    </div>
    {!home && <div className="filters">
      <label className="search"><Search /><input aria-label="Search cookbook" type="search" autoFocus={focus}
        placeholder="Search recipes, ingredients or cooks" value={term} onChange={e => setTerm(e.target.value)} /></label>
      <select aria-label="Filter by language" value={language} onChange={e => setLanguage(e.target.value)}>
        <option value="">All languages</option>
        {[...new Set(entries.map(e => e.recipe.original_language))].map(code =>
          <option key={code} value={code}>{languages[code] || code}</option>)}
      </select>
    </div>}
    <div className="grid">
      {shown.map(entry => <Card key={entry.recipe.recipe_id} entry={entry}
        favourite={entry.favourite} toggle={toggle} open={open} />)}
    </div>
    {!shown.length && <div className="empty">
      {entries.length ? <>
        <h3>No matching recipes</h3>
        <button className="text" onClick={() => { setTerm(''); setLanguage('') }}>Clear filters</button>
      </> : favourites ? <>
        <h3>Keep your favourites here</h3>
        <Link to="/library" className="text">Find a recipe to heart <ArrowRight /></Link>
      </> : <>
        <h3>Your first recipe starts with a voice.</h3>
        <button className="text" onClick={() => open('upload')}>Upload a recording <ArrowRight /></button>
      </>}
    </div>}
    {shown.some(e => e.sample) && <p className="notice">Includes sample recipes. <button onClick={() => open('settings')}>Manage display</button></p>}
  </section>
}

function initialProfile() {
  const defaults = { name: 'Kitchen', samples: true, favourites: ['sample-dosai'] }
  try {
    return JSON.parse(localStorage.getItem('andaaz-profile')) || defaults
  } catch {
    return defaults
  }
}

function App() {
  const { pathname, search } = useLocation()
  const navigate = useNavigate()
  const [profile, setProfile] = useState(initialProfile)
  const [entries, setEntries] = useState([])
  const [remote, setRemote] = useState([])
  const [modal, open] = useState(null)
  const [error, setError] = useState('')
  const home = pathname === '/'
  const favourites = pathname === '/favourites'
  const close = () => open(null)

  useEffect(() => {
    const controller = new AbortController()
    listLocal().then(rows => {
      if (!controller.signal.aborted) setEntries(rows.sort((a, b) => b.created - a.created))
    })
      .catch(() => setError('Unable to load recordings from this browser.'))
    if (connected) loadRecipes(controller.signal).then(rows => setRemote(rows.map(recipe => ({ recipe }))))
      .catch(() => { if (!controller.signal.aborted) setError('Cannot reach the recipe service. Showing local recipes.') })
    return () => controller.abort()
  }, [])

  function update(change) {
    const next = { ...profile, ...change }
    setProfile(next)
    try { localStorage.setItem('andaaz-profile', JSON.stringify(next)) }
    catch { setError('Browser storage unavailable. Your settings will reset on reload.') }
  }
  function toggle(id) {
    const ids = profile.favourites
    update({ favourites: ids.includes(id) ? ids.filter(item => item !== id) : [...ids, id] })
  }
  async function remove(id) {
    await removeLocal(id)
    setEntries(old => old.filter(e => e.recipe.recipe_id !== id))
    if (profile.favourites.includes(id)) toggle(id)
    close()
  }

  const localIds = new Set(entries.map(e => e.recipe.recipe_id))
  const all = [...entries, ...remote.filter(e => !localIds.has(e.recipe.recipe_id)), ...(profile.samples ? samples : [])]
    .map(entry => ({ ...entry, favourite: profile.favourites.includes(entry.recipe.recipe_id) }))

  return <>
    <Header profile={profile} open={open} />
    <main className="wrap">
      {home && <Dashboard open={open} />}
      {error && <p role="alert">{error}</p>}
      <Collection key={pathname + search} entries={favourites ? all.filter(e => e.favourite) : all}
        home={home} favourites={favourites} toggle={toggle} open={open} focus={search === '?search'} />
    </main>
    {modal === 'settings' && <Dialog label="Cookbook settings" close={close}>
      <h2>Cookbook settings</h2>
      <p>These preferences are saved in this browser.</p>
      <form onSubmit={e => {
        e.preventDefault()
        const values = new FormData(e.currentTarget)
        update({ name: values.get('name').trim() || profile.name, samples: values.has('samples') })
        close()
      }}>
        <label>Your name<input name="name" required maxLength={40} defaultValue={profile.name} /></label>
        <label className="check"><input type="checkbox" name="samples" defaultChecked={profile.samples} /> Show sample recipes</label>
        <button className="primary">Save settings</button>
      </form>
    </Dialog>}
    {(modal === 'record' || modal === 'upload') && <Capture mode={modal} close={close} saved={entry => {
      setEntries(old => [entry, ...old.filter(e => e.recipe.recipe_id !== entry.recipe.recipe_id)])
      navigate('/library')
      open(entry)
    }} />}
    {modal?.recipe && <Details entry={modal} close={close} remove={remove} />}
  </>
}

export default App
