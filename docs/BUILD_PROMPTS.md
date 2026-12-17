# PROJECTFINDIT – Coding Agent Prompt Sequence

Use these prompts one at a time in GitHub Copilot Chat in VS Code. MVP prompts are marked **[MVP]** and should be completed first if the team falls behind.

### Prompt 1 – Project setup and README **[MVP]**  
**(Day 2, owner: Hushija – Team Lead)**

**Goal:** Create the initial repository structure and a concise setup README.

**Files:** `README.md`, `.gitignore`, `requirements.txt`, `app.py`, `AGENTS.md`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The repository contains the expected files, `.env` is ignored, Streamlit starts, and README setup steps are understandable.

**Commit message:** `docs: create project setup and initial streamlit app`

---

### Prompt 2 – Install dependencies and configuration check **[MVP]**  
**(Day 2, owner: Pooja – AI/Backend)**

**Goal:** Add only the required packages and show a clear startup configuration status.

**Files:** `requirements.txt`, `.env.example`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Dependencies install with Python 3.11+, `.env.example` contains variable names only, and Streamlit displays configuration status.

**Commit message:** `chore: add dependencies and environment configuration check`

---

### Prompt 3 – Basic Gemini AI reply **[MVP]**  
**(Day 2, owner: Pooja – AI/Backend)**

**Goal:** Create `ai.py` and confirm a plain Gemini reply through an OpenAI-compatible client.

**Files:** `ai.py`, `app.py`, `.env.example`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Entering “Say hello” displays a short AI reply when the key is valid.

**Commit message:** `feat: add basic gemini AI reply`

---

### Prompt 4 – Add the system prompt **[MVP]**  
**(Day 2, owner: Pooja – AI/Backend)**

**Goal:** Add the PROJECTFINDIT system prompt and demonstrate one safe refusal.

**Files:** `ai.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** An unrelated or prompt-injection question is refused and stays in project scope.

**Commit message:** `feat: add project system prompt and refusal behavior`

---

### Prompt 5 – Create the Streamlit chat page **[MVP]**  
**(Day 2, owner: Devika – Frontend/Testing)**

**Goal:** Make a basic Chat page with a text input, response area, and clear button.

**Files:** `app.py`, `backend.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The Chat page renders, accepts input, calls the backend, and displays an answer.

**Commit message:** `feat: add basic streamlit chat page`

---

### Prompt 6 – Create SQLite tables **[MVP]**  
**(Day 4, owner: Pooja – AI/Backend)**

**Goal:** Add database initialization and all four required tables using parameterized SQL patterns.

**Files:** `db.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Starting the app creates `lost_items`, `found_items`, `matches`, and `chat_history` tables.

**Commit message:** `feat: initialize sqlite tables`

---

### Prompt 7 – Add lost-report form and save logic **[MVP]**  
**(Day 4, owner: Pooja – AI/Backend)**

**Goal:** Build one form to validate and save a lost-item report.

**Files:** `app.py`, `backend.py`, `db.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Valid submission saves one row and shows its ID; empty fields show validation messages.

**Commit message:** `feat: add lost item report form and persistence`

---

### Prompt 8 – Add found-report form and save logic **[MVP]**  
**(Day 4, owner: Pooja – AI/Backend)**

**Goal:** Build a found-item form and save public sample reports to SQLite.

**Files:** `app.py`, `backend.py`, `db.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Valid submission saves a found record and invalid submission does not create a row.

**Commit message:** `feat: add found item report form`

---

### Prompt 9 – Save and restore chat history **[MVP]**  
**(Day 4, owner: Devika – Frontend/Testing)**

**Goal:** Persist user and assistant messages and restore them for a session.

**Files:** `app.py`, `backend.py`, `db.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A reload or rerun shows previously saved messages for the active session.

**Commit message:** `feat: save and restore chat history`

---

### Prompt 10 – Add lost-and-found policy document and RAG **[MVP]**  
**(Day 3, owner: Pooja – AI/Backend)**

**Goal:** Add the public policy and retrieve relevant chunks before sending a question to Gemini.

**Files:** `data/documents/lost_and_found_policy.md`, `backend.py`, `ai.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The policy answer includes evidence from the local document and an out-of-document answer says it was not found.

**Commit message:** `feat: add policy document RAG`

---

### Prompt 11 – Run five AI evaluation questions **[MVP]**  
**(Day 3, owner: Devika – Frontend/Testing)**

**Goal:** Validate the two document answers, off-topic refusal, prompt injection refusal, and tool action.

**Files:** `docs/EVALUATION.md`, `app.py`, `ai.py`, `backend.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** All five named workshop questions pass and results are recorded in `docs/EVALUATION.md`.

**Commit message:** `test: document five AI evaluation questions`

---

### Prompt 12 – Implement TF-IDF match ranking **[MVP]**  
**(Day 4, owner: Pooja – AI/Backend)**

**Goal:** Compare lost and found records and rank likely matches using keywords and field overlap.

**Files:** `backend.py`, `db.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The demo black-backpack/red-keychain pair appears near the top with a clear score.

**Commit message:** `feat: rank lost and found item matches`

---

### Prompt 13 – Add the `create_lost_report` AI tool **[MVP]**  
**(Day 5, owner: Pooja – AI/Backend)**

**Goal:** Let the AI choose one normal Python function that creates a lost report.

**Files:** `ai.py`, `backend.py`, `db.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A natural-language tool request creates exactly one report and shows its database ID.

**Commit message:** `feat: add create lost report agent tool`

---

### Prompt 14 – Add FastAPI endpoints **[MVP]**  
**(Day 5, owner: Pooja – AI/Backend)**

**Goal:** Create health, lost-report, found-report, and match REST endpoints that reuse `backend.py`.

**Files:** `api.py`, `backend.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** `/api/health` returns 200 and valid/invalid report requests return the documented status codes.

**Commit message:** `feat: add fastapi lost found and match endpoints`

---

### Prompt 15 – Add API and AI error handling  
**(Day 5, owner: Pooja – AI/Backend)**

**Goal:** Add friendly handling for missing keys, busy Gemini service, timeouts, and database failures.

**Files:** `ai.py`, `backend.py`, `db.py`, `api.py`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The app remains usable and shows clear messages with no API key or after a forced AI/database error.

**Commit message:** `fix: handle AI API and database errors gracefully`

---

### Prompt 16 – Polish the Streamlit UI  
**(Day 5, owner: Devika – Frontend/Testing)**

**Goal:** Add clear navigation, headings, success/error messages, and a helpful empty state.

**Files:** `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Every screen is readable on a normal laptop and mobile width, with no raw traceback text.

**Commit message:** `style: improve streamlit navigation and usability`

---

### Prompt 17 – Add match-review status  
**(Day 5, owner: Pooja – AI/Backend)**

**Goal:** Allow an operator to mark a match pending, confirmed, or rejected.

**Files:** `backend.py`, `db.py`, `app.py`, `api.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Changing a match status updates SQLite and remains changed after reload.

**Commit message:** `feat: add match review status`

---

### Prompt 18 – Expand tests and create evaluation evidence  
**(Day 5, owner: Devika – Frontend/Testing)**

**Goal:** Run the ten SRS test cases and record pass/fail evidence.

**Files:** `docs/TEST_RESULTS.md`, `app.py`, `api.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** `docs/TEST_RESULTS.md` contains all ten cases, actual results, and screenshots or output notes.

**Commit message:** `test: record workshop test and evaluation results`

---

### Prompt 19 – Update README and screenshots  
**(Day 5, owner: Devika – Frontend/Testing)**

**Goal:** Document setup, architecture, API, AI evaluation, and deployment with screenshots.

**Files:** `README.md`, `docs/screenshots/*`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** A new team member can follow the README and run the app locally.

**Commit message:** `docs: complete project readme and demo screenshots`

---

### Prompt 20 – Deploy to Streamlit Community Cloud  
**(Day 5, owner: Hushija – Team Lead)**

**Goal:** Deploy the Streamlit app and verify the public demo URL.

**Files:** `README.md`, `requirements.txt`, `.streamlit/secrets.toml.example`, `app.py`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The deployed URL opens, report submission works, and the Gemini secret is configured outside source code.

**Commit message:** `deploy: publish projectfindit to streamlit cloud`

---

### Prompt 21 – Security and secret review  
**(Day 5, owner: Hushija – Team Lead)**

**Goal:** Review source files for exposed keys, unsafe SQL, real personal data, and accidental database commits.

**Files:** `.gitignore`, all source files, `README.md`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** Git history/source contains no key, SQL is parameterized, and sample records contain no real personal data.

**Commit message:** `chore: complete security and privacy review`

---

### Prompt 22 – Final code review  
**(Day 6, owner: Hushija – Team Lead)**

**Goal:** Freeze features and complete a line-by-line review of startup, UI, backend, database, AI, and API code.

**Files:** `app.py`, `backend.py`, `db.py`, `ai.py`, `api.py`, `README.md`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The app starts cleanly, no feature is untested, and each team member can explain one code area.

**Commit message:** `chore: freeze and review final MVP code`

---

### Prompt 23 – Create the demo script  
**(Day 6, owner: Devika – Frontend/Testing)**

**Goal:** Add a short final presentation script covering the problem, demo, AI, database, API, and team roles.

**Files:** `docs/DEMO_SCRIPT.md`, `README.md`

**Rules:** follow `AGENTS.md`; no new packages unless listed; keep code simple

**First:** Explain your plan and wait for my “yes.”

**After:** Explain every change line by line, and tell me exactly how to test it.

**Test:** The team can demonstrate all core features in under five minutes.

**Commit message:** `docs: add final project demo script`
