# Apollo AI Architecture

Apollo AI is organized as a two-service SaaS application:

- `apps/web`: Next.js and TypeScript user interface.
- `apps/api`: FastAPI service exposing REST and WebSocket APIs.

PostgreSQL is the system of record. The backend owns authentication, tenant-aware domain data, agent orchestration, and log streaming. The frontend consumes the backend through typed API boundaries.

## Boundaries

- Frontend code must not access the database directly.
- Backend code owns persistence, authentication, authorization, and agent execution.
- Infrastructure code lives under `infra/` and must be runnable locally with Docker Compose.
