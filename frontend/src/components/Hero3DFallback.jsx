import RecipeImage from "./RecipeImage";

export default function Hero3DFallback({ note = "" }) {
  return (
    <div className="hero-3d-fallback" role="img" aria-label="Traditional Indian feast">
      <RecipeImage
        src="/images/hero-feast.webp"
        alt="Traditional Indian bowls with steamed rice and curries"
        variant="hero-backdrop"
        eager
      />
      <div className="hero-3d-fallback-vignette" aria-hidden="true" />
      {note && <span className="hero-3d-status-note">{note}</span>}
    </div>
  );
}
