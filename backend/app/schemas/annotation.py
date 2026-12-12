"""Pydantic schemas for ModelResponse, Annotation and HallucinationFinding."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.annotation import AnnotationStatus
from app.models.hallucination_finding import HallucinationType
from app.models.model_response import ResponseStatus


class ModelResponseCreate(BaseModel):
    """Create a model response for a test case."""

    test_case_id: UUID
    model_id: UUID
    response_text: str = Field(..., min_length=1)
    tokens_used: Optional[int] = Field(None, ge=0)
    cost_estimate: Optional[float] = Field(None, ge=0)


class ModelResponseOut(BaseModel):
    """Model response with joined display fields."""

    id: UUID
    test_case_id: UUID
    model_id: UUID
    model_name: str
    project_id: Optional[UUID] = None
    prompt: str
    response_text: str
    tokens_used: Optional[int] = None
    cost_estimate: Optional[float] = None
    status: ResponseStatus
    created_at: datetime


class AnnotationCreate(BaseModel):
    """Create or update a human annotation."""

    project_id: UUID
    test_case_id: UUID
    model_response_id: Optional[UUID] = None
    overall_score: float = Field(..., ge=0, le=10)
    comments: Optional[str] = Field(None, max_length=4000)
    status: AnnotationStatus = AnnotationStatus.SUBMITTED


class AnnotationOut(BaseModel):
    """Annotation response."""

    id: UUID
    project_id: UUID
    test_case_id: UUID
    annotator_id: UUID
    annotator_name: str
    model_response_id: Optional[UUID] = None
    status: AnnotationStatus
    overall_score: Optional[float] = None
    comments: Optional[str] = None
    annotated_at: datetime


class HallucinationCreate(BaseModel):
    """Create a hallucination finding attached to an annotation."""

    hallucination_type: HallucinationType
    claim_text: str = Field(..., min_length=1)
    evidence_text: Optional[str] = Field(None, max_length=4000)
    severity: str = Field("medium", max_length=50)


class HallucinationOut(BaseModel):
    """Hallucination finding response."""

    id: UUID
    annotation_id: Optional[UUID] = None
    model_response_id: UUID
    hallucination_type: HallucinationType
    claim_text: str
    evidence_text: Optional[str] = None
    severity: Optional[str] = None
    status: str
    created_at: datetime
