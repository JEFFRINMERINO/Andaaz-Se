export const SUPPORTED_LANGUAGES = [
  { code: "en-IN", name: "English", nativeName: "English", region: "India" },
  { code: "ta-IN", name: "Tamil", nativeName: "தமிழ்", region: "Tamil Nadu" },
  { code: "hi-IN", name: "Hindi", nativeName: "हिन्दी", region: "North India" },
];

export const REGIONS = [
  "South India",
  "North India",
  "East India",
  "West India",
];

export const SUB_REGIONS = [
  "Tamil Nadu",
  "Kerala",
  "Karnataka",
  "Andhra Pradesh",
  "Telangana",
  "North India",
  "West India",
  "East India",
];

export const PROCESSING_STATUSES = [
  { value: "draft", label: "Draft" },
  { value: "review", label: "In Review" },
  { value: "published", label: "Published" },
  { value: "verified", label: "Verified" },
];

export const CATEGORIES = [
  "Breakfast",
  "Lunch",
  "Dinner",
  "Snacks",
  "Sweets",
  "Beverages",
  "Pickles",
  "Chutneys",
  "Festival",
];

export const DIETARY_TYPES = [
  { value: "vegetarian", label: "Vegetarian" },
  { value: "non_vegetarian", label: "Non-Vegetarian" },
  { value: "vegan", label: "Vegan" },
];

export function getProvenanceLabel(provenance) {
  if (provenance === "curated_collection") return "Curated Tradition";
  if (provenance === "demonstration") return "Demonstration Sample";
  return "Family Contributed";
}

export function getLanguageLabel(code) {
  const found = SUPPORTED_LANGUAGES.find((lang) => lang.code === code);
  return found ? `${found.name} (${found.nativeName})` : code || "Unknown";
}

export function getLanguageShortName(code) {
  const found = SUPPORTED_LANGUAGES.find((lang) => lang.code === code);
  return found ? found.name : code || "Unknown";
}
