# Apollo AI

Apollo AI is a production-oriented SaaS application for coordinating specialized AI software delivery agents across product, architecture, engineering, QA, security, and operations workflows.

## Status

The repository is being built milestone by milestone. See [TODO.md](TODO.md) for remaining work.

## Project Vision

Apollo AI aims to provide an autonomous software engineering workflow where specialized AI agents collaborate to transform an idea into a production-ready software project.

Instead of relying on a single AI model, Apollo AI assigns responsibilities to dedicated agents such as Product Manager, Architect, Backend Engineer, Frontend Engineer, QA Engineer, Security Engineer, and DevOps Engineer. Each agent produces structured artifacts that are combined into a unified development workflow.

The long-term goal is to create a platform capable of planning, implementing, validating, securing, and deploying software projects with minimal human intervention while preserving transparency and developer control.

## Repository Layout

```text
apollo-ai/
  apps/
    api/      FastAPI backend service
    web/      Next.js frontend application
  docs/       Architecture and operating documentation
  infra/      Docker, compose, and deployment assets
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

## Features

### Current Features

- Multi-agent software engineering workflow
- Product requirement generation
- Software architecture planning
- Backend implementation planning
- Frontend implementation planning
- QA strategy generation
- JWT-based authentication
- PostgreSQL persistence
- Docker-based local development
- Operations dashboard
- FastAPI backend
- Next.js frontend

### Planned Features

- Security review agent
- DevOps automation agent
- Live execution logs
- REST API expansion
- Automated testing
- GitHub Actions CI/CD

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
