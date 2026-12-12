"""Project model for evaluation projects."""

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


class ProjectStatus(enum.Enum):
    """Project status enumeration."""

    ACTIVE = "active"
    COMPLETED = "completed"
    ARCHIVED = "archived"
    CANCELLED = "cancelled"


class ProjectCategory(enum.Enum):
    """Project category enumeration."""

    GENERAL_LLM_EVALUATION = "General LLM Evaluation"
    CODING_EVALUATION = "Coding Evaluation"
    MATHEMATICAL_REASONING = "Mathematical Reasoning"
    QUESTION_ANSWERING = "Question Answering"
    SUMMARIZATION = "Summarization"
    TRANSLATION = "Translation"
    MULTILINGUAL_EVALUATION = "Multilingual Evaluation"
    INSTRUCTION_FOLLOWING = "Instruction Following"


class Project(Base):
    """Evaluation project model."""

    __tablename__ = "projects"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(
        SQLEnum(ProjectCategory),
        nullable=False,
        default=ProjectCategory.GENERAL_LLM_EVALUATION,
    )
    evaluation_objectives = Column(Text, nullable=True)
    owner_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=True)
    end_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(
        SQLEnum(ProjectStatus), default=ProjectStatus.ACTIVE, nullable=False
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
    owner = relationship("User", back_populates="projects")
    test_cases = relationship("TestCase", back_populates="project")
    evaluations = relationship("EvaluationRun", back_populates="project")
    annotations = relationship("Annotation", back_populates="project")

    def __repr__(self):
        return f"<Project {self.name} ({self.category})>"

    @property
    def is_active(self):
        return self.status == ProjectStatus.ACTIVE
