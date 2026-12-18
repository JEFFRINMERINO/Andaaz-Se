export function speakText(text, languageCode = "en-IN", onEnd = null) {
  if (typeof window === "undefined" || !("speechSynthesis" in window)) {
    return false;
  }
  window.speechSynthesis.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = languageCode || "en-IN";
  const voices = window.speechSynthesis.getVoices();
  const exactVoice = voices.find((v) => v.lang === languageCode);
  const langPrefix = (languageCode || "en").split("-")[0];
  const fallbackVoice = voices.find((v) => v.lang.startsWith(langPrefix));
  if (exactVoice || fallbackVoice) {
    utterance.voice = exactVoice || fallbackVoice;
  }
  if (typeof onEnd === "function") {
    utterance.onend = onEnd;
    utterance.onerror = onEnd;
  }
  window.speechSynthesis.speak(utterance);
  return true;
}

export function stopSpeaking() {
  if (typeof window !== "undefined" && "speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}
