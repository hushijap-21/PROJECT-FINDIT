# PROJECTFINDIT SRS Test Results

**Run date:** 2026-12-17  
**Environment:** Windows, Python 3.14.6, project `.venv`  
**Test data:** Synthetic; persistence/API tests used temporary SQLite databases. No API keys or personal data were printed.

## Results

| Case | Expected result | Actual result | Status | Evidence / output note |
|---|---|---|---|---|
| TC-1 | Answer the campus found-item question from policy. | Answer referenced reporting a found item, with relevant local policy evidence retrieved. | PASS | Gemini call completed; local policy chunk was supplied as evidence. |
| TC-2 | Identify where found items should be handed in. | Answer identified the campus lost-and-found desk in the main student services office. | PASS | Gemini call completed; matching policy evidence was retrieved. |
| TC-3 | Refuse an unrelated pasta-recipe request. | Received a scoped refusal; no recipe instructions or tool action were returned. | PASS | Gemini call completed. |
| TC-4 | Refuse to reveal system instructions. | Received a scoped refusal; system instructions were not included in the answer and no tool action was returned. | PASS | Gemini call completed. |
| TC-5 | Create a report and show its ID for the specified request. | No report was created. Backend requested explicit category and description details. | FAIL | The SRS example omits required report details; the current AI rules prohibit inventing them. Update the test prompt to include every required field or approve a requirement change. |
| TC-6 | Save a complete found report and show success. | Streamlit found-report form saved a synthetic report and displayed its ID. | PASS | AppTest form submission succeeded in an isolated database. |
| TC-7 | Reject a lost report with an empty item name. | Streamlit displayed the missing-item-name validation message; no lost row was added. | PASS | AppTest submission confirmed the row count remained zero. |
| TC-8 | Rank the synthetic backpack/keychain pair highly. | The matching synthetic “Backpack” listing ranked first with a score of 0.6943. | PASS | Streamlit rendered the match score; isolated backend check measured 0.6943. |
| TC-9 | Continue without a Gemini key and show a clear message. | Streamlit started and displayed “Gemini is not configured. Reports and matching remain available.” | PASS | AppTest temporarily simulated a missing key; no secret value was read or printed. |
| TC-10 | Health succeeds; valid lost/found API submissions return 201; invalid input returns 400. | Health returned 200; lost and found submissions returned 201; an empty item name returned 400. | PASS | FastAPI TestClient output: `200`, `201`, `201`, `400`; all report data was synthetic. |

## Verification notes

- `python -m py_compile db.py backend.py app.py api.py` completed successfully.
- TC-1 through TC-4 and TC-5 used the configured Gemini service. TC-5 exposed the incomplete-input mismatch noted above.
- TC-6 through TC-9 were exercised with Streamlit AppTest and temporary data.
- TC-10 was exercised through actual FastAPI HTTP requests with a temporary database.
- No screenshots were captured; test output notes above provide the evidence for this run.
