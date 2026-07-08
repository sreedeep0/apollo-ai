# Apollo AI

Apollo AI is a production-oriented SaaS application for coordinating specialized AI software delivery agents across product, architecture, engineering, QA, security, and operations workflows.

## Status

The repository is being built milestone by milestone. See [TODO.md](TODO.md) for remaining work.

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
