# ModelPulse Intelligence — AI Model Evaluation & Benchmarking Platform

**Final Delivery Report · 12 December 2026**

ModelPulse Intelligence is a full-stack prototype for evaluating, scoring and comparing AI models with
human review, hallucination assessment, analytics and exports. It runs end-to-end with
realistic seeded data plus a worked dataset-upload → response → run → score → review flow.

**Screenshots:** `docs/screenshots/` — login, dashboard, projects, datasets, evaluations, compare, analytics, hallucination findings, reports.

---

## 1. Live Demo

| Item | Value |
|------|-------|
| App | **http://localhost:5173** |
| API | http://127.0.0.1:8001 |
| Swagger | http://127.0.0.1:8001/docs |
| Health | http://127.0.0.1:8001/health |
| Database | SQLite — `backend/modelpulse_dev.db` |

### Demo accounts

| Role | Email | Password | Access |
|------|-------|----------|--------|
| Admin | `admin@modelpulse.ai` | `admin123` | Everything |
| Annotator | `annotator@modelpulse.ai` | `annotator123` | Score, review, export |
| Annotator 2 | `annotator2@modelpulse.ai` | `annotator123` | Second reviewer for agreement |
| Viewer | `viewer@modelpulse.ai` | `viewer123` | Read-only |

Your own account (`vijaypandav145@gmail.com`) was promoted to **admin**.

### One-click start

```bat
modelpulse\start-modelpulse.bat
```

Or manually:

```bash
# Terminal 1 — backend
cd modelpulse-intelligence/backend
set PYTHONPATH=%CD%          # PowerShell: $env:PYTHONPATH=$PWD
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Terminal 2 — frontend
cd modelpulse-intelligence/frontend
npm run dev
```

Seed / reseed the database (idempotent):

```bash
cd modelpulse-intelligence/backend
set PYTHONPATH=%CD%
python seed_demo.py
```

---

## 2. What Was Built

### Backend (FastAPI + SQLAlchemy 2 + JWT)
- Auth: register, login, `/auth/me`, bcrypt hashing, role-based access control
- Projects: CRUD + project test cases, category filtering
- Datasets: CSV/JSON upload with flexible column mapping, validation, stored files, import into projects
- Models: registration by provider/category, listing, removal
- Criteria: weighted numeric scoring (normalized weights)
- Model responses: ingest model output per test case/model
- Evaluation runs: create, score per criterion, weighted total, status tracking
- Annotations: per-annotator reviews with scores/comments/status
- Hallucination findings: typed claims with evidence and severity
- Comparisons: leaderboard, per-criterion averages, per-model criterion matrix
- Analytics: overview, models, trends, annotators, agreement, hallucination breakdown
- Exports: CSV (formula-injection safe) and JSON
- Audit log, health check, OpenAPI docs

### Frontend (React 19 + TypeScript + Vite + Tailwind)
- 9 pages: Dashboard, Projects, Datasets, Models, Evaluations, Compare, Analytics, Reports, Settings
- Auth context with cached profile refresh (`/auth/me`)
- Typed API client, loading/empty/error states, toasts, badges, responsive tables
- Dataset upload directly into a project with live test-case preview
- Evaluations workspace: criteria, responses, runs, scoring, human review
- Comparison leaderboard and criterion matrix
- Analytics cards including hallucination type/severity

---

## 3. Seeded Workspace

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
| Scores | 364 |
| Annotations | 37 |
| Hallucination findings | 8 |

**Projects**
1. **Customer Support Quality** — policy-grounded support answers, QA category
2. **Code Review Assistant** — bug/security review quality, coding category
3. **Multilingual FAQ Assistant** — Hindi/Hinglish/Spanish/French/German/Japanese, multilingual category
4. **Agentic Tool Use Demo** — created through the UI during E2E upload test

**Leaderboard:** GPT-4o 9.25 → Claude 3.5 Sonnet 8.79 → Llama 3.1 70B 7.56 → Gemini 1.5 Pro 6.38.

**Hallucination mix:** contradicted claim ×3, unsupported claim ×2, incorrect reference ×1, missing citation ×1, unverifiable statement ×1; 5 high / 2 medium / 1 low.

**Agreement:** 33.33% across 19 shared test cases (6 agreeing pairs).

---

## 4. End-to-End Verification

Executed in a real browser end-to-end; see `CHECKLIST.md` for the full matrix.

1. Created a project through the UI.
2. Uploaded `sample_data/agentic_tool_use.csv` into it → **6 test cases imported**.
3. Added a model response, created a run, scored a criterion (weighted score 81).
4. Submitted a human annotation (8.5 + comments).
5. Compared all 4 models → leaderboard + per-model criterion matrix.
6. Analytics showed hallucination card (8 flags) and agreement.
7. Exported CSV (363 rows) and JSON (178 KB).
8. Swept all 9 pages: **0 console errors, 0 failed requests**.
9. `npx tsc --noEmit` clean; production build succeeds.

---

## 5. Sample Data Files

- `modelpulse-intelligence/sample_data/agentic_tool_use.csv` — 6 agentic tool-use prompts
- `modelpulse-intelligence/sample_data/agentic_tool_use.json` — 4 policy/tool-safety prompts

Both are accepted by the Datasets uploader and imported as project test cases.

---

## 6. Architecture

```
modelpulse-intelligence/
├─ backend/
│  ├─ app/
│  │  ├─ api/            # auth, projects, datasets, models, evaluations,
│  │  │                  # responses, annotations, comparisons, analytics, exports, tasks
│  │  ├─ core/           # config, database, security
│  │  ├─ models/         # SQLAlchemy models (17+)
│  │  ├─ schemas/        # Pydantic request/response models
│  │  ├─ repositories/   # data-access helpers
│  │  └─ services/       # scoring + export logic
│  ├─ seed_demo.py        # idempotent realistic seed
│  └─ modelpulse_dev.db    # SQLite (local demo)
├─ frontend/
│  └─ src/
│     ├─ pages/          # 9 screens
│     ├─ components/     # UI kit
│     ├─ hooks/          # useAuth, useAsync
│     └─ services/api.ts # typed API client
├─ sample_data/          # uploadable CSV/JSON
├─ CHECKLIST.md          # QA checklist + test matrix
└─ start-modelpulse.bat   # one-click launcher
```

**Stack:** Python 3, FastAPI, SQLAlchemy 2, Pydantic v2, SQLite, JWT/bcrypt, React 19, TypeScript, Vite, Tailwind CSS.

---

## 7. Scope Notes

- Model outputs are ingested/stored (no live provider API keys required for the demo).
- SQLite is used for the local prototype; models are PostgreSQL-compatible.
- Celery/Redis scaffolding exists but is not required for the demo.
- Manual/API/UI end-to-end testing was performed; automated test suites are listed as future work.

---

**Status:** Complete, seeded, tested and demo-ready. Portfolio presentation link: **http://localhost:5173**
