"""Evaluation criterion model for configurable scoring rubrics."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    Enum as SQLEnum,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class CriterionType(enum.Enum):
    """Criterion type for scoring."""

    NUMERIC = "numeric"
    ORDINAL = "ordinal"
    BINARY = "binary"


class EvaluationCriterion(Base):
    """Evaluation criterion defining a scoring rubric."""

    __tablename__ = "evaluation_criteria"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    criterion_type = Column(
        SQLEnum(CriterionType), default=CriterionType.NUMERIC, nullable=False
    )
    min_score = Column(Integer, nullable=False, default=1)
    max_score = Column(Integer, nullable=False, default=10)
    weight = Column(Float, nullable=False, default=1.0)
    is_mandatory = Column(Boolean, default=True, nullable=False)
    guidelines = Column(Text, nullable=True)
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
    evaluation_scores = relationship("EvaluationScore", back_populates="criterion")

    def __repr__(self):
        return f"<EvaluationCriterion {self.name}>"

    @property
    def normalized_weight(self):
        return self.weight


class EvaluationScore(Base):
    """Individual score given by an evaluator for a criterion."""

    __tablename__ = "evaluation_scores"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    evaluation_run_id = Column(
        UUID(as_uuid=False), ForeignKey("evaluation_runs.id"), nullable=False
    )
    criterion_id = Column(
        UUID(as_uuid=False), ForeignKey("evaluation_criteria.id"), nullable=False
    )
    model_response_id = Column(
        UUID(as_uuid=False), ForeignKey("model_responses.id"), nullable=True
    )
    annotator_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    score = Column(Integer, nullable=False)
    feedback = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    criterion = relationship("EvaluationCriterion", back_populates="evaluation_scores")
    evaluation_run = relationship("EvaluationRun", back_populates="scores")
    model_response = relationship(
        "ModelResponse", back_populates="evaluation_scores"
    )
    annotator = relationship("User", back_populates="scores")

    __table_args__ = (
        UniqueConstraint(
            "evaluation_run_id",
            "criterion_id",
            "model_response_id",
            name="uq_evaluation_scores_unique_per_response",
        ),
    )

    def __repr__(self):
        return f"<EvaluationScore {self.score}>"
