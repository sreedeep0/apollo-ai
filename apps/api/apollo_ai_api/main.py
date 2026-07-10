from __future__ import annotations

import asyncio
import logging

from fastapi import APIRouter, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware

from apollo_ai_api.config import get_settings
from apollo_ai_api.routes import auth, health, ws
from apollo_ai_api.services.log_stream import create_mock_execution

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

    # ── Mock execution trigger (dev-only; replace with real orchestration) ──

    mock_router = APIRouter(prefix="/runs", tags=["runs"])

    @mock_router.post("/mock", status_code=status.HTTP_202_ACCEPTED)
    async def trigger_mock_run() -> dict[str, str]:
        """Start a mock agent pipeline for demo / development.

        Accessible without authentication so the dashboard can start a
        demonstration run immediately.  Gate behind auth guards when real
        orchestration endpoints replace this route.
        """
        asyncio.ensure_future(create_mock_execution())
        logger.info("Mock execution triggered")
        return {"status": "accepted", "message": "Mock execution started"}

    app.include_router(mock_router, prefix=settings.api_prefix)

    return app


app = create_app()
