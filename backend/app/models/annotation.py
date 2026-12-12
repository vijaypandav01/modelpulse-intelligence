"""Annotation model for human evaluation workspace."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Column,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    JSON,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class AnnotationStatus(enum.Enum):
    """Annotation status enumeration."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    REJECTED = "rejected"


class AnnotationType(enum.Enum):
    """Annotation type enumeration."""

    FULL = "full"
    DRAFT = "draft"
    QUICK = "quick"


class Annotation(Base):
    """Human annotation model for evaluation workspace."""

    __tablename__ = "annotations"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    evaluation_run_id = Column(
        UUID(as_uuid=False), ForeignKey("evaluation_runs.id"), nullable=True
    )
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id"), nullable=False)
    test_case_id = Column(UUID(as_uuid=False), ForeignKey("test_cases.id"), nullable=False)
    annotator_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    model_response_id = Column(
        UUID(as_uuid=False), ForeignKey("model_responses.id"), nullable=True
    )
    status = Column(
        SQLEnum(AnnotationStatus), default=AnnotationStatus.PENDING, nullable=False
    )
    annotation_type = Column(
        SQLEnum(AnnotationType), default=AnnotationType.FULL, nullable=False
    )
    overall_score = Column(Float, nullable=True)
    comments = Column(Text, nullable=True)
    hallucination_flags = Column(JSON, nullable=True, default=dict)
    annotated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    evaluation_run = relationship("EvaluationRun", back_populates="annotations")
    project = relationship("Project", back_populates="annotations")
    test_case = relationship("TestCase", back_populates="annotations")
    annotator = relationship("User", back_populates="annotations")
    model_response = relationship("ModelResponse", back_populates="annotations")
    hallucination_findings = relationship(
        "HallucinationFinding", back_populates="annotation"
    )

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "test_case_id",
            "annotator_id",
            name="uq_annotations_unique_per_assignment",
        ),
    )

    def __repr__(self):
        return f"<Annotation {self.id} status={self.status}>"

    @property
    def is_submitted(self):
        return self.status == AnnotationStatus.SUBMITTED

    @property
    def is_approved(self):
        return self.status == AnnotationStatus.APPROVED

    @property
    def is_rejected(self):
        return self.status == AnnotationStatus.REJECTED

    @property
    def is_in_progress(self):
        return self.status == AnnotationStatus.IN_PROGRESS
