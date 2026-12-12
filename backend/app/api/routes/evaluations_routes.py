"""Evaluation routes for ModelPulse Intelligence API."""

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.api.dependencies import check_annotator_or_admin
from app.models.evaluation_criterion import EvaluationCriterion, EvaluationScore
from app.models.evaluation_run import EvaluationRun, EvaluationRunStatus
from app.models.model_response import ModelResponse
from app.models.project import Project
from app.models.user import User
from app.schemas.evaluation import (
    EvaluationCriterionCreate,
    EvaluationCriterionResponse,
    EvaluationCriterionUpdate,
    EvaluationRunCreate,
    EvaluationRunResponse,
    EvaluationScoreCreate,
    EvaluationScoreResponse,
)
from app.services.evaluation_service import (
    calculate_weighted_score,
    validate_score,
)

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


@router.post(
    "/criteria",
    response_model=EvaluationCriterionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_criterion(
    criterion_data: EvaluationCriterionCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> EvaluationCriterion:
    """Create a new evaluation criterion."""
    criterion = EvaluationCriterion(
        name=criterion_data.name,
        description=criterion_data.description,
        criterion_type=criterion_data.criterion_type,
        min_score=criterion_data.min_score,
        max_score=criterion_data.max_score,
        weight=criterion_data.weight,
        is_mandatory=criterion_data.is_mandatory,
        guidelines=criterion_data.guidelines,
    )
    db.add(criterion)
    db.commit()
    db.refresh(criterion)
    return criterion


@router.get(
    "/criteria",
    response_model=List[EvaluationCriterionResponse],
)
def list_criteria(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[EvaluationCriterion]:
    """List all evaluation criteria."""
    return list(
        db.execute(select(EvaluationCriterion).order_by(EvaluationCriterion.created_at)).scalars().all()
    )


@router.get(
    "/criteria/{criterion_id}",
    response_model=EvaluationCriterionResponse,
)
def get_criterion(
    criterion_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvaluationCriterion:
    criterion = db.execute(
        select(EvaluationCriterion).where(EvaluationCriterion.id == criterion_id)
    ).scalar_one_or_none()
    if criterion is None:
        raise HTTPException(status_code=404, detail="Criterion not found")
    return criterion


@router.patch(
    "/criteria/{criterion_id}",
    response_model=EvaluationCriterionResponse,
)
def update_criterion(
    criterion_id: str,
    criterion_data: EvaluationCriterionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvaluationCriterion:
    criterion = db.execute(
        select(EvaluationCriterion).where(EvaluationCriterion.id == criterion_id)
    ).scalar_one_or_none()
    if criterion is None:
        raise HTTPException(status_code=404, detail="Criterion not found")
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Admin access required")

    for field, value in criterion_data.model_dump(exclude_unset=True).items():
        setattr(criterion, field, value)
    db.commit()
    db.refresh(criterion)
    return criterion


@router.post(
    "/",
    response_model=EvaluationRunResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_evaluation_run(
    eval_data: EvaluationRunCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> EvaluationRun:
    """Create a new evaluation run."""
    if eval_data.project_id is None:
        raise HTTPException(status_code=400, detail="project_id is required")

    project = db.execute(
        select(Project).where(Project.id == str(eval_data.project_id))
    ).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    if eval_data.model_response_id is not None:
        response = db.execute(
            select(ModelResponse).where(
                ModelResponse.id == str(eval_data.model_response_id)
            )
        ).scalar_one_or_none()
        if response is None:
            raise HTTPException(status_code=404, detail="Model response not found")

    run = EvaluationRun(
        project_id=str(eval_data.project_id),
        name=eval_data.name,
        description=eval_data.description,
        model_response_id=str(eval_data.model_response_id)
        if eval_data.model_response_id
        else None,
        annotator_id=str(eval_data.annotator_id)
        if eval_data.annotator_id
        else current_user.id,
        status=EvaluationRunStatus.PENDING,
        started_at=datetime.now(timezone.utc),
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return run


@router.get("/", response_model=List[EvaluationRunResponse])
def list_evaluation_runs(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[EvaluationRun]:
    """List evaluation runs, optionally filtered by project."""
    stmt = select(EvaluationRun).order_by(EvaluationRun.created_at.desc())
    if project_id:
        stmt = stmt.where(EvaluationRun.project_id == project_id)
    return list(db.execute(stmt).scalars().all())


@router.post(
    "/{run_id}/score",
    response_model=EvaluationScoreResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_evaluation_scores(
    run_id: str,
    scores: List[EvaluationScoreCreate],
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> EvaluationScoreResponse:
    """Add evaluation scores for a run."""
    run = db.execute(
        select(EvaluationRun).where(EvaluationRun.id == run_id)
    ).scalar_one_or_none()
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")

    if not scores:
        raise HTTPException(status_code=400, detail="At least one score is required")

    saved: List[EvaluationScore] = []
    for score_create in scores:
        criterion = db.execute(
            select(EvaluationCriterion).where(
                EvaluationCriterion.id == str(score_create.criterion_id)
            )
        ).scalar_one_or_none()
        if criterion is None:
            raise HTTPException(
                status_code=400,
                detail=f"Criterion {score_create.criterion_id} not found",
            )
        if not validate_score(
            score_create.score, criterion.min_score, criterion.max_score
        ):
            raise HTTPException(
                status_code=400,
                detail=f"Score outside range [{criterion.min_score}-{criterion.max_score}]",
            )

        existing = db.execute(
            select(EvaluationScore).where(
                EvaluationScore.evaluation_run_id == run_id,
                EvaluationScore.criterion_id == str(score_create.criterion_id),
                EvaluationScore.model_response_id == run.model_response_id,
            )
        ).scalar_one_or_none()
        if existing is not None:
            raise HTTPException(
                status_code=400,
                detail=f"Score already exists for criterion {criterion.name}",
            )

        score = EvaluationScore(
            evaluation_run_id=run_id,
            criterion_id=str(score_create.criterion_id),
            model_response_id=run.model_response_id,
            annotator_id=current_user.id,
            score=score_create.score,
            feedback=score_create.feedback,
        )
        db.add(score)
        saved.append(score)

    db.commit()

    all_scores = list(
        db.execute(
            select(EvaluationScore).where(EvaluationScore.evaluation_run_id == run_id)
        ).scalars().all()
    )
    weighted_score, _ = calculate_weighted_score(all_scores)
    run.overall_weighted_score = weighted_score
    run.total_criteria_evaluated = len(all_scores)
    run.total_scores = (run.total_scores or 0) + len(saved)
    run.status = EvaluationRunStatus.COMPLETED
    run.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(run)

    first = saved[0]
    return EvaluationScoreResponse(
        id=first.id,
        criterion_id=first.criterion_id,
        criterion_name=first.criterion.name,
        score=first.score,
        feedback=first.feedback,
        annotator_name=current_user.full_name,
        created_at=first.created_at,
    )


@router.get("/{run_id}", response_model=EvaluationRunResponse)
def get_evaluation_run(
    run_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvaluationRun:
    run = db.execute(
        select(EvaluationRun).where(EvaluationRun.id == run_id)
    ).scalar_one_or_none()
    if run is None:
        raise HTTPException(status_code=404, detail="Evaluation run not found")
    return run
