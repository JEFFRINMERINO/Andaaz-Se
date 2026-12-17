# Andaaz Se — Development Rules

## 1. General Rules

1. Every team member must work on their assigned module.
2. Follow the agreed folder structure.
3. Follow the shared recipe schema and API contract.
4. Do not modify another member's module without discussion.
5. Write readable, reusable and properly organized code.
6. Test your code before pushing it to GitHub.
7. Update the README when adding important functionality.

## 2. Team Responsibilities

| Member | Assigned Module | Branch |
|---|---|---|
| Member 1 | Frontend | `feature/frontend` |
| Member 2 | Audio and AWS | `feature/audio-aws` |
| Member 3 | AI Engine | `feature/ai-engine` |
| Member 4 | Backend and Database | `feature/backend` |

Each member is responsible for maintaining their assigned module.

## 3. Git and GitHub Rules

### Branch Rules

- `main` is the stable integration branch.
- Each member must work on their assigned feature branch.
- Do not directly push implementation changes to `main`.
- Use Pull Requests to merge changes into `main`.

### Before Starting Work

Update your local branch with the latest changes from `main`:

```bash
git fetch origin
git switch feature/your-branch
git merge origin/main
```

Replace `feature/your-branch` with your assigned branch.

### After Completing Work

```bash
git add .
git commit -m "type: describe your changes"
git push origin feature/your-branch
```

Create a Pull Request when your work is ready for review.

## 4. Commit Message Convention

Use clear commit messages.

| Type | Purpose | Example |
|---|---|---|
| `feat` | New functionality | `feat: add audio recorder` |
| `fix` | Bug fixes | `fix: correct recipe API response` |
| `docs` | Documentation | `docs: update architecture` |
| `refactor` | Code improvements | `refactor: organize AI extraction` |
| `test` | Add or update tests | `test: add recipe validation tests` |
| `chore` | Configuration and maintenance | `chore: update dependencies` |

Avoid messages such as:
- update
- changes
- final code
- new files

## 5. Shared Schema Rules

The file `docs/recipe-schema.json` is the single source of truth for recipe data.

All modules must use the same:
- Field names.
- Data types.
- Required and optional fields.
- Null handling.
- Processing status values.

Example:

```json
{
  "recipe_id": "recipe_001",
  "recipe_name": "Traditional Sambar",
  "original_language": "ta",
  "original_transcript": "Sample transcript",
  "translated_transcript": null,
  "ingredients": [
    {
      "name": "Toor dal",
      "quantity": "1",
      "unit": "cup",
      "is_approximate": false
    }
  ],
  "steps": [
    {
      "step_number": 1,
      "instruction": "Wash and cook the dal."
    }
  ],
  "audio_reference": null,
  "processing_status": "draft"
}
```

This is an illustrative example. The finalized schema takes priority.

Never independently rename fields or change their types.

If a schema change is necessary:
1. Discuss it with the team.
2. Update the shared schema.
3. Update the API contract if necessary.
4. Inform all affected members.
5. Update mock data and tests.

## 6. Mock Data Rules

During initial development, mock data is permitted.

However:
- Mock data must follow the shared recipe schema.
- Use realistic recipe examples.
- Keep mock data separate from application logic.
- Do not hardcode mock responses throughout multiple components.
- Clearly distinguish mock data from actual AI-generated output.
- Replace mock service implementations with real integrations when ready.

Mock data must not be presented as proof of real-world AI or speech recognition accuracy.

## 7. API Communication Rules

- Frontend communicates only with backend APIs.
- Backend coordinates the AI and audio-processing modules.
- AI Engine returns structured recipe information.
- Audio Processing returns transcription results and metadata.
- Backend validates and stores recipe information.

Use the agreed endpoints in `docs/api-contract.md`.

Do not independently invent or rename API routes.

## 8. Code Organization Rules

- Keep components and functions focused on one responsibility.
- Avoid putting all application logic in one file.
- Use meaningful variable and function names.
- Avoid duplicate code.
- Handle errors properly.
- Keep configuration separate from application logic.
- Add tests for important functionality.

## 9. Security Rules

1. Never commit AWS access keys or secret credentials.
2. Never expose AWS credentials in frontend code.
3. Keep `.env` files out of GitHub.
4. Commit `.env.example` with placeholder values only.
5. Use environment variables for sensitive configuration.
6. Keep S3 buckets private.
7. Validate uploaded files and API requests.

## 10. Integration Rules

Before merging a module:

- Verify that the module runs independently.
- Test its inputs and outputs.
- Verify compatibility with the shared schema.
- Check that dependencies are documented.
- Resolve merge conflicts.
- Review the Pull Request.

Integration should happen through the backend and agreed interfaces.

## 11. Testing Rules

Each member must test their assigned module.

Examples:

- Frontend: UI rendering, API integration, loading and error states.
- Audio: file upload, transcription status and transcript retrieval.
- AI: extraction quality, schema validation and approximate quantities.
- Backend: API responses, validation, database operations and error handling.

The team must also test the complete application workflow before submission.

## 12. Team Communication

- Inform the team before changing shared files.
- Share important API or schema changes.
- Report blockers early.
- Do not wait until the final day to integrate modules.
- Review other members' integration requirements.

---

**Document Status:** Initial Development Guidelines — All team members should follow these rules.
