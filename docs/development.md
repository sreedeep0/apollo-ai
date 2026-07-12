# Development Guide

## Prerequisites

- **Node.js** 20.9 or newer
- **Python** 3.12 or newer
- **PostgreSQL** 16 or newer (optional — see below)

## Project structure

```
apollo-ai/
  apps/
    api/       FastAPI backend
    web/       Next.js frontend
  docs/        Documentation
  infra/       Docker assets
  .github/     CI workflows
```

## Quick start

### 1. Start the database

```bash
docker compose up db
```

This starts PostgreSQL on port 5432. The credentials are defined in `docker-compose.yml` (user: `apollo`, password: `apollo`, database: `apollo_ai`).

If you don't have Docker, start PostgreSQL locally and set the `DATABASE_URL` environment variable:

```bash
export DATABASE_URL="postgresql+psycopg://user:pass@localhost:5432/apollo_ai"
```

### 2. Run database migrations

```bash
cd apps/api
alembic upgrade head
```

### 3. Start the API server

```bash
python -m uvicorn apollo_ai_api.main:app --app-dir apps/api --reload
```

The API is available at `http://localhost:8000`. OpenAPI docs at `http://localhost:8000/docs`.

### 4. Start the frontend

In a separate terminal:

```bash
npm install
npm run dev:web
```

The frontend is available at `http://localhost:3000`.

### 5. Run the full stack with Docker

```bash
docker compose up --build
```

This starts PostgreSQL, the API, and the frontend.

## Testing

### Backend tests

```bash
cd apps/api
python -m pytest tests/ -v
```

The test suite has two categories:

- **Unit tests** (`tests/test_*.py`) — mock the database, run quickly
- **Integration tests** (`tests/integration/test_*.py`) — use a file-based SQLite database, verify the full request-to-database cycle

### Frontend checks

```bash
npm run build        # Next.js production build
npm run lint         # ESLint
npm run test         # TypeScript type-check
```

### Continuous Integration

A GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and pull request to the `main` branch:

| Job | Steps |
|---|---|
| `backend` | Ruff lint → pytest (unit + integration) |
| `frontend` | TypeScript check → ESLint → Next.js build |

## Common tasks

### Adding a database migration

```bash
cd apps/api
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Adding a new agent

1. Create `apollo_ai_api/agents/<role>.py` extending `BaseAgent`
2. Add the role to `AgentRole` in `agents/roles.py`
3. Register the agent in `agents/__init__.py`
4. Add the agent to `_PIPELINE_STEPS` in `services/orchestrator.py`

### Environment variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg://apollo:apollo@localhost:5432/apollo_ai` | PostgreSQL connection string |
| `JWT_SECRET` | `change-me-in-production` | Secret key for JWT signing |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime in minutes |
| `APP_ENV` | `development` | Application environment |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | API base URL for the frontend |

## Code style

- **Python**: Follow the ruff configuration in `apps/api/pyproject.toml`. Run `ruff check` before committing.
- **TypeScript**: The project uses Next.js with strict TypeScript. Run `tsc --noEmit` to type-check.
- **Commits**: Use conventional commits (`feat:`, `fix:`, `test:`, `docs:`, `ci:`, `chore:`).
