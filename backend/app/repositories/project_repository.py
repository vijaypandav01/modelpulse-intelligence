"""Project repository for database operations."""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, update, delete, func
from ..models.project import Project, ProjectStatus, ProjectCategory
from ..models.user import User


class ProjectRepository:
    """Repository for Project model operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(
        self,
        name: str,
        description: str,
        category: ProjectCategory,
        owner_id: str,
        start_date=None,
        end_date=None,
        status: ProjectStatus = ProjectStatus.ACTIVE,
    ) -> Project:
        """Create a new project."""
        
        from uuid import uuid4
        project = Project(
            id=str(uuid4()),
            name=name,
            description=description,
            category=category,
            owner_id=owner_id,
            start_date=start_date,
            end_date=end_date,
            status=status,
        )
        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)
        return project
    
    def get_by_id(self, project_id: str) -> Optional[Project]:
        """Get project by ID."""
        stmt = select(Project).where(Project.id == project_id)
        result = self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    def get_by_owner(self, owner_id: str) -> list[Project]:
        """Get all projects owned by a user."""
        stmt = select(Project).where(Project.owner_id == owner_id)
        result = self.db.execute(stmt)
        return list(result.scalars().all())
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        category: ProjectCategory = None,
        status: ProjectStatus = None,
    ) -> tuple[list[Project], int]:
        """Get all projects with pagination and filtering."""
        stmt = select(Project)
        
        if category is not None:
            stmt = stmt.where(Project.category == category)
        if status is not None:
            stmt = stmt.where(Project.status == status)
        
        # Count total
        count_stmt = select(func.count()).select_from(Project)
        if category is not None:
            count_stmt = count_stmt.where(Project.category == category)
        if status is not None:
            count_stmt = count_stmt.where(Project.status == status)
        
        total = self.db.execute(count_stmt).scalar()
        
        # Paginate
        stmt = stmt.offset(skip).limit(limit)
        result = self.db.execute(stmt)
        projects = list(result.scalars().all())
        
        return projects, total
    
    def update(
        self,
        project_id: str,
        name: str = None,
        description: str = None,
        category: ProjectCategory = None,
        status: ProjectStatus = None,
    ) -> Optional[Project]:
        """Update a project."""
        project = self.get_by_id(project_id)
        if project:
            if name is not None:
                project.name = name
            if description is not None:
                project.description = description
            if category is not None:
                project.category = category
            if status is not None:
                project.status = status
            self.db.commit()
            self.db.refresh(project)
        return project
    
    def delete(self, project_id: str) -> bool:
        """Delete a project."""
        project = self.get_by_id(project_id)
        if project:
            self.db.delete(project)
            self.db.commit()
            return True
        return False