"""API dependencies for FastAPI endpoints."""

from typing import Optional

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.security import get_current_user as _get_current_user
from ..models.user import User


async def get_current_user(
    user: User = Depends(_get_current_user),
) -> User:
    """Get current authenticated user from JWT token."""
    return user


async def get_optional_user(
    user: Optional[User] = Depends(get_current_user),
) -> Optional[User]:
    """Get current user if token provided, otherwise None."""
    return user


async def check_admin_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency to ensure current user has admin role."""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


async def check_annotator_or_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    """Dependency to ensure current user is annotator or admin."""
    if not (current_user.is_annotator or current_user.is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Annotator or admin access required",
        )
    return current_user
