"""Database session and engine management for ModelPulse Intelligence."""

from typing import Generator
from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
import logging
import os

from app.core.config import DATABASE_URL, POSTGRES_DSN

# Determine if we're using PostgreSQL or SQLite
IS_POSTGRES = DATABASE_URL.startswith("postgresql+")

# Create engine based on database type
if IS_POSTGRES:
    engine = create_engine(
        DATABASE_URL,
        poolclass=QueuePool,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        echo=False,
    )
else:
    # SQLite for development
    engine = create_engine(
        DATABASE_URL,
        echo=False,
        future=True,
    )


# Create session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


def get_db() -> Generator[Session, None, None]:
    """Get database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def on_connect(dbapi_connection, connection_record):
    """Connection event handler."""
    pass


def create_allTables():
    """Create all database tables."""
    from app.models.base import Base
    Base.metadata.create_all(bind=engine)


def drop_all_tables():
    """Drop all database tables."""
    from app.models.base import Base
    Base.metadata.drop_all(bind=engine)