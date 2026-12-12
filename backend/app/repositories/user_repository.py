"""User repository for database operations."""

from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete
from ..models.user import User, UserRole


class UserRepository:
    """Repository for User model operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, email: str, full_name: str, password_hash: str, role: UserRole = UserRole.VIEWER) -> User:
        """Create a new user."""
        import uuid
        user = User(
            id=str(uuid.uuid4()),
            email=email,
            full_name=full_name,
            hashed_password=password_hash,
            role=role,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        stmt = select(User).where(User.email == email)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        stmt = select(User).where(User.id == user_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def update_role(self, user_id: str, role: UserRole) -> Optional[User]:
        """Update user role."""
        user = self.get_by_id(user_id)
        if user:
            user.role = role
            self.db.commit()
            self.db.refresh(user)
        return user
    
    def activate(self, user_id: str) -> Optional[User]:
        """Activate user account."""
        user = self.get_by_id(user_id)
        if user:
            user.is_active = True
            self.db.commit()
            self.db.refresh(user)
        return user
    
    def deactivate(self, user_id: str) -> Optional[User]:
        """Deactivate user account."""
        user = self.get_by_id(user_id)
        if user:
            user.is_active = False
            self.db.commit()
            self.db.refresh(user)
        return user