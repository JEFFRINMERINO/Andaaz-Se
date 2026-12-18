import { useEffect, useState } from "react";
import { BookMarked, Loader2, Search } from "lucide-react";
import { fetchGlossary } from "../api/client";

export default function GlossaryPage() {
  const [query, setQuery] = useState("");
  const [terms, setTerms] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    const id = setTimeout(() => {
      fetchGlossary(query)
        .then((data) => {
          if (active) setTerms(data.terms || []);
        })
        .catch(() => {
          if (active) setTerms([]);
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }, 150);

    return () => {
      active = false;
      clearTimeout(id);
    };
  }, [query]);

  return (
    <div className="page-container">
      <div className="page-header">
        <div>
          <span className="eyebrow">
            <BookMarked size={14} /> CULINARY REFERENCE
          </span>
          <h1>Traditional Terminology Dictionary</h1>
          <p>
            Explore traditional Indian cooking techniques, spice blends, and approximate
            (“Andaaz”) expressions across English, Tamil, and Hindi.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <div className="search-box">
          <Search size={17} />
          <input
            type="search"
            className="input"
            aria-label="Search culinary glossary"
            placeholder="Search terms like Andaaz, Tadka, தாளிப்பு, अंदाज़..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </div>
      </div>

      {loading ? (
        <div className="card" style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <Loader2 size={18} className="spin" /> Loading terminology...
        </div>
      ) : terms.length === 0 ? (
        <div className="empty-state">
          <h3>No matching culinary terms found</h3>
          <p>Try searching for Andaaz, Tadka, Bhuna, Kokum, or Chhena.</p>
        </div>
      ) : (
        <div className="two-col-grid">
          {terms.map((item) => (
            <div className="card" key={item.term_en}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8 }}>
                <h2 className="card-title" style={{ margin: 0 }}>{item.term_en}</h2>
                <span className="badge badge-draft">{item.category}</span>
              </div>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, margin: "10px 0" }}>
                <span className="badge badge-aws">Tamil: {item.term_ta}</span>
                <span className="badge badge-demo">Hindi: {item.term_hi}</span>
              </div>
              <p style={{ margin: 0, fontSize: 14, lineHeight: 1.6, color: "#5e4b3c" }}>
                {item.meaning}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
