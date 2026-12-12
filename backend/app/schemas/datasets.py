"""Pydantic schemas for Dataset and TestCase models."""

from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.dataset import DatasetStatus, ImportStatus, TestCaseStatus
from app.models.project import ProjectCategory


class TestCaseCreate(BaseModel):
    """Schema for creating a test case."""

    prompt: str
    expected_answer: Optional[str] = None
    reference_context: Optional[str] = None
    evaluation_category: Optional[ProjectCategory] = None
    difficulty_level: Optional[str] = Field("medium", max_length=50)
    extra_metadata: Optional[Dict[str, Any]] = None
    source_dataset: Optional[str] = Field(None, max_length=255)


class TestCaseResponse(BaseModel):
    """Schema for test case response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prompt: str
    expected_answer: Optional[str] = None
    reference_context: Optional[str] = None
    evaluation_category: Optional[ProjectCategory] = None
    difficulty_level: Optional[str] = None
    extra_metadata: Optional[Dict[str, Any]] = None
    source_dataset: Optional[str] = None
    status: TestCaseStatus
    created_at: datetime
    updated_at: datetime


class DatasetUploadResponse(BaseModel):
    """Schema for dataset upload response."""

    id: UUID
    name: str
    file_type: str
    status: DatasetStatus
    row_count: Optional[int] = None
    valid_records: Optional[int] = None
    invalid_records: Optional[int] = None
    created_at: Optional[datetime] = None
    imported_test_cases: int = 0


class DatasetResponse(BaseModel):
    """Schema for dataset response."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: Optional[str] = None
    file_path: str
    file_type: str
    status: DatasetStatus
    import_status: ImportStatus
    row_count: Optional[int] = None
    valid_records: Optional[int] = None
    invalid_records: Optional[int] = None
    error_details: Optional[str] = None
    owner_id: UUID
    created_at: datetime
    updated_at: datetime


class DatasetImportStatus(BaseModel):
    """Schema for dataset import status."""

    import_id: str
    status: ImportStatus
    progress: float = 0.0
    valid_records: int = 0
    invalid_records: int = 0
    error_message: Optional[str] = None
