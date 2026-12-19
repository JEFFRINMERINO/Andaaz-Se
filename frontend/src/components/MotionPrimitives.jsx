import { motion } from "motion/react";

const EASE_OUT = [0.22, 1, 0.36, 1];

/**
 * Smooth route-level page entrance transition respecting MotionConfig reducedMotion.
 */
export function PageTransition({ children, className = "" }) {
  return (
    <motion.div
      className={className}
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -8 }}
      transition={{ duration: 0.32, ease: EASE_OUT }}
    >
      {children}
    </motion.div>
  );
}

/**
 * Scroll-triggered editorial section reveal.
 */
export function RevealSection({
  children,
  className = "",
  delay = 0,
  as = "section",
  ...rest
}) {
  const Component = motion[as] || motion.section;
  return (
    <Component
      className={className}
      initial={{ opacity: 0, y: 18 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: 0.1 }}
      transition={{ duration: 0.48, delay, ease: EASE_OUT }}
      {...rest}
    >
      {children}
    </Component>
  );
}

/**
 * Staggered container for grids of recipe cards or regional tiles.
 */
export function StaggerGrid({ children, className = "", style }) {
  return (
    <motion.div
      className={className}
      style={style}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, amount: 0.08 }}
      variants={{
        hidden: {},
        visible: {
          transition: {
            staggerChildren: 0.055,
          },
        },
      }}
    >
      {children}
    </motion.div>
  );
}

/**
 * Individual staggered item with gentle hover elevation and tap feedback.
 */
export function StaggerCard({ children, className = "", ...props }) {
  return (
    <motion.div
      className={className}
      variants={{
        hidden: { opacity: 0, y: 16, scale: 0.985 },
        visible: {
          opacity: 1,
          y: 0,
          scale: 1,
          transition: { duration: 0.4, ease: EASE_OUT },
        },
      }}
      whileHover={{ y: -4, transition: { duration: 0.2, ease: "easeOut" } }}
      whileTap={{ scale: 0.99 }}
      {...props}
    >
      {children}
    </motion.div>
  );
}

/**
 * Warm ivory shimmer skeleton card used while recipe archive data loads.
 */
export function RecipeCardSkeleton({ count = 3 }) {
  return (
    <div className="recipe-grid" aria-busy="true" aria-label="Loading recipes">
      {Array.from({ length: count }).map((_, idx) => (
        <div key={idx} className="skeleton-recipe-card">
          <div className="skeleton-shimmer skeleton-media" />
          <div className="skeleton-body">
            <div className="skeleton-pill-row">
              <div className="skeleton-shimmer skeleton-pill" />
              <div className="skeleton-shimmer skeleton-pill short" />
            </div>
            <div className="skeleton-shimmer skeleton-title" />
            <div className="skeleton-shimmer skeleton-line" />
            <div className="skeleton-shimmer skeleton-line short" />
          </div>
        </div>
      ))}
    </div>
  );
}

/**
 * Subtle decorative heritage botanical/spice motif with gentle floating motion.
 */
export function FloatingHeritageAccent({ className = "", variant = "cardamom" }) {
  return (
    <motion.div
      className={`floating-heritage-accent ${className}`}
      aria-hidden="true"
      animate={{
        y: [0, -7, 0],
        rotate: variant === "leaf" ? [-2, 2, -2] : [0, 3, 0],
      }}
      transition={{
        duration: 6.5,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    >
      {variant === "leaf" ? (
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none">
          <path
            d="M8 38C10 20 22 10 40 8C38 26 28 38 8 38Z"
            stroke="currentColor"
            strokeWidth="1.6"
            fill="currentColor"
            fillOpacity="0.08"
          />
          <path d="M8 38C19 27 28 19 40 8" stroke="currentColor" strokeWidth="1.3" />
        </svg>
      ) : (
        <svg width="44" height="44" viewBox="0 0 44 44" fill="none">
          <circle cx="22" cy="22" r="14" stroke="currentColor" strokeWidth="1.4" strokeDasharray="3 4" />
          <circle cx="22" cy="22" r="6" fill="currentColor" fillOpacity="0.16" />
        </svg>
      )}
    </motion.div>
  );
}
