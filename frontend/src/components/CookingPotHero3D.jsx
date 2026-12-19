import { Component, Suspense, lazy, useEffect, useRef, useState } from "react";
import { useReducedMotion } from "motion/react";
import { RotateCw } from "lucide-react";
import Hero3DFallback from "./Hero3DFallback";

const LazyHeroPotCanvas = lazy(() => import("./HeroPotCanvas"));

function detectWebGLSupport() {
  if (typeof window === "undefined") return false;
  try {
    const canvas = document.createElement("canvas");
    return Boolean(
      window.WebGLRenderingContext &&
        (canvas.getContext("webgl2") ||
          canvas.getContext("webgl") ||
          canvas.getContext("experimental-webgl"))
    );
  } catch {
    return false;
  }
}

class CanvasErrorBoundary extends Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }
    return this.props.children;
  }
}

export default function CookingPotHero3D() {
  const reducedMotion = Boolean(useReducedMotion());
  const [webglReady] = useState(() => detectWebGLSupport());
  const [contextLost, setContextLost] = useState(false);
  const [isMobile, setIsMobile] = useState(() =>
    typeof window !== "undefined" ? window.innerWidth <= 767 : false
  );
  const [autoRotate, setAutoRotate] = useState(false);
  const [hovered, setHovered] = useState(false);

  const pointerRef = useRef({ x: 0, y: 0 });
  const dragSpinRef = useRef(0);
  const dragOriginX = useRef(null);

  useEffect(() => {
    const onResize = () => {
      setIsMobile(window.innerWidth <= 767);
    };
    window.addEventListener("resize", onResize, { passive: true });
    return () => window.removeEventListener("resize", onResize);
  }, []);

  const handlePointerMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    if (rect.width > 0 && rect.height > 0) {
      const nx = ((e.clientX - rect.left) / rect.width) * 2 - 1;
      const ny = ((e.clientY - rect.top) / rect.height) * 2 - 1;
      pointerRef.current.x = Math.max(-1, Math.min(1, nx));
      pointerRef.current.y = Math.max(-1, Math.min(1, ny));
    }

    if (dragOriginX.current !== null) {
      const dx = e.clientX - dragOriginX.current;
      dragOriginX.current = e.clientX;
      dragSpinRef.current += dx * 0.012;
    }
  };

  const handlePointerDown = (e) => {
    dragOriginX.current = e.clientX;
  };

  const handlePointerUp = () => {
    dragOriginX.current = null;
  };

  const showFallback = !webglReady || contextLost;

  return (
    <div
      className="hero-3d-stage"
      onPointerMove={handlePointerMove}
      onPointerDown={handlePointerDown}
      onPointerUp={handlePointerUp}
      onPointerCancel={handlePointerUp}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => {
        setHovered(false);
        dragOriginX.current = null;
        pointerRef.current.x = 0;
        pointerRef.current.y = 0;
      }}
      role="region"
      aria-label="Interactive 3D Indian Brass Handi Cooking Scene"
    >
      <div className="hero-3d-glow" aria-hidden="true" />

      {showFallback ? (
        <Hero3DFallback note={!webglReady ? "Static view (WebGL unavailable)" : ""} />
      ) : (
        <CanvasErrorBoundary fallback={<Hero3DFallback />}>
          <Suspense fallback={<Hero3DFallback />}>
            <LazyHeroPotCanvas
              isMobile={isMobile}
              reducedMotion={reducedMotion}
              autoRotate={autoRotate}
              pointerRef={pointerRef}
              dragSpinRef={dragSpinRef}
              hovered={hovered}
              onWebGLError={() => setContextLost(true)}
            />
          </Suspense>
        </CanvasErrorBoundary>
      )}

      {!showFallback && (
        <div className="hero-3d-controls">
          <button
            type="button"
            className={`hero-3d-spin-btn ${autoRotate ? "active" : ""}`}
            onClick={(e) => {
              e.stopPropagation();
              setAutoRotate((v) => !v);
            }}
            aria-pressed={autoRotate}
            title="Toggle gentle 3D pot rotation"
          >
            <RotateCw size={13} className={autoRotate ? "spin-slow" : ""} />
            <span>{autoRotate ? "Rotating Pot" : "Rotate 3D Pot"}</span>
          </button>
          <span className="hero-3d-hint">Drag to turn</span>
        </div>
      )}
    </div>
  );
}
