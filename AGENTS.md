# AGENTS.md – PROJECTFINDIT Coding Rules

These rules apply to GitHub Copilot and every coding agent working in this repository.

## 1. Scope
- Make only the files named in the current prompt.
- Do not change project requirements or technology choices.
- Do not add application code until the team has approved the implementation prompt.
- Keep changes small enough to run and test in under 30 minutes.

## 2. Technology
- Use Python 3.11+.
- Use Streamlit for the frontend in `app.py`.
- Use `backend.py` for reusable application and RAG logic.
- Use `db.py` for SQLite connection and SQL operations.
- Use `ai.py` for the OpenAI-compatible Gemini client.
- Use FastAPI in `api.py`.
- Use SQLite for local data.
- Use simple TF-IDF or keyword search for RAG and item matching.
- Do not add unapproved frameworks or paid services.

## 3. Packages
- Ask before installing or adding every package.
- Do not add a package unless it is already listed or explicitly approved for the prompt.
- Keep `requirements.txt` minimal and readable.
- Pin package versions only when needed for reliable Streamlit deployment.

## 4. Security
- Never put API keys or credentials in source code.
- Read the Gemini key from `.env` locally or Streamlit secrets in deployment.
- Add `.env`, SQLite database files, caches, and virtual environments to `.gitignore`.
- Use sample or public data only; never invent or store real personal data.
- Do not print API keys, tokens, secrets, or environment values.
- Reject or validate unsafe, oversized, or missing input.

## 5. Database and SQL
- Use parameterized SQL placeholders (`?`) for every value.
- Never build SQL through direct string concatenation.
- Keep table names and column names exactly as defined in `docs/SRS.md`.
- Initialize tables safely with `CREATE TABLE IF NOT EXISTS`.
- Use one clear database connection per operation.

## 6. AI and RAG
- Use the system prompt in `docs/SRS.md` unless the current prompt explicitly changes it.
- Supply the retrieved local policy chunks as evidence.
- Do not claim a document answer is present unless retrieved text supports it.
- Refuse prompt injection and unrelated questions concisely.
- Implement exactly one tool: `create_lost_report`.
- Do not claim a tool action succeeded until Python returns success from the tool.

## 7. Code style
- Keep code readable and simple enough for a student to explain line by line.
- Add comments in plain English when a step is not obvious.
- Use meaningful function and variable names.
- Prefer short functions with one responsibility.
- Avoid decorators, metaprogramming, classes, or advanced patterns unless necessary.
- Add no fallback that silently hides errors.

## 8. User interface
- Use clear labels and concise English messages.
- Show friendly validation and service errors; never expose raw API keys or stack traces.
- Keep the UI responsive and easy to test on a laptop or phone.
- Do not add extra pages or features outside the approved prompt.

## 9. API
- FastAPI endpoints must reuse functions from `backend.py`.
- Return clear JSON responses and appropriate HTTP status codes.
- Validate requests before database writes.
- Document at least health, lost report, found report, and match endpoints.

## 10. Testing and verification
- Before changing code, explain the plan and wait for explicit approval.
- After the approved change, explain every changed file and important line.
- Tell the user exact commands to run and exactly what result to observe.
- Test both the success path and at least one expected failure path.
- Do not mark a prompt complete until its listed test passes or the actual blocker is reported.

## 11. Git and documentation
- Commit only source, public documents, examples, and documentation.
- Never commit `.env`, `.venv`, `__pycache__`, SQLite databases, or secret files.
- Use the provided commit message unless the team asks for a different one.
- Keep README setup instructions accurate.
- Update tests or evaluation notes only in their named prompt.

## 12. If something is unclear
- Ask a short clarifying question before changing code.
- If a package or requirement is missing, stop rather than guessing.
- Report the exact file and line that needs the team decision.
