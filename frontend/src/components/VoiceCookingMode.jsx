import { useEffect, useRef, useState } from "react";
import { motion } from "motion/react";
import {
  ChevronLeft,
  ChevronRight,
  Mic,
  MicOff,
  RotateCcw,
  Timer,
  Volume2,
  VolumeX,
  X,
} from "lucide-react";

import { speakText, stopSpeaking } from "../utils/speech";

export default function VoiceCookingMode({ recipe, onClose }) {
  const steps = recipe?.steps || [];
  const [stepIdx, setStepIdx] = useState(0);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [listening, setListening] = useState(false);
  const [voiceFeedback, setVoiceFeedback] = useState("");
  const [timerSeconds, setTimerSeconds] = useState(0);
  const [timerRunning, setTimerRunning] = useState(false);
  const [countdownMode, setCountdownMode] = useState(false);
  const [checkedIngredients, setCheckedIngredients] = useState({});
  const recognitionRef = useRef(null);

  const currentStep = steps[stepIdx];

  useEffect(() => {
    if (!timerRunning) return undefined;
    const id = setInterval(() => {
      setTimerSeconds((s) => {
        if (countdownMode) {
          if (s <= 1) {
            setTimerRunning(false);
            setVoiceFeedback("Cooking timer finished!");
            return 0;
          }
          return s - 1;
        }
        return s + 1;
      });
    }, 1000);
    return () => clearInterval(id);
  }, [timerRunning, countdownMode]);

  useEffect(() => {
    return () => {
      stopSpeaking();
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {
          // Ignore
        }
      }
    };
  }, []);

  const readCurrentStep = (index = stepIdx) => {
    const target = steps[index];
    if (!target) return;
    setIsSpeaking(true);
    const ok = speakText(
      `Step ${target.step_number}. ${target.instruction}`,
      recipe.original_language,
      () => setIsSpeaking(false)
    );
    if (!ok) {
      setIsSpeaking(false);
      setVoiceFeedback("Text-to-speech is not supported in this browser.");
    }
  };

  const goPrev = () => {
    setStepIdx((prev) => {
      const next = Math.max(0, prev - 1);
      readCurrentStep(next);
      return next;
    });
  };

  const goNext = () => {
    setStepIdx((prev) => {
      const next = Math.min(steps.length - 1, prev + 1);
      readCurrentStep(next);
      return next;
    });
  };

  const toggleVoiceCommands = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setVoiceFeedback(
        "Browser voice-command recognition is unavailable here; use Read Aloud and step buttons below."
      );
      return;
    }

    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }

    const rec = new SpeechRecognition();
    rec.lang = "en-IN";
    rec.continuous = true;
    rec.interimResults = false;
    rec.onresult = (event) => {
      const transcript =
        event.results[event.results.length - 1]?.[0]?.transcript?.toLowerCase() || "";
      setVoiceFeedback(`Heard: "${transcript.trim()}"`);
      if (transcript.includes("next")) {
        goNext();
      } else if (transcript.includes("back") || transcript.includes("previous")) {
        goPrev();
      } else if (transcript.includes("repeat") || transcript.includes("read")) {
        readCurrentStep();
      } else if (transcript.includes("stop")) {
        stopSpeaking();
        setIsSpeaking(false);
      }
    };
    rec.onerror = () => {
      setListening(false);
    };
    rec.onend = () => {
      setListening(false);
    };
    recognitionRef.current = rec;
    rec.start();
    setListening(true);
    setVoiceFeedback('Listening for "next", "previous", "repeat", or "stop"...');
  };

  const formatTimer = (secs) => {
    const m = String(Math.floor(secs / 60)).padStart(2, "0");
    const s = String(secs % 60).padStart(2, "0");
    return `${m}:${s}`;
  };

  return (
    <motion.div
      className="voice-modal-backdrop"
      role="dialog"
      aria-modal="true"
      aria-label="Voice Cooking Mode"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.2 }}
    >
      <motion.div
        className="voice-modal"
        initial={{ opacity: 0, scale: 0.96, y: 12 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.24, ease: [0.22, 1, 0.36, 1] }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 12 }}>
          <div>
            <span className="eyebrow">HANDS-FREE VOICE COOKING MODE</span>
            <h2 style={{ fontFamily: "'Playfair Display', serif", margin: "4px 0 0" }}>
              {recipe.recipe_name}
            </h2>
          </div>
          <button
            type="button"
            className="secondary-btn btn-sm"
            onClick={() => {
              stopSpeaking();
              onClose();
            }}
            aria-label="Close voice cooking mode"
          >
            <X size={16} /> Close
          </button>
        </div>

        <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 16 }}>
          <button
            type="button"
            className="primary-btn"
            onClick={() => {
              if (isSpeaking) {
                stopSpeaking();
                setIsSpeaking(false);
              } else {
                readCurrentStep();
              }
            }}
            disabled={!currentStep}
          >
            {isSpeaking ? <VolumeX size={17} /> : <Volume2 size={17} />}
            {isSpeaking ? "Stop Reading" : "Read Step Aloud"}
          </button>

          <button
            type="button"
            className={listening ? "danger-btn" : "secondary-btn"}
            onClick={toggleVoiceCommands}
          >
            {listening ? <MicOff size={17} /> : <Mic size={17} />}
            {listening ? "Stop Voice Commands" : "Enable Voice Commands"}
          </button>

          <button
            type="button"
            className="secondary-btn"
            onClick={() => setTimerRunning((r) => !r)}
          >
            <Timer size={17} /> {timerRunning ? "Pause" : countdownMode ? "Countdown" : "Timer"}:{" "}
            {formatTimer(timerSeconds)}
          </button>
          {[1, 5, 10].map((mins) => (
            <button
              key={mins}
              type="button"
              className="secondary-btn btn-sm"
              onClick={() => {
                setCountdownMode(true);
                setTimerSeconds(mins * 60);
                setTimerRunning(true);
                setVoiceFeedback(`${mins}-minute cooking timer started.`);
              }}
            >
              {mins}m
            </button>
          ))}
          {timerSeconds > 0 && (
            <button
              type="button"
              className="ghost-btn"
              onClick={() => {
                setTimerRunning(false);
                setCountdownMode(false);
                setTimerSeconds(0);
              }}
              aria-label="Reset timer"
            >
              <RotateCcw size={15} />
            </button>
          )}
        </div>

        {voiceFeedback && (
          <p className="field-hint" style={{ marginTop: 10 }}>
            {voiceFeedback}
          </p>
        )}

        {steps.length === 0 ? (
          <div className="voice-step-display">
            No cooking steps recorded for this recipe.
          </div>
        ) : (
          <>
            <div className="voice-step-display">
              <div style={{ fontSize: 13, fontWeight: 700, color: "#a84e35", marginBottom: 8 }}>
                STEP {stepIdx + 1} OF {steps.length}
              </div>
              <div>{currentStep.instruction}</div>
            </div>

            <div style={{ display: "flex", justifyContent: "space-between", gap: 12 }}>
              <button
                type="button"
                className="secondary-btn"
                onClick={goPrev}
                disabled={stepIdx === 0}
              >
                <ChevronLeft size={17} /> Previous Step
              </button>
              <button
                type="button"
                className="primary-btn"
                onClick={goNext}
                disabled={stepIdx >= steps.length - 1}
              >
                Next Step <ChevronRight size={17} />
              </button>
            </div>
          </>
        )}

        {(recipe.ingredients || []).length > 0 && (
          <div style={{ marginTop: 22, paddingTop: 16, borderTop: "1px solid #eee5d8" }}>
            <strong style={{ fontSize: 14 }}>Ingredients Checklist</strong>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 10 }}>
              {recipe.ingredients.map((ing, i) => {
                const checked = Boolean(checkedIngredients[i]);
                return (
                  <label
                    key={i}
                    className="filter-pill"
                    style={{
                      display: "inline-flex",
                      alignItems: "center",
                      gap: 6,
                      textDecoration: checked ? "line-through" : "none",
                      opacity: checked ? 0.65 : 1,
                    }}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() =>
                        setCheckedIngredients((prev) => ({
                          ...prev,
                          [i]: !prev[i],
                        }))
                      }
                    />
                    {ing.name}
                    {ing.quantity ? ` (${ing.quantity}${ing.unit ? ` ${ing.unit}` : ""})` : ""}
                  </label>
                );
              })}
            </div>
          </div>
        )}
      </motion.div>
    </motion.div>
  );
}
