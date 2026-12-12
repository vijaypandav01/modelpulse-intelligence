"""Audit log model for tracking important evaluation changes."""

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
)
from sqlalchemy.orm import relationship

from .base import Base


def uuid4():
    return str(uuid.uuid4())


class AuditAction(enum.Enum):
    """Audit action types."""

    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    EVALUATE = "evaluate"
    ANNOTATE = "annotate"
    EXPORT = "export"
    CONFIGURE = "configure"


class AuditLog(Base):
    """Audit log for tracking system changes."""

    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=False), primary_key=True, default=uuid4)
    user_id = Column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=False)
    action = Column(SQLEnum(AuditAction), nullable=False)
    target_type = Column(String(100), nullable=True)
    target_id = Column(UUID(as_uuid=False), nullable=True)
    details = Column(JSON, nullable=True, default=dict)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    user = relationship("User", back_populates="audit_logs")

    def __repr__(self):
        return f"<AuditLog {self.action} on {self.target_type} {self.target_id}>"
