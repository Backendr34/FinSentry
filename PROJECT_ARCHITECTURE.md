# IntelliCredit — Project Architecture & Technology Stack (Detailed)

## Purpose and Scope
This document describes the overall architecture, directory layout, runtime components, development workflows, technology stack, and operational considerations for IntelliCredit — an AI-powered corporate credit appraisal engine. It is intended for developers, DevOps engineers, and reviewers onboarding to the project.

## Goals
- Provide a clear map of where code lives and how components interact.
- List languages, frameworks, and runtime requirements.
- Document development, testing, and deployment steps.
- Describe the ML model lifecycle and production serving considerations.

## Table of Contents
- Overview
- Directory Layout
- High-level Architecture
- Backend (detailed)
- Frontend (detailed)
- ML / Model Lifecycle
- Data & Storage
- Security & Secrets
- Local Development
- Deployment & Scaling Recommendations
- CI / Testing
- Contributing
- Appendix: Useful Commands and Example Requests

## Overview
IntelliCredit is a full-stack application with three main layers:
- API Backend (Python + FastAPI) handling business logic, file uploads, model scoring and PDF/CAM generation.
- Frontend (React + TypeScript + Vite) providing the SPA user interface and visualizations.
- ML layer (scikit-learn / XGBoost) for training and scoring credit models used by services under `services/`.

## Directory Layout (key folders)
- `backend/` — FastAPI application and API routes. Entry point: [backend/main.py](backend/main.py#L1)
  - `backend/api/routes/` — route modules: `upload.py`, `analyze.py`, `research.py`, `score.py`, `loan.py`, `cam.py`.
  - `backend/services/` — domain services and business logic: `risk_scorer.py`, `cam_generator.py`, `loan_recommender.py`, `document_ingestor.py`, `rbi_compliance_engine.py`, `ai_research_agent.py`.
  - `backend/models/` — Pydantic schemas and any DB models (`schemas.py`).
  - `backend/generated_cams/`, `backend/uploads/` — runtime directories for generated outputs and user uploads (auto-created).
- `frontend/` — React + TypeScript source built with Vite.
  - `frontend/src/` — components, pages, lib utilities and API client wrappers.
  - `frontend/src/pages/` — main UI views (e.g., `RiskDashboard.tsx`, `Decision.tsx`, `DocumentUpload.tsx`).
- `ml/` — training scripts and dataset processing (`train_model.py`).
- `data/` — static data such as `sector_risk.json`.

## High-level Architecture & Dataflow
1. User uploads documents via frontend UI.
2. Frontend sends file(s) to backend `/api/upload` endpoint.
3. `document_ingestor` extracts text (MuPDF, Tesseract) and produces structured data.
4. Extracted features are passed to `risk_scorer` and/or ML models for scoring.
5. Business logic in services (loan recommender, compliance engine) produces recommendations and explanations.
6. `cam_generator` creates CAM/PDF reports saved to `generated_cams/` and served at `/files`.

## Backend — Detailed
- Language & Runtime: Python 3.11+ recommended.
- Framework: FastAPI (ASGI). Entry: [backend/main.py](backend/main.py#L1).
- ASGI Server: Uvicorn (recommended `uvicorn main:app --reload --port 8000` for dev).
- Key Dependencies (see `backend/requirements.txt`):
  - Web & API: `fastapi`, `uvicorn`, `python-multipart`, `aiofiles`.
  - Validation: `pydantic`.
  - DB: `sqlalchemy`, `psycopg2-binary` (Postgres). If using SQLite for local dev, adjust dependencies.
  - AI / LLM: `langchain`, `openai`, `langchain-openai`.
  - Document processing: `pymupdf`, `pytesseract`, `Pillow`.
  - ML: `scikit-learn`, `xgboost`, `numpy`, `pandas`, `joblib`.
  - PDF generation: `reportlab`.

 - Routing and Major Endpoints (convention-based prefixes):
  - `POST /api/upload` — upload documents (multipart/form-data).
  - `POST /api/analyze` — run content analysis and return extracted features/insights.
  - `GET /api/research` — search/insights endpoints (may proxy to LLM-powered research flows).
  - `POST /api/score` — submit structured features to return a risk score and explanation.
  - `POST /api/loan` — loan recommendation endpoint.
  - `GET /api/cam/{id}` — generate or fetch CAM report for an entity.

 - Configuration & Environment Variables (recommended):
  - `DATABASE_URL` — SQLAlchemy connection string (Postgres recommended for prod).
  - `OPENAI_API_KEY` — API key for LLM usage.
  - `ENVIRONMENT` — `development`/`production`.
  - `S3_BUCKET` / `S3_ENDPOINT` (optional) — if storing files in object storage.
  - `REDIS_URL` (optional) — for caching or async job coordination.

Example `.env` (dev):

```text
DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/intellicredit
OPENAI_API_KEY=sk-xxx
ENVIRONMENT=development
```

## Frontend — Detailed
- Language: TypeScript + React 18
- Build tool: Vite (fast dev server and build)
- Styling: Tailwind CSS + PostCSS
- Major libraries: `react-router-dom`, `axios` (HTTP), `chart.js` + `react-chartjs-2` (visualizations), `react-dropzone` (file uploads), Radix UI primitives, Framer Motion.

- Dev commands (in `frontend/`):
  - Install: `npm install`
  - Dev: `npm run dev` (runs Vite dev server, default port 5173)
  - Build: `npm run build`
  - Preview: `npm run preview`

- Client API pattern: `frontend/src/lib/api.ts` holds Axios wrappers; prefer a single source of truth for base URL and token handling.

## ML / Model Lifecycle
- Development: model training lives in `ml/train_model.py`. Use local datasets or sample data to iterate.
- Serialization: trained models should be saved with `joblib` or `pickle` to a `models/` or `artifacts/` directory and versioned.
- Scoring: `services/risk_scorer.py` wraps model loading and scoring logic and returns interpretable outputs (feature importance, SHAP values optional).
- Retraining: schedule periodic retraining with new labeled data; track dataset versions and model metrics.

## Data & Storage
- Local storage: `uploads/` and `generated_cams/`. These are created at runtime by the backend.
- Persistent storage: prefer cloud object storage (S3) or a persistent filesystem for generated artifacts in production.
- Database: Postgres is recommended for transactional data and audit logs.

## Security & Secrets
- Do not commit API keys or `.env` to source control. Add `.env` to `.gitignore`.
- Use role-based access control on endpoints; add authentication middleware (JWT or OAuth) if exposing to external users.
- Sanitize uploaded files and enforce size/type limits.

## Deployment & Scaling Recommendations
- Containerization: Dockerize the backend and frontend for consistent deployments.
- Suggested stack:
  - Backend: container with Uvicorn + Gunicorn or Uvicorn workers behind Nginx (or use an ASGI server manager).
  - Frontend: build static assets (Vite) and serve via CDN / static hosting (Netlify, Vercel) or behind Nginx.
  - ML models: either load into the backend process or serve via a dedicated model server (TorchServe, custom Flask/FastAPI) if models are heavy.
  - Use a message broker (RabbitMQ/Redis) for async tasks (document processing, long-running CAM builds).

## CI / Testing
- Add linting (flake8/ruff for Python; eslint for frontend) and type checking (`mypy`, TypeScript).
- Unit tests: add `pytest` tests for backend business logic and `vitest`/`jest` for frontend components.
- Example CI (GitHub Actions): run `pip install -r requirements.txt` -> run backend tests -> build frontend -> run frontend tests -> optionally build Docker images.

## Observability
- Add structured logging (stderr/stdout JSON), and an aggregation tool (Datadog/ELK) in production.
- Expose health and metrics endpoints (`/health`, Prometheus metrics) in the backend.

## Contributing & Development Tips
- Branching: use feature branches and open PRs for review.
- Local dev workflow:
  1. Start backend: install Python deps, set `.env`, run `uvicorn main:app --reload --port 8000`.
  2. Start frontend: `npm install && npm run dev` (runs on port 5173).
  3. In frontend, configure API base URL to `http://localhost:8000/api`.

## Appendix: Useful Commands
- Backend (from `backend/`):

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\\Scripts\\activate on Windows
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

- Frontend (from `frontend/`):

```bash
npm install
npm run dev
```

- Docker (quick example):

```bash
# build backend image
docker build -t intellicredit-backend -f backend/Dockerfile backend
# build frontend image (or build static and serve separately)
```

## Example API request (upload)

```http
POST /api/upload HTTP/1.1
Host: localhost:8000
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary

------WebKitFormBoundary
Content-Disposition: form-data; name="file"; filename="statement.pdf"
Content-Type: application/pdf

<binary data>
------WebKitFormBoundary--
```

## Final Notes & Next Improvements
- Add more explicit OpenAPI documentation for each endpoint (FastAPI auto-generates docs at `/docs`).
- Add Dockerfiles and a `docker-compose.yml` for full-stack local orchestration (Postgres, Redis, backend, frontend).
- Add automated model evaluation and a model registry for production model management.

---
Generated/Updated on: 2026-03-10
