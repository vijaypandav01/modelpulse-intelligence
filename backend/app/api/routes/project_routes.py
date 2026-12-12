"""Project routes for ModelPulse Intelligence API."""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List, Optional

from app.api.dependencies import check_annotator_or_admin
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.project import Project, ProjectStatus, ProjectCategory
from app.models.dataset import TestCase
from app.schemas.datasets import TestCaseResponse
from app.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ProjectSummary,
)
from app.repositories.project_repository import ProjectRepository


router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get(
    "/",
    response_model=List[ProjectSummary],
    summary="List all projects",
)
def list_projects(
    skip: int = 0,
    limit: int = 100,
    category: ProjectCategory = None,
    status: ProjectStatus = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Project]:
    """List all projects with optional filtering."""
    repo = ProjectRepository(db)
    projects, total = repo.get_all(
        skip=skip,
        limit=limit,
        category=category,
        status=status,
    )
    return projects


@router.post(
    "/",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new project",
)
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> Project:
    """Create a new evaluation project."""
    repo = ProjectRepository(db)
    project = repo.create(
        name=project_data.name,
        description=project_data.description,
        category=project_data.category,
        owner_id=current_user.id,
        start_date=project_data.start_date,
        end_date=project_data.end_date,
    )
    return project


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Get project by ID",
)
def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    """Get project by ID."""
    repo = ProjectRepository(db)
    project = repo.get_by_id(project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    # Any authenticated user can read project details.
    return project


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    summary="Update a project",
)
def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Project:
    """Update a project."""
    repo = ProjectRepository(db)
    project = repo.get_by_id(project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check permissions
    if project.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to update this project",
        )
    
    project = repo.update(
        project_id=project_id,
        name=project_data.name,
        description=project_data.description,
        category=project_data.category,
        status=project_data.status,
    )
    return project


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a project",
)
def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a project."""
    repo = ProjectRepository(db)
    project = repo.get_by_id(project_id)
    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )
    
    # Check permissions - only owner or admin can delete
    if project.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to delete this project",
        )
    
    # Check if project has associated data
    from app.models.dataset import TestCase
    count = db.execute(
        select(TestCase).where(TestCase.project_id == project_id)
    ).scalar()
    if count is not None and count > 0:
        # Warning but allow delete - could soft-delete instead
        pass
    
    repo.delete(project_id)


@router.get(
    "/{project_id}/test-cases",
    response_model=List[TestCaseResponse],
    summary="List test cases for a project",
)
def list_project_test_cases(
    project_id: str,
    dataset_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[TestCase]:
    """List the prompts/test cases that belong to a project."""
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    stmt = select(TestCase).where(TestCase.project_id == project_id)
    if dataset_id:
        stmt = stmt.where(TestCase.dataset_id == dataset_id)
    stmt = stmt.order_by(TestCase.created_at)
    return list(db.execute(stmt).scalars().all())