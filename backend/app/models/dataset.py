"""Dataset and test case models for ModelPulse Intelligence."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from .project import ProjectCategory
from .base import Base


def uuid4():
    return str(uuid.uuid4())


class DatasetStatus(enum.Enum):
    """Dataset status enumeration."""

    UPLOADING = "uploading"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


class ImportStatus(enum.Enum):
    """Import status enumeration."""

    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class TestCaseStatus(enum.Enum):
    """Test case status enumeration."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class Dataset(Base):
    """Dataset model for uploaded test case files."""

    __tablename__ = "datasets"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(10), nullable=False)  # "csv" or "json"
    status = Column(
        SQLEnum(DatasetStatus), default=DatasetStatus.UPLOADING, nullable=False
    )
    import_status = Column(
        SQLEnum(ImportStatus), default=ImportStatus.PENDING, nullable=False
    )
    row_count = Column(Integer, nullable=True, default=0)
    valid_records = Column(Integer, nullable=True, default=0)
    invalid_records = Column(Integer, nullable=True, default=0)
    error_details = Column(Text, nullable=True)
    owner_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    owner = relationship("User", back_populates="datasets")
    test_cases = relationship("TestCase", back_populates="dataset")

    def __repr__(self):
        return f"<Dataset {self.name}>"


class TestCase(Base):
    """Test case model representing a single evaluation instance."""

    __tablename__ = "test_cases"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id"), nullable=False)
    dataset_id = Column(UUID(as_uuid=False), ForeignKey("datasets.id"), nullable=True)
    prompt = Column(Text, nullable=False)
    expected_answer = Column(Text, nullable=True)
    reference_context = Column(Text, nullable=True)
    evaluation_category = Column(SQLEnum(ProjectCategory), nullable=True)
    difficulty_level = Column(String(100), nullable=True, default="medium")
    extra_metadata = Column("metadata", JSON, nullable=True, default=dict)
    source_dataset = Column(String(255), nullable=True)
    status = Column(
        SQLEnum(TestCaseStatus), default=TestCaseStatus.PENDING, nullable=False
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    project = relationship("Project", back_populates="test_cases")
    dataset = relationship("Dataset", back_populates="test_cases")
    model_responses = relationship("ModelResponse", back_populates="test_case")
    annotations = relationship("Annotation", back_populates="test_case")

    __table_args__ = (
        Index("ix_test_cases_project_id", "project_id"),
        Index("ix_test_cases_status", "status"),
    )

    def __repr__(self):
        return f"<TestCase {self.prompt[:40]}>"
