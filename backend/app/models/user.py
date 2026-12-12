"""Database models for ModelPulse Intelligence."""

import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    UUID,
    Boolean,
    Column,
    DateTime,
    Enum as SQLEnum,
    String,
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class UserRole(enum.Enum):
    """User roles for permission system."""

    ADMIN = "admin"
    ANNOTATOR = "annotator"
    VIEWER = "viewer"


class User(Base):
    """User model with authentication and role-based access."""

    __tablename__ = "users"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255))
    hashed_password = Column(String(255), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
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
    projects = relationship("Project", back_populates="owner")
    datasets = relationship("Dataset", back_populates="owner")
    models = relationship("Model", back_populates="owner")
    annotations = relationship("Annotation", back_populates="annotator")
    scores = relationship("EvaluationScore", back_populates="annotator")
    hallucination_findings = relationship(
        "HallucinationFinding", back_populates="annotator"
    )
    audit_logs = relationship("AuditLog", back_populates="user")

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"

    @property
    def is_admin(self):
        return self.role == UserRole.ADMIN

    @property
    def is_annotator(self):
        return self.role == UserRole.ANNOTATOR

    @property
    def is_viewer(self):
        return self.role == UserRole.VIEWER
