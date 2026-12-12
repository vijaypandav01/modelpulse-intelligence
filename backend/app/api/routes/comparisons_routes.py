"""Comparison routes for ModelPulse Intelligence API."""

from typing import Any, Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.evaluation_criterion import EvaluationCriterion, EvaluationScore
from app.models.model import Model
from app.models.model_response import ModelResponse
from app.models.user import User

router = APIRouter(prefix="/comparisons", tags=["Comparisons"])


class ComparisonRequest(BaseModel):
    model_ids: List[str]


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_comparison(
    payload: ComparisonRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Create a side-by-side model comparison."""
    if len(payload.model_ids) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least 2 models required for comparison",
        )

    models = []
    for model_id in payload.model_ids:
        model = db.execute(select(Model).where(Model.id == model_id)).scalar_one_or_none()
        if model is None:
            raise HTTPException(status_code=404, detail=f"Model {model_id} not found")
        models.append(model)

    model_stats = []
    for model in models:
        response_ids = list(
            db.execute(
                select(ModelResponse.id).where(ModelResponse.model_id == model.id)
            ).scalars().all()
        )
        avg = None
        count = 0
        if response_ids:
            avg, count = db.execute(
                select(
                    func.avg(EvaluationScore.score),
                    func.count(EvaluationScore.id),
                ).where(EvaluationScore.model_response_id.in_(response_ids))
            ).one()

        model_stats.append(
            {
                "id": model.id,
                "name": model.name,
                "provider": model.provider,
                "model_identifier": model.model_identifier,
                "average_score": round(float(avg), 2) if avg is not None else 0,
                "total_evaluations": count or 0,
                "total_responses": len(response_ids),
            }
        )

    # Per-criterion averages across the selected models
    criterion_breakdown = []
    model_criterion_scores = []
    response_ids = []
    for model in models:
        ids = list(
            db.execute(
                select(ModelResponse.id).where(ModelResponse.model_id == model.id)
            ).scalars().all()
        )
        response_ids.extend(ids)

    if response_ids:
        rows = db.execute(
            select(
                EvaluationScore.criterion_id,
                EvaluationCriterion.name,
                func.avg(EvaluationScore.score),
                func.count(EvaluationScore.id),
            )
            .join(
                EvaluationCriterion,
                EvaluationScore.criterion_id == EvaluationCriterion.id,
            )
            .where(EvaluationScore.model_response_id.in_(response_ids))
            .group_by(EvaluationScore.criterion_id, EvaluationCriterion.name)
        ).all()
        for crit_id, crit_name, avg, count in rows:
            criterion_breakdown.append(
                {
                    "criterion_id": crit_id,
                    "criterion_name": crit_name,
                    "average_score": round(float(avg), 2),
                    "sample_size": count,
                }
            )

        per_model_rows = db.execute(
            select(
                ModelResponse.model_id,
                EvaluationCriterion.name,
                func.avg(EvaluationScore.score),
                func.count(EvaluationScore.id),
            )
            .select_from(EvaluationScore)
            .join(
                ModelResponse,
                EvaluationScore.model_response_id == ModelResponse.id,
            )
            .join(
                EvaluationCriterion,
                EvaluationScore.criterion_id == EvaluationCriterion.id,
            )
            .where(ModelResponse.model_id.in_([model.id for model in models]))
            .group_by(ModelResponse.model_id, EvaluationCriterion.name)
        ).all()
        model_names = {model.id: model.name for model in models}
        for model_id, crit_name, avg, count in per_model_rows:
            model_criterion_scores.append(
                {
                    "model_id": model_id,
                    "model_name": model_names.get(model_id, str(model_id)),
                    "criterion_name": crit_name,
                    "average_score": round(float(avg), 2),
                    "sample_size": count,
                }
            )

    winner = max(model_stats, key=lambda m: m["average_score"]) if model_stats else None

    return {
        "models": model_stats,
        "criterion_breakdown": criterion_breakdown,
        "model_criterion_scores": model_criterion_scores,
        "winner": winner["name"] if winner and winner["average_score"] > 0 else None,
        "status": "completed",
    }


@router.get("/{comparison_id}")
def get_comparison(
    comparison_id: str,
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    return {"comparison_id": comparison_id, "message": "Comparisons are generated on demand"}
