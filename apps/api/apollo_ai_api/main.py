from __future__ import annotations

import logging

from fastapi import APIRouter, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

from apollo_ai_api.config import get_settings
from apollo_ai_api.db.session import SessionLocal
from apollo_ai_api.models import AgentRun, Workspace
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
    # demonstration run immediately.  Gate behind auth guards when the
    # frontend adds authentication support.

    demo_router = APIRouter(prefix="/runs", tags=["demo"])

    @demo_router.post("/mock", status_code=status.HTTP_202_ACCEPTED)
    async def trigger_demo_run() -> dict[str, str]:
        """Start a demo pipeline with an auto-created default workspace.

        This is a development convenience — it mirrors what the production
        ``POST /workspaces/{id}/runs`` endpoint does, but without requiring
        authentication.
        """
        db = SessionLocal()
        try:
            # Re-use the first workspace or create one for demo purposes.
            workspace = db.query(Workspace).first()
            if workspace is None:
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

    app.include_router(demo_router, prefix=settings.api_prefix)

    return app


app = create_app()
