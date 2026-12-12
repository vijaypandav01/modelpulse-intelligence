# ⚡ ModelPulse Intelligence

**AI model evaluation, human review, hallucination detection and benchmarking — in one workspace.**

ModelPulse Intelligence is a full-stack platform for teams that need to know *which AI model actually performs best* on their workload. Upload a dataset, capture model outputs, score them against weighted criteria, add human reviews, flag hallucinations, compare models side-by-side and export the results.

Built with **FastAPI + React 19 + TypeScript + SQLite (PostgreSQL-ready)** and comes with a realistic demo workspace so every screen works on first run.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178C6?logo=typescript&logoColor=white)](https://typescriptlang.org)
[![Vite](https://img.shields.io/badge/Vite-5-646CFF?logo=vite&logoColor=white)](https://vitejs.dev)

---

## Why I built this

I built this as a portfolio project after spending too much time comparing model outputs in scattered docs and spreadsheets. I wanted one place to store test cases, score responses with a consistent rubric, and actually see *why* one model beat another — not just a single average.

This is a working prototype, not a production product. The biggest missing piece is live model integrations: right now responses are seeded or added manually. That's the next thing I want to build.

---

## 📸 Screenshots

| Dashboard | Compare models |
|-----------|----------------|
| ![Dashboard](docs/screenshots/02-dashboard.png) | ![Compare](docs/screenshots/06-compare.png) |

| Datasets & import | Analytics |
|-------------------|-----------|
| ![Datasets](docs/screenshots/04-datasets.png) | ![Analytics](docs/screenshots/07-analytics.png) |

| Hallucination findings | Login |
|------------------------|-------|
| ![Hallucinations](docs/screenshots/09-hallucinations.png) | ![Login](docs/screenshots/01-login.png) |

More in [`docs/screenshots`](docs/screenshots).

---

## ✨ Features

### Evaluation workspace
- **Projects** — organise evaluations by category (QA, coding, multilingual, summarization, instruction following…)
- **Datasets** — upload CSV/JSON, validate rows and import them directly as test cases
- **Models** — register GPT, Claude, Gemini, Llama or custom models
- **Criteria** — weighted, numeric rubrics with min/max ranges
- **Model responses** — store outputs per test case and model
- **Evaluation runs** — score runs per criterion with feedback and weighted totals
- **Human review** — annotations with scores, comments and approval status

### Quality & insight
- **Hallucination assessment** — structured findings by type and severity, with claim/evidence text
- **Model comparison** — leaderboard, criterion averages and a per-model criterion matrix
- **Analytics** — model performance, score trends, annotator activity and inter-annotator agreement
- **Reports** — CSV export (formula-injection safe) and structured JSON export
- **Audit log** — track key workspace events

### Access & security
- JWT authentication with bcrypt password hashing
- Role-based access control: **Admin**, **Annotator**, **Viewer**
- Owner and role checks on write operations and exports
- Shared workspace: every signed-in user can browse projects, datasets and results

---

## 🚀 Quick start

### Option 0 — clone

```bash
git clone https://github.com/<your-username>/modelpulse-intelligence.git
cd modelpulse-intelligence
```

### Option 1 — one click (Windows)

```bat
start-modelpulse.bat
```

Starts the backend on **8001**, the frontend on **5173**, and opens the browser.

### Option 2 — manual

```bash
# Terminal 1 — backend
cd backend
python -m pip install -r requirements.txt
set PYTHONPATH=%CD%                 # PowerShell: $env:PYTHONPATH=$PWD
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001

# Terminal 2 — frontend
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** · API docs at **http://127.0.0.1:8001/docs**

### Seed the demo workspace

```bash
cd backend
set PYTHONPATH=%CD%
python seed_demo.py
```

The seed is idempotent — safe to run multiple times. It creates 5 users, 4 projects, 6 datasets, 30 test cases, 4 models, 73 model responses, 74 runs, 364 scores, 37 annotations and 8 hallucination findings.

---

## 🔑 Demo accounts

| Role | Email | Password |
|------|-------|----------|
| Admin | `admin@modelpulse.ai` | `admin123` |
| Annotator | `annotator@modelpulse.ai` | `annotator123` |
| Annotator 2 | `annotator2@modelpulse.ai` | `annotator123` |
| Viewer | `viewer@modelpulse.ai` | `viewer123` |

> Development credentials only. Change them before any public deployment.

---

## 🧪 Tested end-to-end

A full browser run was performed against the running stack:

1. Created a project from the UI
2. Uploaded `sample_data/agentic_tool_use.csv` → **6 test cases imported**
3. Added a model response, created a run, recorded a weighted score
4. Submitted a human annotation with comments
5. Compared all 4 models → leaderboard + criterion matrix
6. Verified analytics (8 hallucination findings, agreement 33.33%)
7. Exported CSV and JSON
8. Swept all 9 pages → **0 console errors, 0 failed requests**

`npx tsc --noEmit` is clean and `npx vite build` succeeds. See [`CHECKLIST.md`](CHECKLIST.md) for the full QA matrix and [`FINAL_REPORT.md`](FINAL_REPORT.md) for the delivery report.

---

## 🏗️ Architecture

```
modelpulse-intelligence/
├── backend/
│   ├── app/
│   │   ├── api/            # auth, projects, datasets, models, evaluations,
│   │   │                   # responses, annotations, comparisons, analytics, exports
│   │   ├── core/           # config, database, security
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── repositories/   # data access helpers
│   │   └── services/       # scoring & export logic
│   ├── seed_demo.py        # idempotent demo seed
│   └── modelpulse_dev.db   # SQLite (local demo)
├── frontend/
│   └── src/
│       ├── pages/          # 9 screens
│       ├── components/     # UI kit & layout
│       ├── hooks/          # useAuth, useAsync
│       └── services/       # typed API client
├── docs/screenshots/       # README & portfolio images
├── sample_data/            # uploadable CSV/JSON files
├── CHECKLIST.md            # QA checklist
├── FINAL_REPORT.md         # delivery report
└── start-modelpulse.bat    # one-click launcher
```

### Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, FastAPI, Pydantic v2, SQLAlchemy 2 |
| Auth | JWT, bcrypt |
| Database | SQLite (local), PostgreSQL-compatible models |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS |
| Charts / UI | Custom SVG/CSS visualisations, responsive tables |
| Exports | CSV (formula-injection safe), JSON |

### API surface (selected)

```
POST /api/v1/auth/register          POST /api/v1/auth/login
GET  /api/v1/auth/me

GET/POST      /api/v1/projects/
GET/POST      /api/v1/models/
GET/POST      /api/v1/evaluations/criteria
POST          /api/v1/datasets/upload
GET           /api/v1/projects/{id}/test-cases
GET/POST      /api/v1/responses/
POST          /api/v1/evaluations/
POST          /api/v1/evaluations/{run_id}/score
GET/POST      /api/v1/annotations/
POST          /api/v1/annotations/{id}/hallucinations
GET           /api/v1/analytics/overview
GET           /api/v1/analytics/models
GET           /api/v1/analytics/agreement
GET           /api/v1/analytics/hallucination
POST          /api/v1/comparisons/
POST          /api/v1/exports/
```

Full interactive docs: **http://127.0.0.1:8001/docs**

---

## 📂 Sample data

- `sample_data/agentic_tool_use.csv` — 6 agentic tool-use prompts
- `sample_data/agentic_tool_use.json` — 4 policy/tool-safety prompts

Upload either file from **Datasets**, choose a project, and the rows become test cases instantly.

---

## 🗺️ Roadmap

- [ ] Live model provider integrations (OpenAI / Anthropic / Google)
- [ ] PostgreSQL + Redis + Celery deployment profile
- [ ] Automated pytest and Playwright suites
- [ ] Public demo deployment
- [ ] Team invitations and per-project permissions

---

## 📄 Documentation

- [CHECKLIST.md](CHECKLIST.md) — feature checklist, QA matrix, seed snapshot
- [FINAL_REPORT.md](FINAL_REPORT.md) — architecture, features, test results
- [PROJECT_STATUS.md](PROJECT_STATUS.md) — build progress log

---

**ModelPulse Intelligence** — because shipping an AI feature without evaluation is just guessing.

Built by **Vijay Pandav** · [GitHub](https://github.com/vijaypandav01)
