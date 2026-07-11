"""Pydantic schemas for workspace CRUD."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class WorkspaceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=160, examples=["My Project"])


class WorkspaceUpdate(BaseModel):
    name: str = Field(min_length=1, max_length=160, examples=["Renamed Project"])


class WorkspaceRead(BaseModel):
    id: UUID
    name: str
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
