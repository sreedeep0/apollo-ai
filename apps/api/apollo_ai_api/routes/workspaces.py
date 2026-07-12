"""CRUD routes for workspace management.

All endpoints require JWT authentication.  Every operation is scoped to the
current authenticated user's own workspaces.
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from apollo_ai_api.db.session import get_db
from apollo_ai_api.dependencies import get_current_user
from apollo_ai_api.models import User, Workspace
from apollo_ai_api.schemas.workspace import WorkspaceCreate, WorkspaceRead, WorkspaceUpdate

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


# ── Helpers ────────────────────────────────────────────────────────────────────


def _get_owned_workspace(workspace_id: UUID, db: Session, user: User) -> Workspace:
    """Fetch a workspace and verify the current user owns it."""
    workspace = db.get(Workspace, workspace_id)
    if workspace is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    if workspace.owner_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    return workspace


# ── Endpoints ──────────────────────────────────────────────────────────────────


@router.get("", response_model=list[WorkspaceRead])
def list_workspaces(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Workspace]:
    """List every workspace owned by the authenticated user."""
    return list(db.scalars(select(Workspace).where(Workspace.owner_id == current_user.id)).all())


@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Workspace:
    """Create a new workspace owned by the authenticated user."""
    workspace = Workspace(name=payload.name, owner_id=current_user.id)
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace


@router.get("/{workspace_id}", response_model=WorkspaceRead)
def get_workspace(
    workspace_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Workspace:
    """Retrieve a single workspace by ID."""
    return _get_owned_workspace(workspace_id, db, current_user)


@router.put("/{workspace_id}", response_model=WorkspaceRead)
def update_workspace(
    workspace_id: UUID,
    payload: WorkspaceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Workspace:
    """Update the name of an existing workspace."""
    workspace = _get_owned_workspace(workspace_id, db, current_user)
    workspace.name = payload.name
    db.commit()
    db.refresh(workspace)
    return workspace


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_workspace(
    workspace_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    """Delete a workspace and all of its runs."""
    workspace = _get_owned_workspace(workspace_id, db, current_user)
    db.delete(workspace)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
