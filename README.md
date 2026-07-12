# Apollo AI

Apollo AI is a production-oriented SaaS application for coordinating specialized AI software delivery agents across product, architecture, engineering, QA, security, and operations workflows.

## Status

The repository is being built milestone by milestone. See [TODO.md](TODO.md) for remaining work.

## Project Vision

Apollo AI aims to provide an autonomous software engineering workflow where specialized AI agents collaborate to transform an idea into a production-ready software project.

Instead of relying on a single AI model, Apollo AI assigns responsibilities to dedicated agents such as Product Manager, Architect, Backend Engineer, Frontend Engineer, QA Engineer, Security Engineer, and DevOps Engineer. Each agent produces structured artifacts that are combined into a unified development workflow.

The long-term goal is to create a platform capable of planning, implementing, validating, securing, and deploying software projects with minimal human intervention while preserving transparency and developer control.

## Documentation

| Guide | Description |
|---|---|
| [Architecture](docs/architecture.md) | System boundaries and design decisions |
| [API Reference](docs/api.md) | REST and WebSocket endpoint documentation |
| [Development](docs/development.md) | Setup guide, testing, and common tasks |
| [Deployment](docs/deployment.md) | Docker, environment config, and production notes |

## Repository Layout

```text
apollo-ai/
  apps/
    api/      FastAPI backend service
    web/      Next.js frontend application
  docs/       Architecture, API, development, and deployment docs
  infra/      Docker, compose, and deployment assets
  .github/    GitHub Actions CI workflows
```

## Tech Stack

- Next.js
- TypeScript
- Tailwind CSS
- FastAPI
- PostgreSQL
- SQLAlchemy
- Docker
- GitHub Actions
- JWT Authentication

## Features

### Current Features

- Multi-agent software engineering workflow (Product Manager, Architect, Backend Engineer, Frontend Engineer, QA Engineer, Security Engineer, DevOps Engineer)
- Product requirement generation with acceptance criteria and risk assessment
- Software architecture planning (service boundaries, data flow, quality attributes)
- Backend and frontend implementation planning
- QA strategy generation with regression scope and release criteria
- Security threat modeling and secure deployment reviews
- DevOps pipeline and infrastructure planning
- JWT-based authentication (register, login, profile)
- Workspace and run management via REST API
- Live agent execution logs via WebSocket streaming
- Operations dashboard with agent roster and run queue
- PostgreSQL persistence with Alembic migrations
- Docker-based local development with Compose
- GitHub Actions CI (lint, test, build)
- Unit and integration test suites

## Development

Prerequisites:

- Node.js 20.9 or newer
- Python 3.12 or newer
- PostgreSQL 16 or newer

Install dependencies:

```bash
npm install
```

Run frontend checks:

```bash
npm run build
npm run lint
npm run test
```

Start the backend locally after installing Python dependencies:

```bash
python -m uvicorn apollo_ai_api.main:app --app-dir apps/api --reload
```

Start the frontend locally:

```bash
npm run dev:web
```

Run the full stack with Docker:

```bash
docker compose up --build
```

See the [Development guide](docs/development.md) for detailed instructions.
