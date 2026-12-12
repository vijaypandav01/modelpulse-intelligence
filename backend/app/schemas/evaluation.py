"""Pydantic schemas for Evaluation models."""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.evaluation_criterion import CriterionType
from app.models.evaluation_run import EvaluationRunStatus


class EvaluationCriterionCreate(BaseModel):
    """Schema for creating an evaluation criterion."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    criterion_type: CriterionType = Field(CriterionType.NUMERIC)
    min_score: int = Field(1, ge=0, le=10)
    max_score: int = Field(10, ge=1, le=10)
    weight: float = Field(1.0, ge=0.0, le=10.0)
    is_mandatory: bool = True
    guidelines: Optional[str] = Field(None, max_length=2000)


class EvaluationCriterionUpdate(BaseModel):
    """Schema for updating an evaluation criterion."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    criterion_type: Optional[CriterionType] = None
    min_score: Optional[int] = Field(None, ge=0, le=10)
    max_score: Optional[int] = Field(None, ge=1, le=10)
    weight: Optional[float] = Field(None, ge=0.0, le=10.0)
    is_mandatory: Optional[bool] = None
    guidelines: Optional[str] = Field(None, max_length=2000)


class EvaluationCriterionResponse(BaseModel):
    """Schema for criterion response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    criterion_type: CriterionType
    min_score: int
    max_score: int
    weight: float
    is_mandatory: bool
    guidelines: Optional[str] = None
    created_at: datetime


class EvaluationScoreCreate(BaseModel):
    """Schema for creating an evaluation score."""

    criterion_id: UUID
    score: int = Field(..., ge=0, le=10)
    feedback: Optional[str] = Field(None, max_length=2000)


class EvaluationScoreResponse(BaseModel):
    """Schema for evaluation score response."""

    id: UUID
    criterion_id: UUID
    criterion_name: str
    score: int
    feedback: Optional[str] = None
    annotator_name: Optional[str] = None
    created_at: Optional[datetime] = None


class EvaluationRunCreate(BaseModel):
    """Schema for creating an evaluation run."""

    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    project_id: Optional[UUID] = None
    model_response_id: Optional[UUID] = None
    annotator_id: Optional[UUID] = None


class EvaluationRunResponse(BaseModel):
    """Schema for evaluation run response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: Optional[UUID] = None
    name: str
    description: Optional[str] = None
    status: EvaluationRunStatus
    overall_weighted_score: Optional[float] = None
    total_criteria_evaluated: int = 0
    total_scores: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime


class EvaluationSummary(BaseModel):
    """Schema for evaluation summary."""

    evaluation_run_id: UUID
    model_response_id: Optional[UUID] = None
    weighted_score: float
    per_criterion: Dict[str, Any]
    total_criteria: int
    annotator_id: Optional[UUID] = None
