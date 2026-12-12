"""Evaluation run model for tracking evaluation sessions."""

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
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class EvaluationRunStatus(enum.Enum):
    """Evaluation run status enumeration."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class EvaluationRun(Base):
    """Evaluation run tracking overall evaluation session."""

    __tablename__ = "evaluation_runs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    project_id = Column(UUID(as_uuid=False), ForeignKey("projects.id"), nullable=False)
    model_response_id = Column(
        UUID(as_uuid=False), ForeignKey("model_responses.id"), nullable=True
    )
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    status = Column(
        SQLEnum(EvaluationRunStatus),
        default=EvaluationRunStatus.PENDING,
        nullable=False,
    )
    overall_weighted_score = Column(Float, nullable=True)
    total_criteria_evaluated = Column(Integer, nullable=True, default=0)
    total_scores = Column(Integer, nullable=True, default=0)
    annotator_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    config_metadata = Column(JSON, nullable=True, default=dict)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    project = relationship("Project", back_populates="evaluations")
    model_response = relationship("ModelResponse", back_populates="evaluations")
    scores = relationship("EvaluationScore", back_populates="evaluation_run")
    annotations = relationship("Annotation", back_populates="evaluation_run")

    def __repr__(self):
        return f"<EvaluationRun {self.name}>"

    @property
    def is_completed(self):
        return self.status == EvaluationRunStatus.COMPLETED

    @property
    def is_in_progress(self):
        return self.status == EvaluationRunStatus.IN_PROGRESS
