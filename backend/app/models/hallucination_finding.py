"""Hallucination finding model for structured factual verification."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class HallucinationType(enum.Enum):
    """Types of hallucinations that can be flagged."""

    UNSUPPORTED_CLAIM = "unsupported_claim"
    CONTRADICTED_CLAIM = "contradicted_claim"
    MISSING_CITATION = "missing_citation"
    UNVERIFIABLE_STATEMENT = "unverifiable_statement"
    INCORRECT_REFERENCE = "incorrect_reference"


class HallucinationFinding(Base):
    """Structured hallucination assessment finding."""

    __tablename__ = "hallucination_findings"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    model_response_id = Column(
        UUID(as_uuid=False), ForeignKey("model_responses.id"), nullable=False
    )
    annotation_id = Column(UUID(as_uuid=False), ForeignKey("annotations.id"), nullable=True)
    hallucination_type = Column(SQLEnum(HallucinationType), nullable=False)
    claim_text = Column(Text, nullable=False)
    evidence_text = Column(Text, nullable=True)
    reference_material = Column(Text, nullable=True)
    severity = Column(String(100), nullable=True)
    annotator_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    status = Column(String(50), nullable=False, default="flagged")
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    model_response = relationship(
        "ModelResponse", back_populates="hallucination_findings"
    )
    annotation = relationship("Annotation", back_populates="hallucination_findings")
    annotator = relationship("User", back_populates="hallucination_findings")

    def __repr__(self):
        return f"<HallucinationFinding {self.hallucination_type.value}>"
