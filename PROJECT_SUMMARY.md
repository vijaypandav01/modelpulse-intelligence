# ModelPulse Intelligence — Complete A–Z Project Brief

> **Purpose of this document:** give any human or AI a complete, accurate understanding of what this application is, what it does, how it is built, and what is real vs. simulated. Written to be pasted into another AI conversation as context.

---

## 1. Identity

| Field | Value |
|---|---|
| Product name | **ModelPulse Intelligence** |
| Former name | EvalForge (fully renamed) |
| Category | AI model evaluation & benchmarking platform (full-stack web app) |
| Status | Working local prototype / portfolio project, end-to-end tested |
| Repository | `modelpulse-intelligence` (local folder is still `evalforge`) |
| Local URL | http://localhost:5173 |
| API | http://127.0.0.1:8001 |
| API docs | http://127.0.0.1:8001/docs |
| Database | SQLite — `backend/modelpulse_dev.db` (PostgreSQL-ready) |
| License | Not specified yet |

**One-line pitch:** ModelPulse Intelligence is a workspace where teams upload evaluation datasets, capture AI model responses, score them against weighted criteria, add human reviews, flag hallucinations, compare models, and export reports.

**Elevator pitch:** Most teams ship LLM features after a few manual prompt checks. ModelPulse Intelligence makes evaluation repeatable and auditable: datasets become test cases, model outputs are scored with a weighted rubric, humans review and approve results, hallucinations are recorded with claim/evidence, and every model gets a leaderboard position plus a per-criterion breakdown.

---

## 2. Problem it solves

Teams building with LLMs need to answer: *which model performs best on our workload, and why?* Ad-hoc prompt testing does not scale and leaves no audit trail. ModelPulse provides:

1. A structured test-case library (from CSV/JSON uploads).
2. A place to store model outputs.
3. Configurable, weighted scoring criteria.
4. Human review and approval workflow.
5. Hallucination tracking with severity and evidence.
6. Side-by-side model comparison and analytics.
7. Exportable results for stakeholders.

---

## 3. Target users

- **AI/ML engineers** comparing model providers on their own data.
- **QA / annotation teams** scoring outputs and reviewing each other.
- **Product managers** who need evidence before choosing a model.
- **Researchers** running rubric-based evaluations.

---

## 4. User roles & permissions

| Role | Capabilities |
|---|---|
| **Admin** | Full access: create/edit/delete projects, datasets, models, criteria, responses, runs, scores, annotations, hallucinations; export |
| **Annotator** | Create and edit evaluation content, score runs, submit annotations and hallucination findings; read everything; export |
| **Viewer** | Read-only access to projects, datasets, models, evaluations, comparisons, analytics, reports; can export readable data |

Auth is JWT-based. The backend enforces roles with dependencies (`check_annotator_or_admin`, `check_admin_user`) and ownership checks on several write endpoints. Viewers cannot create/score content.

> **Prototype simplification to be aware of:** self-registration resolves the role from the email prefix (`admin*` → admin, `annotator*` → annotator, otherwise viewer) unless a role is explicitly requested. This is demo logic and must be replaced with invitation/admin-controlled role assignment before production.

---

## 5. Feature inventory (module by module)

### 5.1 Authentication
- Register, login, logout, current-user (`/auth/me`).
- JWT access token (HS256, 60-minute expiry).
- Password hashing with Passlib PBKDF2-SHA256.
- Token persisted in `localStorage`; attached as `Authorization: Bearer <token>`.
- Login page includes one-click demo account fill buttons.
- Invalid/expired token is cleared automatically on 401.

### 5.2 Projects
- Create, list, view, update, delete projects.
- Fields: name, description, category, evaluation objectives, owner, start/end dates, status.
- Categories: General LLM Evaluation, Coding Evaluation, Mathematical Reasoning, Question Answering, Summarization, Translation, Multilingual Evaluation, Instruction Following.
- Statuses: active, completed, archived, cancelled.
- Project detail exposes its test cases.

### 5.3 Datasets & test cases
- Upload CSV or JSON (max 10 MB).
- Flexible column mapping: accepts `prompt` / `question` / `input` / `query` for the prompt; `expected_answer` / `answer` / `expected` / `output` for the reference answer; `reference_context` / `context` / `source` for context.
- Positional CSV fallback: first column = prompt, second = expected answer.
- Imports rows as test cases linked to a chosen project.
- Stores dataset metadata: file type, row count, valid/invalid counts, import status.
- Test-case fields: prompt, expected answer, reference context, evaluation category, difficulty, extra metadata, source dataset, status.
- UI: dataset list, upload form, test-case preview/import.

### 5.4 Models
- Register models with display name, provider, model identifier, version, category, description, configuration metadata, status.
- Categories: GPT-family, Claude-family, Gemini-family, Llama-family, Custom.
- Statuses: active, inactive, deprecated.
- List, view, update, delete.
- Seeded models: GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro, Llama 3.1 70B.

### 5.5 Model responses
- Store a response per test case + model (text, tokens used, cost estimate, metadata, status).
- Statuses: pending, generated, evaluated.
- Responses are the unit that gets scored and compared.

### 5.6 Evaluation criteria
- Configurable rubric with name, description, type, min/max score, weight, mandatory flag, guidelines.
- Types: numeric, ordinal, binary.
- Seeded criteria include Accuracy, Relevance, Coherence, Helpfulness, Safety (5 total).
- Criteria can be listed and created (annotator/admin).

### 5.7 Evaluation runs & scoring
- Create an evaluation run for a model response in a project.
- Score each criterion (integer score + optional feedback).
- Run stores overall weighted score, criteria evaluated count, total scores, annotator, status, timestamps.
- Statuses: pending, in progress, completed, failed.
- Weighted scoring logic (implemented in `evaluation_service.py`):
  1. Take criterion score, criterion min/max, and weight.
  2. Normalize weights so they sum to 1.
  3. Map each raw score from `[min_score, max_score]` to `[0, 1]`.
  4. Multiply by normalized weight and sum.
  5. Rescale to the rubric's min–max range (1–10 in the seed) and round.
- Score validation enforces the criterion's min/max range.

### 5.8 Human annotations / review
- Create annotations tied to project, test case, model response, evaluation run, and annotator.
- Fields: status, annotation type, overall score, comments, hallucination flags JSON, timestamps.
- Statuses: pending, in progress, submitted, approved, rejected.
- Types: full, draft, quick.
- List annotations, filtered by project.
- Two seeded annotators enable inter-annotator agreement analytics.

### 5.9 Hallucination detection
- Structured findings attached to a model response and optionally an annotation.
- Types: unsupported claim, contradicted claim, missing citation, unverifiable statement, incorrect reference.
- Fields: claim text, evidence text, reference material, severity, status, annotator, reviewed timestamp.
- UI shows findings with type/severity/claim context.
- Seed data contains **8 hallucination findings**.

### 5.10 Model comparison
- Select 2+ models and run a comparison.
- Returns:
  - Leaderboard ranked by average score.
  - Total evaluations and responses per model.
  - Per-criterion averages.
  - A model × criterion matrix.
- Seeded leaderboard:
  1. GPT-4o — 9.25
  2. Claude 3.5 Sonnet — 8.79
  3. Llama 3.1 70B — 7.56
  4. Gemini 1.5 Pro — 6.38

### 5.11 Analytics
Six backend analytics endpoints:
- **Overview:** projects, users, models, runs, evaluated responses, recent activity, annotators, hallucination flags, average score.
- **Models:** per-model averages and counts.
- **Annotators:** activity/throughput per reviewer.
- **Agreement:** percentage agreement between annotators on the same test case (exact `overall_score` match), total pairs compared.
- **Hallucination:** counts by type/severity/model.
- **Trends:** score trend over time.
- Seeded agreement: **33.33%**.
- Seeded average score: **8.27**.

### 5.12 Reports & exports
- CSV export and JSON export via `POST /api/v1/exports/`.
- Export includes scores joined with response/model/test-case/criterion context.
- CSV is formula-injection safe: cells beginning with `=`, `+`, `-`, `@` are prefixed to prevent spreadsheet execution.
- Any signed-in user can export data they can already read.
- UI: Reports page with one-click download buttons and export notes.

### 5.13 Settings
- Profile panel: full name, email, role, status, member since.
- Workspace panel: API endpoint, frontend URL, backend URL, database, role summary.

### 5.14 Audit logging
- `audit_logs` table exists with user, action, target type/id, details, IP, user agent, timestamp.
- Actions: create, update, delete, login, logout, evaluate.
- Backend model present; no dedicated audit-log screen in the current UI.

### 5.15 Dashboard
- KPI cards: projects, models, evaluation runs, average score, annotators, hallucination flags, test users, evaluated responses.
- Recent evaluation runs table.
- Project cards.
- Primary CTAs: “New project”, “Start evaluation”.

### 5.16 UI / UX system
- Dark theme: deep navy backgrounds, indigo primary, mint success, rose danger, amber warning.
- Custom component kit (`ui.tsx`): buttons, inputs, fields, cards, tables, badges, toasts, error banners, modal, empty/loading states.
- Responsive layout: fixed sidebar on desktop, mobile navigation drawer.
- Custom SVG/CSS charts (no external chart library).
- Toast notifications for success/error.
- All 10 routes protected except login/register.
- Screenshots for login, dashboard, projects, datasets, evaluations, compare, analytics, reports, hallucinations.

---

## 6. End-to-end workflows

### Workflow A — Dataset → test cases
1. Create a project.
2. Upload a CSV/JSON dataset and choose the target project.
3. Backend validates rows and creates test cases.
4. Dataset and test cases appear in the UI.

### Workflow B — Response → run → score → annotation
1. Add a model response for a test case.
2. Create an evaluation run against that response.
3. Score each criterion (1–10) with optional feedback.
4. Backend computes the weighted overall score.
5. Submit a human annotation with overall score, comments, approval status.
6. Optionally attach hallucination findings with claim/evidence/severity.

### Workflow C — Compare → analyze → report
1. Select 2+ models on Compare.
2. Review leaderboard and per-criterion matrix.
3. Open Analytics for trends, annotator activity, agreement, hallucinations.
4. Export CSV/JSON from Reports.

---

## 7. Tech stack

| Layer | Technology |
|---|---|
| Backend language | Python 3.12 |
| API framework | FastAPI 0.166 |
| ORM | SQLAlchemy 2.1 |
| Validation | Pydantic 2.14 |
| Migrations | Alembic 1.20 |
| Auth | JWT (python-jose, HS256), Passlib PBKDF2-SHA256 |
| Database | SQLite (dev), PostgreSQL via `DATABASE_URL` / `POSTGRES_DSN` |
| Server | Uvicorn 0.56 |
| Frontend | React 19.3, TypeScript 5.5 |
| Build tool | Vite 5.4 |
| Styling | Tailwind CSS 4.3 via `@tailwindcss/vite` |
| Routing | React Router 7 |
| HTTP | Native `fetch` wrapper with typed API client |
| Charts | Custom SVG/CSS |
| Icons | Unicode glyphs |
| Exports | CSV + JSON |

No external state manager, chart library, component library, or axios — intentionally lightweight.

---

## 8. Architecture

```
Browser (React 19 + TypeScript)
   │  fetch /api/*  (Vite dev proxy)
   ▼
FastAPI (Uvicorn, 127.0.0.1:8001)
   ├── Routers: auth, projects, datasets, models, responses,
   │            evaluations, annotations, comparisons, analytics, exports, tasks
   ├── Dependencies: JWT auth, role checks, DB session
   ├── Services: weighted scoring, CSV/JSON export
   ├── Repositories: user, project
   └── SQLAlchemy ORM
          ▼
SQLite file: backend/modelpulse_dev.db
          (PostgreSQL-compatible models + psycopg2)
```

- Frontend dev server: `localhost:5173`; proxies `/api` to `127.0.0.1:8001`.
- Backend binds `127.0.0.1:8001`; CORS allows the local frontend.
- Tables are created automatically on startup (`create_allTables`); Alembic scaffolding is included.
- One-click Windows launcher: `start-modelpulse.bat` starts backend + frontend and opens the browser.

---

## 9. Repository structure

```
modelpulse-intelligence/
├── backend/
│   ├── app/
│   │   ├── api/            # routers (auth, projects, datasets, models,
│   │   │                   # responses, evaluations, annotations,
│   │   │                   # comparisons, analytics, exports, tasks)
│   │   ├── core/           # config, database, security
│   │   ├── models/         # 12 SQLAlchemy models
│   │   ├── schemas/        # Pydantic request/response schemas
│   │   ├── repositories/   # user, project data access
│   │   ├── services/       # evaluation scoring, export generation
│   │   └── main.py         # FastAPI app, CORS, router registration
│   ├── alembic/            # migration scaffolding
│   ├── seed_demo.py        # idempotent realistic demo seed
│   ├── requirements.txt
│   └── modelpulse_dev.db   # local SQLite (gitignored)
├── frontend/
│   └── src/
│       ├── pages/          # 11 screens (9 app + login + register)
│       ├── components/     # Layout, UI kit
│       ├── hooks/          # useAuth, useAsync
│       ├── services/       # typed API client
│       ├── App.tsx         # routes + auth guard
│       └── index.css       # Tailwind v4 theme
├── docs/screenshots/       # 9 portfolio PNGs
├── sample_data/            # uploadable CSV + JSON
├── README.md
├── CHECKLIST.md
├── FINAL_REPORT.md
├── PROJECT_STATUS.md
├── PROJECT_SUMMARY.md      # this document
├── start-modelpulse.bat
├── .env.example
├── .gitignore
└── .gitattributes
```

Tracked files: ~108. Database files, `.env`, logs, uploads, `node_modules`, and `dist` are gitignored.

---

## 10. Database model (12 tables)

| Table | Purpose | Key fields |
|---|---|---|
| `users` | Accounts and roles | email (unique), full_name, hashed_password, role, is_active, is_superuser, last_login |
| `projects` | Evaluation workspaces | name, description, category, objectives, owner_id, status, dates |
| `datasets` | Uploaded files | name, file_path, file_type, status, import_status, row/valid/invalid counts, owner_id |
| `test_cases` | Individual prompts | project_id, dataset_id, prompt, expected_answer, reference_context, category, difficulty, metadata, status |
| `models` | Registered AI models | name, provider, model_identifier, version, category, config JSON, status, owner_id |
| `model_responses` | Captured outputs | test_case_id, model_id, response_text, tokens_used, cost_estimate, metadata, status |
| `evaluation_criteria` | Rubric definitions | name, type, min_score, max_score, weight, mandatory, guidelines |
| `evaluation_runs` | One scoring session | project_id, model_response_id, name, status, overall_weighted_score, counts, annotator_id |
| `evaluation_scores` | Per-criterion scores | run_id, criterion_id, response_id, annotator_id, score, feedback |
| `annotations` | Human review | run_id, project_id, test_case_id, annotator_id, response_id, status, type, overall_score, comments, hallucination_flags |
| `hallucination_findings` | Claim-level issues | response_id, annotation_id, type, claim_text, evidence_text, reference_material, severity, status |
| `audit_logs` | Activity trail | user_id, action, target_type, target_id, details, IP, user agent |

Relationships: users own projects/datasets/models/annotations/scores; projects contain test cases, runs, annotations; datasets contain test cases; test cases have responses and annotations; models have responses; responses have runs, scores, annotations, hallucination findings; runs have scores and annotations.

All primary keys are UUID strings. Timestamps are timezone-aware. Enums are SQLAlchemy enums (stored as names/values depending on dialect).

---

## 11. API surface

Base prefix: `/api/v1`

### Auth
```
POST /auth/register
POST /auth/login
GET  /auth/me
POST /auth/logout
```

### Projects
```
GET    /projects/
POST   /projects/                     (annotator/admin)
GET    /projects/{id}
PATCH  /projects/{id}
DELETE /projects/{id}
GET    /projects/{id}/test-cases
```

### Datasets
```
POST /datasets/upload                 (annotator/admin, multipart)
GET  /datasets/
GET  /datasets/{id}
GET  /datasets/{id}/test-cases
```

### Models
```
GET    /models/
POST   /models/                       (annotator/admin)
GET    /models/{id}
PATCH  /models/{id}
DELETE /models/{id}
```

### Responses
```
POST /responses/                      (annotator/admin)
GET  /responses/?project_id=...
```

### Evaluations
```
POST  /evaluations/                   (annotator/admin)
GET   /evaluations/?project_id=...
GET   /evaluations/{run_id}
PATCH /evaluations/{run_id}
POST  /evaluations/{run_id}/score
GET   /evaluations/criteria
POST  /evaluations/criteria           (annotator/admin)
```

### Annotations & hallucinations
```
POST /annotations/                    (annotator/admin)
GET  /annotations/?project_id=...
POST /annotations/{id}/hallucinations (annotator/admin)
GET  /annotations/hallucinations/
```

### Comparisons
```
POST /comparisons/                    (2+ model IDs)
GET  /comparisons/{comparison_id}
```

### Analytics
```
GET /analytics/overview
GET /analytics/models
GET /analytics/annotators
GET /analytics/agreement
GET /analytics/hallucination
GET /analytics/trends
```

### Exports
```
POST /exports/                        { export_type: "csv" | "json" }
```

### Tasks (placeholder)
```
GET /tasks/{task_id}
```

---

## 12. Frontend screens

| Route | Screen | What it does |
|---|---|---|
| `/login` | Login | Email/password, demo-account quick fill, link to register |
| `/register` | Register | Create account, auto-login on success |
| `/` | Dashboard | KPI cards, recent runs, project cards, CTAs |
| `/projects` | Projects | List/create projects, open project detail with test cases |
| `/datasets` | Datasets | Upload CSV/JSON, list datasets, import test cases, preview |
| `/models` | Models | Register/list/edit models |
| `/evaluations` | Evaluations | Select project, view runs/responses/annotations, score criteria, add responses, submit reviews/hallucinations |
| `/compare` | Compare models | Select models, leaderboard, criterion averages, model × criterion matrix |
| `/analytics` | Analytics | KPI summary, model performance, trends, annotator activity, agreement, hallucination findings |
| `/reports` | Reports | Download CSV/JSON, export notes |
| `/settings` | Settings | Profile and workspace info, logout |

All routes except `/login` and `/register` are wrapped in `RequireAuth`. Unknown paths redirect to `/`.

---

## 13. Seeded demo workspace

The seed script (`backend/seed_demo.py`) is idempotent and creates:

| Entity | Count |
|---|---|
| Users | 5 |
| Projects | 4 |
| Datasets | 6 |
| Test cases | 30 |
| Models | 4 |
| Evaluation criteria | 5 |
| Model responses | 73 |
| Evaluation runs | 74 |
| Evaluation scores | 364 |
| Annotations | 37 |
| Hallucination findings | 8 |

Additional facts:
- Average score: **8.27**
- Agreement: **33.33%**
- Recent activity: 17 runs in the last 7 days
- Leaderboard: GPT-4o 9.25 → Claude 3.5 Sonnet 8.79 → Llama 3.1 70B 7.56 → Gemini 1.5 Pro 6.38
- The seed includes intentionally lower-quality responses with policy/code errors so hallucination and low-score views have realistic data.
- Dates are spread across time so trend charts look natural.

Demo accounts:

| Role | Email | Password |
|---|---|---|
| Admin | `admin@modelpulse.ai` | `admin123` |
| Annotator | `annotator@modelpulse.ai` | `annotator123` |
| Annotator 2 | `annotator2@modelpulse.ai` | `annotator123` |
| Viewer | `viewer@modelpulse.ai` | `viewer123` |

The owner’s real account `vijaypandav145@gmail.com` is also an admin.

---

## 14. Sample upload files

- `sample_data/agentic_tool_use.csv` — 6 agentic tool-use prompts.
- `sample_data/agentic_tool_use.json` — 4 policy/tool-safety prompts.

Both are accepted by the Datasets upload flow and become test cases.

---

## 15. Security model

- JWT bearer tokens, HS256, 60-minute expiry, `sub` = user email.
- Password hashing: Passlib `pbkdf2_sha256`.
- Role dependencies for write endpoints; ownership checks on selected project/model operations.
- Inactive users blocked at token resolution.
- CORS restricted to local frontend origins.
- Secret key and DB URL configurable via environment variables.
- CSV export sanitizes formula-injection prefixes.
- File upload capped at 10 MB; CSV/JSON parsing validates prompt fields.

Known prototype gaps (intentional for a demo):
- JWT stored in `localStorage` (XSS-accessible) instead of httpOnly cookies.
- Role assignment on self-registration is email-prefix based.
- Default dev secret key must be changed in production.
- No rate limiting, email verification, password reset, or refresh tokens.
- Uploaded files are stored locally; no virus scanning.

---

## 16. Testing & QA performed

- `npx tsc --noEmit` — clean.
- `npx vite build` — succeeds (59 modules, ~323 KB JS, ~27 KB CSS).
- Backend health check — `{"status":"healthy","database":"connected"}`.
- Login verified for all seeded roles.
- Analytics verified against seeded totals.
- Manual browser E2E:
  1. Created a project from the UI.
  2. Uploaded `agentic_tool_use.csv` → 6 test cases imported.
  3. Added a model response, created a run, recorded a weighted score.
  4. Submitted an annotation with comments.
  5. Compared all 4 models → leaderboard + criterion matrix.
  6. Verified analytics (8 hallucinations, 33.33% agreement).
  7. Exported CSV and JSON.
  8. Swept all 9 app pages → 0 console errors, 0 failed requests.
- Screenshots captured from the running app with headless Chrome/CDP.

**Not present:** automated pytest suite, Playwright/Cypress suite, CI pipeline. `backend/tests/` is empty.

---

## 17. What is real vs. simulated (important for another AI)

**Real / functional:**
- Authentication, roles, and route protection.
- CRUD for projects, datasets, models, criteria, responses, runs, scores, annotations, hallucinations.
- CSV/JSON upload parsing and test-case creation.
- Weighted score computation from recorded scores.
- Comparison leaderboard and criterion matrix computed from DB.
- Analytics computed from DB (averages, trends, agreement, hallucination breakdowns).
- CSV/JSON export generation.
- Responsive React UI, validation, toasts, loading/error states.
- Idempotent seed with realistic data.

**Simulated / not integrated:**
- No live OpenAI/Anthropic/Google/Llama API calls. Model responses are stored records (seeded or manually entered), not generated by providers.
- No background job queue; `/tasks/{id}` is a placeholder.
- No email, notifications, billing, or multi-tenant isolation.
- No public deployment; runs locally only.
- Audit log has a data model but no UI.
- Charts are custom-drawn; no charting library.

---

## 18. Known limitations / roadmap

- [ ] Live model provider integrations (OpenAI / Anthropic / Google / local).
- [ ] Automated pytest + Playwright suites and CI.
- [ ] PostgreSQL + Redis + Celery deployment profile.
- [ ] Public demo deployment (e.g., Render/Railway + Vercel).
- [ ] Team invitations and per-project permissions.
- [ ] Audit-log UI.
- [ ] Refresh tokens / httpOnly cookie auth.
- [ ] Pagination and server-side filtering for large datasets.
- [ ] Dataset deletion and re-import workflows.

---

## 19. How to run

### One-click (Windows)
```bat
start-modelpulse.bat
```

### Manual
```bash
# Terminal 1 — backend
cd backend
python -m pip install -r requirements.txt
set PYTHONPATH=%CD%          # PowerShell: $env:PYTHONPATH=$PWD
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Terminal 2 — frontend
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. API docs: http://127.0.0.1:8001/docs.

### Seed (optional; DB already seeded)
```bash
cd backend
set PYTHONPATH=%CD%
python seed_demo.py
```

### Environment
Copy `.env.example` to `.env`. Defaults use SQLite; set `DATABASE_URL` or `POSTGRES_DSN` for PostgreSQL, and change `SECRET_KEY` for anything public.

---

## 20. Git & portfolio state

- Local Git repo initialized on branch `main`.
- Commits:
  - `1ee7b4a` — feat: ModelPulse Intelligence — AI model evaluation platform
  - `f23ec1d` — chore: add backend requirements and install docs
  - plus a docs commit for this summary
- Remote: **not configured yet**. Repo is ready to push to GitHub as `modelpulse-intelligence`.
- `.gitignore` excludes DBs, `.env`, logs, uploads, `node_modules`, `dist`.
- `.gitattributes` normalizes LF/CRLF; binaries marked.
- 9 screenshots in `docs/screenshots/` for README/LinkedIn.
- README includes feature list, screenshots, setup, demo accounts, architecture, and test results.

---

## 21. Glossary

- **Test case** — a prompt (plus optional expected answer/context) used to evaluate models.
- **Model response** — a stored output from a model for a test case.
- **Evaluation run** — a scoring session for one model response.
- **Criterion** — a rubric dimension with min/max and weight (e.g., Accuracy).
- **Weighted score** — normalized weighted average of criterion scores, rescaled to the rubric range.
- **Annotation** — a human review with overall score, comments, and approval status.
- **Hallucination finding** — a claim-level record of unsupported/contradicted output.
- **Agreement** — percentage of test cases where two annotators gave the exact same overall score.
- **Leaderboard** — models ranked by average score across recorded evaluations.

---

## 22. Copy-paste prompt for another AI

> I built **ModelPulse Intelligence**, a full-stack AI model evaluation and benchmarking platform. It lets a team upload CSV/JSON datasets, import them as test cases under projects, register AI models, store model responses, score responses against weighted rubric criteria, add human annotations with approval status, record hallucination findings (type, claim, evidence, severity), compare models on a leaderboard with a per-criterion matrix, view analytics (model averages, score trends, annotator activity, inter-annotator agreement, hallucination breakdowns), and export CSV/JSON reports. The backend is FastAPI + SQLAlchemy 2 + Pydantic v2 + JWT auth + SQLite (PostgreSQL-ready), with 12 tables (users, projects, datasets, test_cases, models, model_responses, evaluation_criteria, evaluation_runs, evaluation_scores, annotations, hallucination_findings, audit_logs) and REST endpoints under `/api/v1`. The frontend is React 19 + TypeScript + Vite 5 + Tailwind CSS 4, with 9 app screens plus login/register and role-based access (admin, annotator, viewer). It ships with an idempotent seed: 5 users, 4 projects, 6 datasets, 30 test cases, 4 models, 5 criteria, 73 responses, 74 runs, 364 scores, 37 annotations, and 8 hallucination findings; GPT-4o leads at 9.25, agreement is 33.33%, average score 8.27. Model responses are seeded/manual — there are no live LLM provider calls yet. The app is local-only (FastAPI on 8001, Vite on 5173), TypeScript compiles clean, the production build succeeds, and all pages were browser-tested with zero console errors. No automated test suite or public deployment yet. I want help with [your question].
