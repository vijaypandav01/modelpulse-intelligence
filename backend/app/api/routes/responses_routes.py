"""Model response routes for ModelPulse Intelligence API."""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import check_annotator_or_admin
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.dataset import TestCase
from app.models.model import Model
from app.models.model_response import ModelResponse, ResponseStatus
from app.models.user import User
from app.schemas.annotation import ModelResponseCreate, ModelResponseOut

router = APIRouter(prefix="/responses", tags=["Model Responses"])


def _to_out(response: ModelResponse) -> ModelResponseOut:
    test_case = response.test_case
    return ModelResponseOut(
        id=response.id,
        test_case_id=response.test_case_id,
        model_id=response.model_id,
        model_name=response.model.name if response.model else str(response.model_id),
        project_id=test_case.project_id if test_case else None,
        prompt=test_case.prompt if test_case else "",
        response_text=response.response_text,
        tokens_used=response.tokens_used,
        cost_estimate=response.cost_estimate,
        status=response.status,
        created_at=response.created_at,
    )


@router.post("/", response_model=ModelResponseOut, status_code=status.HTTP_201_CREATED)
def create_response(
    payload: ModelResponseCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> ModelResponseOut:
    """Store a model output for a test case so it can be evaluated."""
    test_case = db.get(TestCase, str(payload.test_case_id))
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")

    model = db.get(Model, str(payload.model_id))
    if model is None:
        raise HTTPException(status_code=404, detail="Model not found")

    response = ModelResponse(
        test_case_id=str(payload.test_case_id),
        model_id=str(payload.model_id),
        response_text=payload.response_text,
        tokens_used=payload.tokens_used,
        cost_estimate=payload.cost_estimate,
        status=ResponseStatus.GENERATED,
    )
    db.add(response)
    db.commit()
    db.refresh(response)
    return _to_out(response)


@router.get("/", response_model=List[ModelResponseOut])
def list_responses(
    project_id: Optional[str] = None,
    model_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[ModelResponseOut]:
    """List model responses, optionally filtered by project or model."""
    stmt = select(ModelResponse).order_by(ModelResponse.created_at.desc())
    if model_id:
        stmt = stmt.where(ModelResponse.model_id == model_id)
    if project_id:
        stmt = stmt.join(
            TestCase, ModelResponse.test_case_id == TestCase.id
        ).where(TestCase.project_id == project_id)
    rows = db.execute(stmt).scalars().all()
    return [_to_out(row) for row in rows]
