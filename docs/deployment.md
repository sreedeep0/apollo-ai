# Deployment Guide

## Local deployment (Docker Compose)

The fastest way to run the full stack locally:

```bash
docker compose up --build
```

This starts three services:

| Service | Image | Port | Dependencies |
|---|---|---|---|
| `db` | `postgres:16-alpine` | `5432` | — |
| `api` | Custom (Dockerfile) | `8000` | `db` (healthy) |
| `web` | Custom (Dockerfile) | `3000` | `api` |

The API auto-runs migrations via Alembic on startup. The frontend proxies API requests to `http://localhost:8000`.

### Verifying the deployment

```bash
# API health
curl http://localhost:8000/api/v1/health

# Frontend
open http://localhost:3000
```

## Production considerations

Before deploying to production, update the following:

### 1. JWT secret

Set a strong, unique secret:

```bash
export JWT_SECRET="$(openssl rand -hex 32)"
```

### 2. Database

Use a managed PostgreSQL instance (RDS, Cloud SQL, etc.) and configure `DATABASE_URL` accordingly. Run migrations before deploying new API versions:

```bash
alembic upgrade head
```

### 3. CORS origins

Update `cors_origins` in `apps/api/apollo_ai_api/config.py` or set the `CORS_ORIGINS` environment variable to restrict allowed origins.

### 4. Environment variables

**.env file** (do not commit to version control):

```
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/apollo_ai
JWT_SECRET=<generated-secret>
APP_ENV=production
CORS_ORIGINS=["https://app.example.com"]
```

**Frontend** — set `NEXT_PUBLIC_API_URL` to the production API URL.

### 5. Docker image tags

Tag images with the commit SHA for traceability:

```bash
docker build -t apollo-api:$(git rev-parse --short HEAD) -f infra/docker/api.Dockerfile .
docker build -t apollo-web:$(git rev-parse --short HEAD) -f infra/docker/web.Dockerfile .
```

### 6. Health checks

Both services expose health endpoints:

- API: `GET /api/v1/health` and `GET /api/v1/ready`
- Web: The Next.js app serves a health-check response at the root

Configure your orchestrator (ECS, Kubernetes, Nomad) to use these for liveness and readiness probes.

## CI/CD

The repository includes a GitHub Actions workflow (`.github/workflows/ci.yml`) that runs linting and tests on every push to `main`.

For a production pipeline, extend it with:

1. **Build and push Docker images** to a container registry
2. **Run database migrations** as a deploy step
3. **Deploy** to the target environment (Kubernetes, ECS, etc.)
