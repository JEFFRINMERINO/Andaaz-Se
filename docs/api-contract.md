# Andaaz Se — API Contract

## Initial Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/audio/upload | Upload audio |
| GET | /api/audio/{job_id} | Check transcription status |
| POST | /api/recipes/generate | Generate structured recipe |
| POST | /api/recipes | Save recipe |
| GET | /api/recipes | Retrieve recipes |
| GET | /api/recipes/{recipe_id} | Retrieve one recipe |

## Recipe JSON Format

{
  "recipe_id": "recipe_001",
  "recipe_name": "Traditional Sambar",
  "original_language": "ta-IN",
  "original_transcript": "Original transcript",
  "ingredients": [],
  "steps": [],
  "audio_url": null,
  "status": "draft"
}

## Rules
1. Use consistent field names.
2. Preserve the original transcript.
3. Do not invent missing quantities.
4. Return meaningful error messages.
5. Coordinate changes before modifying this contract.

These endpoints are proposed interfaces and must be implemented by the backend developer.
