"""Pydantic schemas for Model model."""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.model import ModelCategory, ModelStatus


class ModelCreate(BaseModel):
    """Schema for creating/registering a model."""

    name: str = Field(..., min_length=1, max_length=255)
    provider: str = Field(..., min_length=1)
    model_identifier: str = Field(..., min_length=1)
    version: Optional[str] = Field(None, max_length=100)
    category: ModelCategory = Field(ModelCategory.CUSTOM)
    description: Optional[str] = Field(None, max_length=1000)
    configuration_metadata: Optional[Dict[str, Any]] = None


class ModelUpdate(BaseModel):
    """Schema for updating a model."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    category: Optional[ModelCategory] = None
    status: Optional[ModelStatus] = None
    configuration_metadata: Optional[Dict[str, Any]] = None


class ModelResponse(BaseModel):
    """Schema for model response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    provider: str
    model_identifier: str
    version: Optional[str] = None
    category: ModelCategory
    status: ModelStatus
    description: Optional[str] = None
    configuration_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime


class ModelSummary(BaseModel):
    """Schema for model summary in lists."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    provider: str
    model_identifier: str
    category: ModelCategory
    status: ModelStatus
