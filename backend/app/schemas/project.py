"""Pydantic schemas for Project model."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.project import ProjectCategory, ProjectStatus


class ProjectCreate(BaseModel):
    """Schema for creating a project."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    category: ProjectCategory = Field(ProjectCategory.GENERAL_LLM_EVALUATION)
    evaluation_objectives: Optional[str] = Field(None, max_length=4000)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class ProjectUpdate(BaseModel):
    """Schema for updating a project."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    category: Optional[ProjectCategory] = None
    evaluation_objectives: Optional[str] = Field(None, max_length=4000)
    status: Optional[ProjectStatus] = None


class ProjectResponse(BaseModel):
    """Schema for project response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    category: ProjectCategory
    evaluation_objectives: Optional[str] = None
    owner_id: UUID
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    status: ProjectStatus
    created_at: datetime
    updated_at: datetime


class ProjectSummary(BaseModel):
    """Schema for project summary in lists."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    category: ProjectCategory
    status: ProjectStatus
    owner_id: UUID
    created_at: Optional[datetime] = None
    test_case_count: int = 0
    evaluation_count: int = 0
