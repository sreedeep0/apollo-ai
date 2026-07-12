"""REST routes for agent run lifecycle.

Endpoints are split across two URL namespaces for clarity:

- ``/workspaces/{workspace_id}/runs`` — collection operations scoped to a
  workspace (create, list).
- ``/runs/{run_id}`` — single-run operations (get detail, get logs).

All endpoints require JWT authentication.
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from apollo_ai_api.db.session import get_db
from apollo_ai_api.dependencies import get_current_user
from apollo_ai_api.models import AgentLog, AgentRun, User, Workspace
from apollo_ai_api.schemas.run import LogRead, RunCreate, RunRead
from apollo_ai_api.services.orchestrator import start_pipeline

router = APIRouter(tags=["runs"])


# ── Helpers ────────────────────────────────────────────────────────────────────


def _get_workspace_or_404(workspace_id: UUID, db: Session, user: User) -> Workspace:
    """Fetch a workspace and verify the current user owns it."""
    workspace = db.get(Workspace, workspace_id)
    if workspace is None or workspace.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    return workspace


def _get_run_or_404(run_id: UUID, db: Session, user: User) -> AgentRun:
    """Fetch a run and verify the caller owns its workspace."""
    run = db.get(AgentRun, run_id)
    if run is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    _get_workspace_or_404(run.workspace_id, db, user)  # ownership check
    return run


# ── Collection endpoints (scoped to workspace) ─────────────────────────────────


@router.get("/workspaces/{workspace_id}/runs", response_model=list[RunRead])
def list_runs(
    workspace_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[AgentRun]:
    """List all runs in a workspace, most recent first."""
    _get_workspace_or_404(workspace_id, db, current_user)
    return list(
        db.scalars(
            select(AgentRun)
            .where(AgentRun.workspace_id == workspace_id)
            .order_by(AgentRun.created_at.desc())
        ).all()
    )


@router.post(
    "/workspaces/{workspace_id}/runs",
    response_model=RunRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_run(
    workspace_id: UUID,
    payload: RunCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AgentRun:
    """Queue a new pipeline run under the given workspace.

    The pipeline executes all seven agents in the background as soon as the
    response is returned.  Logs are streamed over WebSocket and persisted to
    the database for later retrieval.
    """
    _get_workspace_or_404(workspace_id, db, current_user)

    run = AgentRun(
        workspace_id=workspace_id,
        role="pipeline",
        objective=payload.objective,
        status="queued",
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    start_pipeline(run.id, workspace_id, payload.objective)

    return run


# ── Single-run endpoints ───────────────────────────────────────────────────────


@router.get("/runs/{run_id}", response_model=RunRead)
def get_run(
    run_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AgentRun:
    """Retrieve a single run by ID."""
    return _get_run_or_404(run_id, db, current_user)


@router.get("/runs/{run_id}/logs", response_model=list[LogRead])
def get_run_logs(
    run_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[AgentLog]:
    """Retrieve all persisted log entries for a run, in chronological order."""
    _get_run_or_404(run_id, db, current_user)
    return list(
        db.scalars(
            select(AgentLog)
            .where(AgentLog.run_id == run_id)
            .order_by(AgentLog.created_at)
        ).all()
    )
