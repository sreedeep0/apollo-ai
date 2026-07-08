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

Start the frontend locally:

```bash
npm run dev:web
```
