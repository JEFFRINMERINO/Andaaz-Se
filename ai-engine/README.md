# Andaaz Se — AI Engine

## Overview

The AI Engine processes multilingual cooking transcripts and converts them into structured recipe data.

It supports English, Tamil, and Hindi language codes and uses a locally hosted LLM through Ollama.

## Responsibilities

- Process cooking transcripts.
- Identify recipe names.
- Extract ingredients and quantities.
- Identify approximate quantities.
- Extract cooking instructions.
- Validate extracted information against the original transcript.
- Generate structured recipe JSON.
- Preserve the original transcript and language.

## Technology Stack

- Python 3.12
- Ollama
- Qwen 2.5 3B
- Pydantic
- Pytest

## Project Structure

```text
ai-engine/
├── extraction/
├── multilingual/
├── prompts/
├── schemas/
├── tests/
├── test_data/
├── requirements.txt
└── README.md
```

## Supported Language Codes

| Language | Code |
|---|---|
| English | en-IN |
| Tamil | ta-IN |
| Hindi | hi-IN |

Language configuration does not guarantee extraction accuracy. Each language requires independent evaluation.

## Setup

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Ensure Ollama is installed and the model is available:

```powershell
ollama pull qwen2.5:3b
```

Start Ollama if it is not already running:

```powershell
ollama serve
```

## Run Tests

From the `ai-engine` directory:

```powershell
python -m pytest -v
```

## Extraction and Validation

The engine uses:

1. LLM-based recipe extraction.
2. Ingredient reconciliation.
3. Ingredient evidence validation.
4. Cooking-step evidence validation.
5. Pydantic schema validation.

Evidence validation is a screening mechanism based on textual evidence. It does not guarantee semantic correctness.

## Data Integrity

- Original transcripts must remain unchanged.
- Missing quantities must remain null.
- Approximate quantities must retain their original expressions.
- Unsupported ingredients and cooking steps must not be presented as verified.
- Unknown regional ingredients should not be automatically rejected.
- Raw transcripts should not be logged unnecessarily.

## Evaluation

The evaluation dataset is maintained in `test_data/`.

Evaluation should measure:

- Ingredient extraction accuracy.
- Quantity extraction accuracy.
- Unit identification accuracy.
- Cooking-step extraction accuracy.
- Evidence validation performance.
- Performance across supported languages.

Evaluation results must be based on manually verified transcripts and expected outputs.