import { useEffect, useState } from "react";
import { WorkflowContext } from "./useWorkflow";

const STORAGE_KEY = "andaaz_se_workflow_v1";

function loadInitialState() {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : {};
  } catch {
    return {};
  }
}

export function WorkflowProvider({ children }) {
  const initial = loadInitialState();
  const [audioJob, setAudioJob] = useState(initial.audioJob || null);
  const [draftRecipe, setDraftRecipe] = useState(initial.draftRecipe || null);
  const [evidenceValidation, setEvidenceValidation] = useState(
    initial.evidenceValidation || []
  );
  const [stepValidation, setStepValidation] = useState(
    initial.stepValidation || []
  );
  const [translationPreview, setTranslationPreview] = useState(
    initial.translationPreview || null
  );

  useEffect(() => {
    try {
      sessionStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          audioJob,
          draftRecipe,
          evidenceValidation,
          stepValidation,
          translationPreview,
        })
      );
    } catch {
      // Ignore storage quota issues.
    }
  }, [audioJob, draftRecipe, evidenceValidation, stepValidation, translationPreview]);

  const startFromAudioJob = (job) => {
    setAudioJob(job);
    setDraftRecipe(null);
    setEvidenceValidation([]);
    setStepValidation([]);
    setTranslationPreview(null);
  };

  const setGeneratedResult = (result) => {
    setDraftRecipe(result.recipe);
    setEvidenceValidation(result.evidence_validation || []);
    setStepValidation(result.step_validation || []);
    setTranslationPreview(null);
  };

  const clearWorkflow = () => {
    setAudioJob(null);
    setDraftRecipe(null);
    setEvidenceValidation([]);
    setStepValidation([]);
    setTranslationPreview(null);
  };

  return (
    <WorkflowContext.Provider
      value={{
        audioJob,
        setAudioJob,
        draftRecipe,
        setDraftRecipe,
        evidenceValidation,
        setEvidenceValidation,
        stepValidation,
        setStepValidation,
        translationPreview,
        setTranslationPreview,
        startFromAudioJob,
        setGeneratedResult,
        clearWorkflow,
      }}
    >
      {children}
    </WorkflowContext.Provider>
  );
}
