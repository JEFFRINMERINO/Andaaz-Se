import { useCallback, useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { ChevronLeft, ChevronRight, Pause, Play, Sparkles } from "lucide-react";

const STORY_SLIDES = [
  {
    id: "love-south-indian",
    quote: "The secret ingredient in every traditional recipe is love.",
    attribution: "A warm handmade meal speaks before a single word is said.",
    context: "South Indian Banana Leaf Feast",
    regionTag: "South India · Handmade Heritage",
    image: "/images/slider/slide-1-south-indian-meal.webp",
    alt: "Traditional homemade South Indian meal served on a banana leaf with idlis, medu vadas, rice, sambar, and chutneys in brass bowls",
  },
  {
    id: "grandmother-memories",
    quote: "Every family has a recipe that carries generations of memories.",
    attribution: "Measured not in grams, but by sight, aroma, and 'Andaaz Se'.",
    context: "Grandmother's Morning Tempering",
    regionTag: "Family Kitchen · Oral Tradition",
    image: "/images/slider/slide-2-grandmother-kitchen.webp",
    alt: "Elderly Indian grandmother tempering mustard seeds and curry leaves in a seasoned brass kadai by sunlit kitchen window",
  },
  {
    id: "taste-of-home",
    quote: "A taste of home is a memory that never fades.",
    attribution: "Simmered lentils, golden ghee, and sun-cured pickle bring distant rooms home.",
    context: "Traditional Indian Comfort Thali",
    regionTag: "Comfort Cuisine · Brass Thali",
    image: "/images/slider/slide-3-comfort-meal.webp",
    alt: "Warm Indian comfort meal on a brass plate with yellow dal tadka, basmati rice, phulka rotis, and homemade mango pickle",
  },
  {
    id: "passed-down-stories",
    quote: "Recipes are stories passed down through generations.",
    attribution: "Whole spices, clay vessels, and voices preserved for tomorrow's cooks.",
    context: "Heirloom Spices & Slow Cooking",
    regionTag: "Living Archive · Home Kitchen",
    image: "/images/slider/slide-4-home-kitchen.webp",
    alt: "Traditional Indian home kitchen counter with copper spice bowls, clay pot curry simmering, and wooden rolling pin",
  },
];

const AUTO_ROTATE_MS = 5500;
const EASE_OUT = [0.22, 1, 0.36, 1];

export default function QuoteStorySlider() {
  const prefersReducedMotion = useReducedMotion();
  const [activeIndex, setActiveIndex] = useState(0);
  const [direction, setDirection] = useState(1);
  const [isHovered, setIsHovered] = useState(false);
  const [isFocused, setIsFocused] = useState(false);
  const [manualPaused, setManualPaused] = useState(false);

  const touchStartX = useRef(null);
  const touchStartY = useRef(null);

  const totalSlides = STORY_SLIDES.length;
  const isPaused = isHovered || isFocused || manualPaused;
  const currentSlide = STORY_SLIDES[activeIndex];

  const goToSlide = useCallback(
    (nextIdx, explicitDir = null) => {
      const normalized = ((nextIdx % totalSlides) + totalSlides) % totalSlides;
      if (normalized === activeIndex) return;
      const computedDir =
        explicitDir !== null
          ? explicitDir
          : normalized > activeIndex || (activeIndex === totalSlides - 1 && normalized === 0)
            ? 1
            : -1;
      setDirection(computedDir);
      setActiveIndex(normalized);
    },
    [activeIndex, totalSlides]
  );

  const handleNext = useCallback(() => {
    setDirection(1);
    setActiveIndex((prev) => (prev + 1) % totalSlides);
  }, [totalSlides]);

  const handlePrev = useCallback(() => {
    setDirection(-1);
    setActiveIndex((prev) => (prev - 1 + totalSlides) % totalSlides);
  }, [totalSlides]);

  // Single timeout per activeIndex prevents overlapping timers or animation glitches
  useEffect(() => {
    if (isPaused) return undefined;
    const timerId = window.setTimeout(() => {
      handleNext();
    }, AUTO_ROTATE_MS);
    return () => window.clearTimeout(timerId);
  }, [activeIndex, isPaused, handleNext]);

  const handleTouchStart = (e) => {
    if (e.touches.length !== 1) return;
    touchStartX.current = e.touches[0].clientX;
    touchStartY.current = e.touches[0].clientY;
  };

  const handleTouchEnd = (e) => {
    if (touchStartX.current === null || e.changedTouches.length !== 1) return;
    const deltaX = e.changedTouches[0].clientX - touchStartX.current;
    const deltaY = e.changedTouches[0].clientY - (touchStartY.current ?? 0);
    touchStartX.current = null;
    touchStartY.current = null;

    // Only swipe if horizontal movement clearly dominates vertical scrolling
    if (Math.abs(deltaX) > 42 && Math.abs(deltaX) > Math.abs(deltaY) * 1.2) {
      if (deltaX < 0) {
        handleNext();
      } else {
        handlePrev();
      }
    }
  };

  const slideDuration = prefersReducedMotion ? 0.15 : 0.48;

  return (
    <section
      className="story-slider-section"
      aria-roledescription="carousel"
      aria-label="Synchronized Culinary Heritage Quote and Food Slider"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      onFocusCapture={() => setIsFocused(true)}
      onBlurCapture={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) {
          setIsFocused(false);
        }
      }}
      onTouchStart={handleTouchStart}
      onTouchEnd={handleTouchEnd}
    >
      <div className="story-slider-card">
        <div className="story-slider-media" data-slide-id={currentSlide.id}>
          <AnimatePresence mode="sync" initial={false} custom={direction}>
            <motion.div
              key={currentSlide.id}
              custom={direction}
              className="story-slider-photo-layer"
              initial={
                prefersReducedMotion
                  ? { opacity: 0 }
                  : { opacity: 0, scale: 1.04, x: direction * 26 }
              }
              animate={{ opacity: 1, scale: 1, x: 0 }}
              exit={
                prefersReducedMotion
                  ? { opacity: 0 }
                  : { opacity: 0, scale: 0.985, x: direction * -22 }
              }
              transition={{ duration: slideDuration, ease: EASE_OUT }}
            >
              <img
                src={currentSlide.image}
                alt={currentSlide.alt}
                className="story-slider-img"
              />
              <div className="story-slider-photo-scrim" aria-hidden="true" />
              <div className="story-slider-photo-caption">
                <span>{currentSlide.regionTag}</span>
                <strong>{currentSlide.context}</strong>
              </div>
            </motion.div>
          </AnimatePresence>
        </div>

        <div className="story-slider-content">
          <div className="story-slider-top-row">
            <span className="eyebrow">
              <Sparkles size={13} /> CULINARY MEMORIES · {activeIndex + 1} / {totalSlides}
            </span>
            <button
              type="button"
              className="slider-pause-btn"
              onClick={() => setManualPaused((p) => !p)}
              aria-label={isPaused ? "Resume story slider" : "Pause story slider"}
              title={isPaused ? "Resume auto-rotation" : "Pause auto-rotation"}
            >
              {manualPaused ? <Play size={13} /> : <Pause size={13} />}
              <span>{manualPaused ? "Paused" : isPaused ? "Paused on focus" : "Auto"}</span>
            </button>
          </div>

          <div className="story-slider-quote-stage" aria-live="polite">
            <AnimatePresence mode="wait" initial={false} custom={direction}>
              <motion.blockquote
                key={currentSlide.id}
                custom={direction}
                className="story-slider-blockquote"
                initial={
                  prefersReducedMotion
                    ? { opacity: 0 }
                    : { opacity: 0, y: 12, x: direction * 18 }
                }
                animate={{ opacity: 1, y: 0, x: 0 }}
                exit={
                  prefersReducedMotion
                    ? { opacity: 0 }
                    : { opacity: 0, y: -10, x: direction * -16 }
                }
                transition={{ duration: slideDuration * 0.85, ease: EASE_OUT }}
              >
                <p className="story-slider-quote-text">
                  <span className="story-slider-quote-mark" aria-hidden="true">“</span>
                  {currentSlide.quote}
                  <span className="story-slider-quote-mark" aria-hidden="true">”</span>
                </p>
                <footer className="story-slider-attribution">
                  <strong>{currentSlide.context}</strong>
                  <span>{currentSlide.attribution}</span>
                </footer>
              </motion.blockquote>
            </AnimatePresence>
          </div>

          <div className="story-slider-controls">
            <div className="story-slider-arrows">
              <button
                type="button"
                className="slider-arrow-btn"
                onClick={handlePrev}
                aria-label="Previous story slide"
              >
                <ChevronLeft size={18} />
              </button>
              <button
                type="button"
                className="slider-arrow-btn"
                onClick={handleNext}
                aria-label="Next story slide"
              >
                <ChevronRight size={18} />
              </button>
            </div>

            <div className="story-slider-dots" role="tablist" aria-label="Story slide pagination">
              {STORY_SLIDES.map((slide, idx) => {
                const selected = idx === activeIndex;
                return (
                  <button
                    key={slide.id}
                    type="button"
                    role="tab"
                    aria-selected={selected}
                    aria-label={`Slide ${idx + 1} of ${totalSlides}: ${slide.context}`}
                    className={`story-slider-dot ${selected ? "active" : ""}`}
                    onClick={() => goToSlide(idx)}
                  />
                );
              })}
            </div>
          </div>

          {!isPaused && !prefersReducedMotion && (
            <motion.div
              key={`progress-${activeIndex}`}
              className="story-slider-progress-track"
              aria-hidden="true"
            >
              <motion.div
                className="story-slider-progress-fill"
                initial={{ scaleX: 0 }}
                animate={{ scaleX: 1 }}
                transition={{ duration: AUTO_ROTATE_MS / 1000, ease: "linear" }}
              />
            </motion.div>
          )}
        </div>
      </div>
    </section>
  );
}
