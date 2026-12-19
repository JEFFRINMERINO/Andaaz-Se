import { useState } from "react";
import { AnimatePresence, motion } from "motion/react";
import { ArrowRight, Check, Languages, Sparkles, X } from "lucide-react";
import { RECIPE_CONTENT_LANGUAGES } from "../constants/languages";
import { usePreferences } from "../context/usePreferences";
import { UI_LANGUAGES } from "../i18n/translations";

export default function LanguageOnboardingModal({ isOpen, onClose }) {
  const {
    uiLanguage,
    recipeLanguage,
    completeOnboarding,
    t,
  } = usePreferences();

  const [step, setStep] = useState(1);
  const [selectedUi, setSelectedUi] = useState(uiLanguage);
  const [selectedRecipe, setSelectedRecipe] = useState(recipeLanguage);
  const [saving, setSaving] = useState(false);

  const handleFinish = async () => {
    setSaving(true);
    try {
      await completeOnboarding({
        appLang: selectedUi,
        recLang: selectedRecipe,
      });
      setStep(1);
      onClose?.();
    } finally {
      setSaving(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          className="onboarding-backdrop"
          role="dialog"
          aria-modal="true"
          aria-label="Language preferences onboarding"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
        >
          <motion.div
            className="onboarding-modal"
            initial={{ opacity: 0, scale: 0.96, y: 14 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 10 }}
            transition={{ duration: 0.24, ease: [0.22, 1, 0.36, 1] }}
          >
        <div className="onboarding-head">
          <div>
            <span className="eyebrow">
              <Sparkles size={13} /> STEP {step} OF 2
            </span>
            <h2>{t("onboardingWelcome")}</h2>
            <p>{t("onboardingTagline")}</p>
          </div>
          <button
            type="button"
            className="header-icon-btn"
            aria-label="Close onboarding"
            onClick={onClose}
          >
            <X size={18} />
          </button>
        </div>

        <div className="onboarding-progress" aria-hidden="true">
          <div className={`onboarding-bar ${step >= 1 ? "active" : ""}`} />
          <div className={`onboarding-bar ${step >= 2 ? "active" : ""}`} />
        </div>

        {step === 1 ? (
          <div className="onboarding-body">
            <h3>1. Choose App Display Language</h3>
            <p className="field-hint">
              Controls navigation tabs, buttons, menus, headings, and notifications across Andaaz Se.
            </p>
            <div className="lang-choice-grid" role="radiogroup" aria-label="App Display Language">
              {UI_LANGUAGES.map((lang) => {
                const active = selectedUi === lang.code;
                return (
                  <button
                    key={lang.code}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    className={`lang-choice-card ${active ? "active" : ""}`}
                    onClick={() => setSelectedUi(lang.code)}
                  >
                    <strong>{lang.nativeLabel}</strong>
                    <span>{lang.label}</span>
                    {active && <Check size={15} className="lang-check" />}
                  </button>
                );
              })}
            </div>

            <div className="onboarding-actions">
              <button
                type="button"
                className="ghost-btn"
                onClick={handleFinish}
                disabled={saving}
              >
                Skip for now
              </button>
              <button
                type="button"
                className="primary-btn"
                onClick={() => setStep(2)}
              >
                Next: Recipe Language <ArrowRight size={16} />
              </button>
            </div>
          </div>
        ) : (
          <div className="onboarding-body">
            <h3>2. Choose Recipe Content Language</h3>
            <p className="field-hint">
              Independent from your App Language! For example, browse buttons in English while
              reading dish names, ingredients, and cooking steps in Tamil or Hindi. Original stories
              remain preserved.
            </p>
            <div className="lang-choice-grid" role="radiogroup" aria-label="Recipe Content Language">
              {RECIPE_CONTENT_LANGUAGES.map((lang) => {
                const active = selectedRecipe === lang.code;
                return (
                  <button
                    key={lang.code}
                    type="button"
                    role="radio"
                    aria-checked={active}
                    className={`lang-choice-card ${active ? "active" : ""}`}
                    onClick={() => setSelectedRecipe(lang.code)}
                  >
                    <strong>{lang.nativeName}</strong>
                    <span>{lang.name}</span>
                    {active && <Check size={15} className="lang-check" />}
                  </button>
                );
              })}
            </div>

            <div className="onboarding-summary">
              <Languages size={15} />
              <span>
                App UI: <strong>{UI_LANGUAGES.find((l) => l.code === selectedUi)?.label}</strong> ·
                Recipes: <strong>{RECIPE_CONTENT_LANGUAGES.find((l) => l.code === selectedRecipe)?.name}</strong>
              </span>
            </div>

            <div className="onboarding-actions">
              <button
                type="button"
                className="secondary-btn"
                onClick={() => setStep(1)}
              >
                Back
              </button>
              <button
                type="button"
                className="primary-btn"
                onClick={handleFinish}
                disabled={saving}
              >
                {saving ? "Saving..." : "Save Language Preferences"}
              </button>
            </div>
          </div>
        )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
