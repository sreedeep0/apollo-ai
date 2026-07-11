"""Pydantic schemas for agent run management."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class RunCreate(BaseModel):
    objective: str = Field(
        min_length=1,
        max_length=5000,
        examples=["Implement user authentication workflow"],
    )


class RunRead(BaseModel):
    id: UUID
    workspace_id: UUID
    role: str
    objective: str
    status: str
    result: dict | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LogRead(BaseModel):
    id: UUID
    run_id: UUID
    level: str
    message: str
    payload: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
