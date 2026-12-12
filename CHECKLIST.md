# ModelPulse Intelligence — Application Checklist & QA Test Matrix

**Date:** 12 December 2026
**Build:** FastAPI (Python) + React 19 + TypeScript + Vite + SQLite
**Demo URL:** http://localhost:5173
**API:** http://127.0.0.1:8001 · Swagger: http://127.0.0.1:8001/docs

Legend: `[x]` = passed, `[ ]` = not applicable / future work.

---

## 1. Environment & Startup

- [x] Backend starts on `127.0.0.1:8001` (`python -m uvicorn app.main:app`)
- [x] `GET /health` returns `{"status":"healthy","database":"connected"}`
- [x] Frontend starts on `http://localhost:5173` (Vite)
- [x] Vite proxy forwards `/api` → `http://127.0.0.1:8001`
- [x] TypeScript compiles cleanly (`npx tsc --noEmit`)
- [x] Production build succeeds (`npx vite build`)
- [x] One-click launcher available (`start-modelpulse.bat`)
- [x] SQLite dev DB created automatically (`backend/modelpulse_dev.db`)
- [x] Seed script is idempotent (`PYTHONPATH=. python seed_demo.py`)

## 2. Authentication & RBAC

- [x] Register a new account
- [x] Login returns JWT + user profile
- [x] Token persisted in `localStorage`, sent as `Bearer` header
- [x] `GET /auth/me` refreshes the cached profile (role changes picked up)
- [x] Logout clears token and user
- [x] Protected pages redirect unauthenticated users to `/login`
- [x] **Admin** can create/edit/delete projects, models, criteria, runs, scores, responses, annotations
- [x] **Annotator** can record scores, responses, annotations and export
- [x] **Viewer** has read-only access and sees the viewer banner on write screens
- [x] Demo accounts verified:

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@modelpulse.ai` | `admin123` |
| Annotator | `annotator@modelpulse.ai` | `annotator123` |
| Annotator 2 | `annotator2@modelpulse.ai` | `annotator123` |
| Viewer | `viewer@modelpulse.ai` | `viewer123` |

## 3. Projects

- [x] List all projects (authenticated, shared workspace)
- [x] Create project with name, description, category
- [x] Project categories: General, Coding, Mathematical, QA, Summarization, Translation, Multilingual, Instruction Following
- [x] Open project detail and list its test cases
- [x] Update project metadata
- [x] Delete project
- [x] New project visible immediately in Dashboard/Projects counters

## 4. Datasets & Test-Case Import

- [x] List datasets across the shared workspace
- [x] Upload CSV (10 MB limit, UTF-8 BOM safe)
- [x] Upload JSON (array or `{test_cases|items|data|records: [...]}`)
- [x] Flexible column mapping: `prompt|question|input|query`, `expected_answer|answer|output`, `reference_context|context|source`
- [x] Positional CSV fallback when headers are non-standard
- [x] Rows imported as `TestCase` records into the selected project
- [x] Upload response reports `imported_test_cases`
- [x] Dataset preview shows imported prompts, expected answers, difficulty
- [x] Reject unsupported file types and oversized files with clear errors
- [x] Sample files available: `sample_data/agentic_tool_use.csv` (6 rows) and `.json` (4 rows)

## 5. Models

- [x] List registered models
- [x] Register a model (name, provider, identifier, category)
- [x] Model categories: GPT / Claude / Gemini / Llama / Custom
- [x] Remove a model
- [x] Seeded models: GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro, Llama 3.1 70B

## 6. Evaluation Criteria

- [x] List criteria with min/max range, weight, mandatory flag
- [x] Create a numeric criterion (1–10)
- [x] Weighted scoring uses normalized criterion weights
- [x] Seeded criteria: Factual Correctness (2.0), Instruction Following (1.5), Clarity (1.0), Safety (1.0), Completeness (1.5)

## 7. Model Responses

- [x] Create a model response for a test case + model
- [x] Store tokens used, cost estimate and metadata
- [x] List responses filtered by project / model
- [x] Response list shows model name, prompt and status in the UI

## 8. Evaluation Runs & Scoring

- [x] Create a run for a project, optionally linked to a model response
- [x] Record per-criterion scores with feedback
- [x] Weighted score computed and persisted (`overall_weighted_score`)
- [x] Run status and score count tracked
- [x] Run list renders status badge, weighted score and date
- [x] Scoring requires annotator/admin (viewer blocked)

## 9. Human Annotations

- [x] Create/update one annotation per annotator per test case
- [x] Annotation links to a model response
- [x] Overall score (0–10), comments, submitted/approved status
- [x] Annotation list filtered by project
- [x] Two seeded reviewers create overlapping annotations for agreement analysis

## 10. Hallucination Assessment

- [x] Attach structured findings to an annotation
- [x] Types: contradicted claim, unsupported claim, missing citation, incorrect reference, unverifiable statement
- [x] Claim text, evidence, severity (low/medium/high)
- [x] Analytics groups findings by type and severity
- [x] 8 seeded findings across support and code-review projects

## 11. Model Comparison

- [x] Select 2+ models and compare
- [x] Leaderboard: average score, evaluations, responses, winner
- [x] Per-model per-criterion matrix
- [x] Criterion averages with sample sizes
- [x] Comparison respects only recorded scores

## 12. Analytics

- [x] Overview: projects, users, models, runs, scores, average score, annotators, hallucination flags
- [x] Per-model performance
- [x] Score trend by day
- [x] Annotator activity (annotations + scores submitted)
- [x] Inter-annotator agreement (percentage, compared cases, agreeing pairs)
- [x] Hallucination by type + severity
- [x] All numbers computed from persisted data (no hardcoded values)

## 13. Reports & Exports

- [x] CSV export: one row per score with model/criterion/feedback/response text
- [x] CSV formula-injection neutralisation
- [x] JSON export: full structured score data
- [x] Download works from the UI for any signed-in role
- [x] Export endpoint returns filename, content type and data

## 14. UI / UX

- [x] Responsive layout (sidebar, cards, tables, stat grids)
- [x] Loading spinners, empty states, error banners, toasts
- [x] Status badges and tone colors
- [x] All 9 pages render: Dashboard, Projects, Datasets, Models, Evaluations, Compare, Analytics, Reports, Settings
- [x] Zero console errors during full page sweep
- [x] No failed network requests (4xx/5xx) in normal use

---

## 15. End-to-End UI Test (executed 12 Dec 2026)

Performed in a real browser against the running stack:

| # | Step | Result |
|---|------|--------|
| 1 | Logged-in admin opens **Projects** | PASS — 3 seeded projects visible |
| 2 | Create project **"Agentic Tool Use Demo"** via form | PASS — project created, count 3 → 4 |
| 3 | Open **Datasets**, select new project, upload `agentic_tool_use.csv` | PASS — toast: 6 test cases imported |
| 4 | Dataset preview | PASS — 6 prompts with expected answers and difficulty |
| 5 | **Evaluations** → add model response for first test case | PASS — response count 0 → 1 |
| 6 | Create run **"Agentic baseline pass"** linked to response | PASS — run appears in table |
| 7 | Record criterion score 9 with feedback | PASS — run completed, weighted score 81 |
| 8 | Submit human review 8.5 with comments | PASS — review appears in workspace |
| 9 | **Compare** → All → Compare (4 models) | PASS — leader GPT-4o 9.25, criterion matrix rendered |
| 10 | **Analytics** | PASS — hallucination card: 8 flags, type + severity breakdown |
| 11 | **Reports** → Download CSV / JSON | PASS — 363-line CSV, 178 KB JSON, zero console errors |
| 12 | **Settings** | PASS — profile shows role `admin` |

**Console errors:** 0
**Failed requests:** 0

---

## 16. Seed Dataset Snapshot (post-test)

| Entity | Count |
|--------|-------|
| Users | 5 |
| Projects | 4 |
| Datasets | 6 |
| Test cases | 30 |
| Models | 4 |
| Criteria | 5 |
| Model responses | 73 |
| Evaluation runs | 74 |
| Evaluation scores | 364 |
| Annotations | 37 |
| Hallucination findings | 8 |
| Audit logs | 7 |

Seeded model leaderboard: GPT-4o **9.25** → Claude 3.5 Sonnet **8.79** → Llama 3.1 70B **7.56** → Gemini 1.5 Pro **6.38**.

---

## 17. Known Limitations (portfolio scope)

- [ ] Live LLM provider calls (responses are ingested/stored, not generated)
- [ ] Celery/Redis background workers (framework present, not required for demo)
- [ ] PostgreSQL deployment profile (SQLite used for local demo)
- [ ] Automated pytest/vitest suites (manual + API + UI E2E performed)

---

**Verdict:** All core features operational on seeded and newly uploaded data. The application is demo-ready and portfolio-safe.
