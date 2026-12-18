import { Mic, Upload } from 'lucide-react'

export default function Dashboard({ open }) {
  return (
    <section className="hero">
      <div className="hero-copy">
        <h1>Every recipe<br />has a <em>story.</em></h1>
        <p>Capture family recipes in the voices of the people who know them best.</p>
        <div className="actions">
          <button className="primary" onClick={() => open('record')}><Mic />Record a recipe</button>
          <button className="ghost" onClick={() => open('upload')}><Upload />Upload audio</button>
        </div>
      </div>
    </section>
  )
}
