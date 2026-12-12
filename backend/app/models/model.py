"""Model management models for ModelPulse Intelligence."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class ModelCategory(enum.Enum):
    """Model category enumeration."""

    GPT_FAMILY = "GPT-family"
    CLAUDE_FAMILY = "Claude-family"
    GEMINI_FAMILY = "Gemini-family"
    LLAMA_FAMILY = "Llama-family"
    CUSTOM = "Custom"


class ModelStatus(enum.Enum):
    """Model status enumeration."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


class Model(Base):
    """Registered AI model."""

    __tablename__ = "models"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    provider = Column(String(255), nullable=False)
    model_identifier = Column(String(255), nullable=False)
    version = Column(String(100), nullable=True)
    category = Column(
        SQLEnum(ModelCategory), nullable=False, default=ModelCategory.CUSTOM
    )
    description = Column(Text, nullable=True)
    configuration_metadata = Column(JSON, nullable=True, default=dict)
    status = Column(
        SQLEnum(ModelStatus), default=ModelStatus.ACTIVE, nullable=False
    )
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
    owner = relationship("User", back_populates="models")
    model_responses = relationship("ModelResponse", back_populates="model")

    def __repr__(self):
        return f"<Model {self.name} ({self.provider})>"
