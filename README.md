# AgentR

Operations platform for a restaurant group with several restaurants and production kitchens:
orders, production, inventory, procurement, HR and communication in one responsive web app.

**Status:** foundation (Phase 0). Backend, frontend, database and CI run and are tested.
Business features are built phase by phase.

## Stack

| Part | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS, react-i18next (English and German) |
| Backend | Python, FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL 16 (Docker for local development) |
| Checks | pytest, Vitest, Ruff, oxlint, GitHub Actions |

## Structure

```
AgentR/
├── docker-compose.yml   local PostgreSQL
├── .env.example         configuration template
├── backend/             FastAPI application, migrations, tests
├── frontend/            React application
└── .github/workflows/   CI
```

## Requirements

- Docker Desktop
- Python 3.11 or newer
- Node.js 20 or newer
- Git

## Setup

```bash
cp .env.example .env              # then set your own POSTGRES_PASSWORD and SECRET_KEY
docker compose up -d db

cd backend
python -m venv .venv
source .venv/Scripts/activate     # macOS/Linux: source .venv/bin/activate
pip install -r requirements.lock
pip install -e . --no-deps
alembic upgrade head

cd ../frontend
npm install
```

If port 5432 is already used on your machine, set `POSTGRES_PORT=5433` in `.env`
before starting the database.

## Run

Start Docker Desktop and the database first (`docker compose up -d db`), then use two terminals:

```bash
# Terminal 1: API on http://localhost:8000 (interactive docs at /docs)
cd backend
source .venv/Scripts/activate
uvicorn app.main:app --reload

# Terminal 2: web app on http://localhost:5173
cd frontend
npm run dev
```

## Test and check

```bash
cd backend
ruff format --check . && ruff check .
pytest                      # all tests, needs the database running
pytest -m "not integration" # without the database

cd ../frontend
npm run lint && npm test && npm run build
```

Run backend commands from inside `backend/`, because the tool configuration lives there.

## Health endpoints

- `GET /health`: the process is alive; does not use the database.
- `GET /ready`: the API can serve requests; returns 503 if the database is unreachable.

## Database migrations

Every schema change is a migration, never a manual edit:

```bash
cd backend
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

Import new model modules in `backend/alembic/env.py` so Alembic can see them.

## Configuration and secrets

All configuration comes from environment variables (`.env` locally, not committed).
Never commit passwords or keys.

## Conventions

- Each backend module separates models, schemas, services (business rules) and routers.
- Permissions are enforced in the backend, not only in the interface.
- Quantities use exact decimals with an explicit unit, never floats.
- User-facing text lives in `frontend/src/i18n/` (English and German).
- Demo data is kept apart from real data.