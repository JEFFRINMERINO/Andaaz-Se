# Andaaz Se — AI Engine

Shared Python AI & culinary intelligence module providing grounded multilingual recipe extraction (`en-IN`, `ta-IN`, `hi-IN`), evidence validation, 7-language glossary-assisted translation, approximate-safe quantity scaling, ingredient substitutions, and recipe-grounded cooking assistance.

## Directory Structure

```text
ai-engine/
├── cooking/
│   ├── assistant.py       # Recipe-grounded Q&A assistant (no hallucinated ingredients)
│   ├── glossary.py        # English, Tamil & Hindi culinary terminology dictionary
│   ├── scaler.py          # Numeric & word quantity scaling preserving "Andaaz" approximations
│   └── substitutions.py   # Safe traditional Indian ingredient swap suggestions
├── extraction/
│   ├── ingredient_extractor.py
│   ├── ingredient_reconciler.py
│   ├── evidence_validator.py
│   ├── step_evidence_validator.py
│   ├── step_extractor.py
│   ├── llm_provider.py
│   ├── ollama_provider.py # Prompting & normalization for local Ollama qwen2.5:3b
│   └── recipe_generator.py
├── multilingual/
│   ├── ingredient_dictionary.py
│   ├── language_handler.py # 3 extraction languages + 7 translation languages
│   ├── quantity_dictionary.py
│   └── translator.py      # Separate non-destructive translation + echo rejection
├── schemas/
│   └── recipe_schema.py   # Canonical RecipeSchema Pydantic contract
├── test_data/             # Evaluation datasets & mock transcripts
├── tests/                 # Pytest unit & multilingual regression suites (68 tests)
├── evaluate.py
└── requirements.txt
```

## Language Scope

- **Extraction & Evidence Validation (`SUPPORTED_LANGUAGES`)**: English (`en-IN`), Tamil (`ta-IN`), Hindi (`hi-IN`).
- **Separate Translation (`TRANSLATION_SUPPORTED_LANGUAGES`)**: `en-IN`, `ta-IN`, `hi-IN`, `te-IN` (Telugu), `ml-IN` (Malayalam), `kn-IN` (Kannada), `bn-IN` (Bengali). Original transcripts are never overwritten.

## Core Data-Integrity Guarantees

- Original transcripts stay verbatim.
- Spoken approximate expressions (*"a pinch"*, *"ஒரு சிட்டிகை"*, *"स्वादानुसार"*) set `is_approximate: true` without fabricating numbers; missing quantities remain `null`.
- Extracted ingredients and cooking steps are verified clause-by-clause against the original transcript (`supported`, `partial`, `unsupported`, `needs_review`).

## Setup & Testing

```powershell
Set-Location ai-engine
pip install -r requirements.txt

# Ensure Ollama and Qwen 2.5 3B are available
ollama pull qwen2.5:3b
ollama serve

# Run full AI engine test suite
python -m pytest -v
```
