from __future__ import annotations

import logging

from fastapi import APIRouter, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from apollo_ai_api.config import get_settings
from apollo_ai_api.db.session import SessionLocal
from apollo_ai_api.models import AgentRun, User, Workspace
from apollo_ai_api.routes import auth, health, runs, workspaces, ws
from apollo_ai_api.services.orchestrator import start_pipeline

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=settings.api_prefix)
    app.include_router(auth.router, prefix=settings.api_prefix)
    app.include_router(ws.router, prefix=settings.api_prefix)
    app.include_router(workspaces.router, prefix=settings.api_prefix)
    app.include_router(runs.router, prefix=settings.api_prefix)

    # ── Dev-only demo trigger ──────────────────────────────────────────────
    # Accessible without authentication so the dashboard can start a
    # demonstration run immediately.  Only registered in development mode.

    if settings.app_env == "development":

        demo_router = APIRouter(prefix="/runs", tags=["demo"])

        @demo_router.post("/mock", status_code=status.HTTP_202_ACCEPTED)
        async def trigger_demo_run() -> dict[str, str]:
            """Start a demo pipeline with an auto-created default workspace."""
            db = SessionLocal()
            try:
                workspace = db.query(Workspace).first()
                if workspace is None:
                    _ensure_demo_user(db)
                    workspace = Workspace(name="Default", owner_id=__import__("uuid").UUID(int=0))
                    db.add(workspace)
                    db.commit()
                    db.refresh(workspace)

                run = AgentRun(
                    workspace_id=workspace.id,
                    role="pipeline",
                    objective="Implement user authentication workflow",
                    status="queued",
                )
                db.add(run)
                db.commit()
                db.refresh(run)

                start_pipeline(run.id, workspace.id, run.objective)

                logger.info("Demo pipeline triggered — run %s", run.id)
                return {"status": "accepted", "run_id": str(run.id), "message": "Demo pipeline started"}
            finally:
                db.close()

        def _ensure_demo_user(db: Session) -> None:
            """Create a sentinel demo user if it doesn't already exist."""
            demo_id = __import__("uuid").UUID(int=0)
            existing = db.get(User, demo_id)
            if existing is None:
                user = User(
                    id=demo_id,
                    email="demo@apollo-ai.dev",
                    full_name="Demo User",
                    hashed_password="",
                )
                db.add(user)
                db.commit()

        app.include_router(demo_router, prefix=settings.api_prefix)

    return app


app = create_app()
