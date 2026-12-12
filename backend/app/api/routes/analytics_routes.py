"""Analytics routes for ModelPulse Intelligence API."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.annotation import Annotation
from app.models.dataset import TestCase
from app.models.evaluation_criterion import EvaluationScore
from app.models.evaluation_run import EvaluationRun
from app.models.hallucination_finding import HallucinationFinding
from app.models.model import Model
from app.models.model_response import ModelResponse
from app.models.project import Project
from app.models.user import User, UserRole

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/overview")
def get_overview_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get overall platform analytics."""
    proj_count = db.execute(select(func.count()).select_from(Project)).scalar() or 0
    user_count = db.execute(select(func.count()).select_from(User)).scalar() or 0
    model_count = db.execute(select(func.count()).select_from(Model)).scalar() or 0
    run_count = db.execute(select(func.count()).select_from(EvaluationRun)).scalar() or 0
    eval_count = db.execute(select(func.count(EvaluationScore.id))).scalar() or 0

    seven_days_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent_runs = (
        db.execute(
            select(func.count())
            .select_from(EvaluationRun)
            .where(EvaluationRun.created_at >= seven_days_ago)
        ).scalar()
        or 0
    )

    annotator_count = (
        db.execute(
            select(func.count())
            .select_from(User)
            .where(User.role == UserRole.ANNOTATOR)
        ).scalar()
        or 0
    )

    hallucination_count = (
        db.execute(select(func.count(HallucinationFinding.id))).scalar() or 0
    )

    avg_score = db.execute(select(func.avg(EvaluationScore.score))).scalar()

    return {
        "total_projects": proj_count,
        "total_users": user_count,
        "total_models": model_count,
        "total_evaluation_runs": run_count,
        "total_evaluated_responses": eval_count,
        "recent_activity_runs": recent_runs,
        "total_annotators": annotator_count,
        "hallucination_flags": hallucination_count,
        "average_score": round(float(avg_score), 2) if avg_score is not None else 0,
    }


@router.get("/models")
def get_model_analytics(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get model performance analytics."""
    stmt = (
        select(
            Model.id,
            Model.name,
            Model.provider,
            func.avg(EvaluationScore.score).label("average_score"),
            func.count(EvaluationScore.id).label("total_scores"),
        )
        .select_from(EvaluationScore)
        .join(ModelResponse, EvaluationScore.model_response_id == ModelResponse.id)
        .join(Model, ModelResponse.model_id == Model.id)
    )
    if project_id:
        stmt = stmt.join(
            TestCase, ModelResponse.test_case_id == TestCase.id
        ).where(TestCase.project_id == project_id)

    stmt = stmt.group_by(Model.id, Model.name, Model.provider)
    rows = db.execute(stmt).all()

    model_stats = [
        {
            "model_id": row.id,
            "model_name": row.name,
            "provider": row.provider,
            "average_score": round(float(row.average_score), 2)
            if row.average_score is not None
            else 0,
            "total_evaluations": row.total_scores or 0,
        }
        for row in rows
    ]

    overall_avg = db.execute(select(func.avg(EvaluationScore.score))).scalar()

    return {
        "models": model_stats,
        "overall_average": round(float(overall_avg), 2)
        if overall_avg is not None
        else 0,
        "total_models_analyzed": len(model_stats),
    }


@router.get("/annotators")
def get_annotator_analytics(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get annotator analytics."""
    annotation_counts = dict(
        db.execute(
            select(Annotation.annotator_id, func.count(Annotation.id)).group_by(
                Annotation.annotator_id
            )
        ).all()
    )
    score_counts = dict(
        db.execute(
            select(EvaluationScore.annotator_id, func.count(EvaluationScore.id)).group_by(
                EvaluationScore.annotator_id
            )
        ).all()
    )

    users = db.execute(select(User)).scalars().all()
    annotator_stats = []
    for user in users:
        total_annotations = annotation_counts.get(user.id, 0)
        total_scores = score_counts.get(user.id, 0)
        if total_annotations == 0 and total_scores == 0:
            continue
        annotator_stats.append(
            {
                "annotator_id": user.id,
                "annotator_name": user.full_name or user.email,
                "role": user.role.value if user.role else "viewer",
                "total_annotations": total_annotations,
                "total_scores_submitted": total_scores,
            }
        )

    return {"annotators": annotator_stats, "total_annotators": len(annotator_stats)}


@router.get("/agreement")
def get_agreement_analytics(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get simplified inter-annotator agreement metrics."""
    stmt = select(
        Annotation.test_case_id, Annotation.annotator_id, Annotation.overall_score
    )
    if project_id:
        stmt = stmt.where(Annotation.project_id == project_id)

    annotations = db.execute(stmt).all()
    groups: Dict[str, list] = {}
    for ann in annotations:
        groups.setdefault(str(ann.test_case_id), []).append(ann)

    agreeing = 0
    pairs = 0
    for anns in groups.values():
        if len(anns) < 2:
            continue
        pairs += 1
        scores = [a.overall_score for a in anns if a.overall_score is not None]
        if len(scores) >= 2 and len(set(scores)) == 1:
            agreeing += 1

    percentage = (agreeing / pairs * 100) if pairs else 0
    return {
        "percentage_agreement": round(percentage, 2),
        "total_test_cases_compared": len(groups),
        "total_annotation_pairs": pairs,
        "agreeing_pairs": agreeing,
    }


@router.get("/hallucination")
def get_hallucination_analytics(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get hallucination assessment analytics."""
    type_stmt = select(
        HallucinationFinding.hallucination_type,
        func.count(HallucinationFinding.id),
    )
    severity_stmt = select(
        HallucinationFinding.severity,
        func.count(HallucinationFinding.id),
    )
    if project_id:
        type_stmt = (
            type_stmt.join(
                ModelResponse,
                HallucinationFinding.model_response_id == ModelResponse.id,
            )
            .join(TestCase, ModelResponse.test_case_id == TestCase.id)
            .where(TestCase.project_id == project_id)
        )
        severity_stmt = (
            severity_stmt.join(
                ModelResponse,
                HallucinationFinding.model_response_id == ModelResponse.id,
            )
            .join(TestCase, ModelResponse.test_case_id == TestCase.id)
            .where(TestCase.project_id == project_id)
        )

    rows = db.execute(type_stmt.group_by(HallucinationFinding.hallucination_type)).all()
    type_breakdown = {
        (row[0].value if hasattr(row[0], "value") else str(row[0])): row[1]
        for row in rows
    }

    severity_rows = db.execute(
        severity_stmt.group_by(HallucinationFinding.severity)
    ).all()
    severity_distribution = {
        (row[0] or "unknown"): row[1] for row in severity_rows
    }

    total = sum(type_breakdown.values())

    return {
        "total_hallucination_flags": total,
        "type_breakdown": type_breakdown,
        "severity_distribution": severity_distribution,
    }


@router.get("/trends")
def get_evaluation_trends(
    project_id: Optional[str] = None,
    date_range: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Get evaluation trends over time (grouped by day)."""
    stmt = (
        select(
            func.date(EvaluationRun.created_at).label("day"),
            func.avg(EvaluationScore.score).label("avg_score"),
            func.count(EvaluationScore.id).label("score_count"),
        )
        .select_from(EvaluationRun)
        .join(EvaluationScore, EvaluationRun.id == EvaluationScore.evaluation_run_id)
    )
    if project_id:
        stmt = stmt.where(EvaluationRun.project_id == project_id)

    stmt = stmt.group_by(func.date(EvaluationRun.created_at)).order_by(
        func.date(EvaluationRun.created_at)
    )

    trends = [
        {
            "date": str(row.day),
            "average_score": round(float(row.avg_score), 2)
            if row.avg_score is not None
            else 0,
            "evaluations_count": row.score_count or 0,
        }
        for row in db.execute(stmt).all()
    ]

    return {"trends": trends, "project_id": project_id, "date_range": date_range}
