"""Model response model for storing AI model outputs."""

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
    Index,
    Integer,
    JSON,
    Text,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class ResponseStatus(enum.Enum):
    """Model response status enumeration."""

    PENDING = "pending"
    GENERATED = "generated"
    EVALUATED = "evaluated"


class ModelResponse(Base):
    """Model response stored for evaluation."""

    __tablename__ = "model_responses"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    test_case_id = Column(UUID(as_uuid=False), ForeignKey("test_cases.id"), nullable=False)
    model_id = Column(UUID(as_uuid=False), ForeignKey("models.id"), nullable=False)
    response_text = Column(Text, nullable=False)
    tokens_used = Column(Integer, nullable=True)
    cost_estimate = Column(Float, nullable=True)
    response_metadata = Column(JSON, nullable=True, default=dict)
    status = Column(
        SQLEnum(ResponseStatus), default=ResponseStatus.PENDING, nullable=False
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
    test_case = relationship("TestCase", back_populates="model_responses")
    model = relationship("Model", back_populates="model_responses")
    evaluations = relationship("EvaluationRun", back_populates="model_response")
    evaluation_scores = relationship(
        "EvaluationScore", back_populates="model_response"
    )
    annotations = relationship("Annotation", back_populates="model_response")
    hallucination_findings = relationship(
        "HallucinationFinding", back_populates="model_response"
    )

    __table_args__ = (
        Index("ix_model_responses_test_case_id", "test_case_id"),
        Index("ix_model_responses_model_id", "model_id"),
    )

    def __repr__(self):
        return f"<ModelResponse {self.response_text[:40]}>"
