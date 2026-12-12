"""Model routes for ModelPulse Intelligence API."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.api.dependencies import check_annotator_or_admin
from app.models.model import Model, ModelStatus
from app.models.model_response import ModelResponse
from app.models.user import User
from app.schemas.model import ModelCreate, ModelResponse as ModelOut, ModelSummary, ModelUpdate

router = APIRouter(prefix="/models", tags=["Models"])


@router.get("/", response_model=List[ModelSummary], summary="List all registered models")
def list_models(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Model]:
    """List all registered models."""
    return list(db.execute(select(Model).order_by(Model.created_at.desc())).scalars().all())


@router.post(
    "/",
    response_model=ModelOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new model",
)
def register_model(
    model_data: ModelCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> Model:
    """Register a new AI model."""
    existing = db.execute(
        select(Model).where(
            Model.provider == model_data.provider,
            Model.model_identifier == model_data.model_identifier,
            Model.owner_id == current_user.id,
        )
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Model with this provider and identifier already registered",
        )

    model = Model(
        name=model_data.name,
        provider=model_data.provider,
        model_identifier=model_data.model_identifier,
        version=model_data.version,
        category=model_data.category,
        description=model_data.description,
        configuration_metadata=model_data.configuration_metadata or {},
        status=ModelStatus.ACTIVE,
        owner_id=current_user.id,
    )
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


@router.get("/{model_id}", response_model=ModelOut, summary="Get model by ID")
def get_model(
    model_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Model:
    """Get model by ID."""
    model = db.get(Model, model_id)
    if model is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")
    return model


@router.patch("/{model_id}", response_model=ModelOut, summary="Update a model")
def update_model(
    model_id: str,
    model_data: ModelUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Model:
    """Update a model."""
    model = db.get(Model, model_id)
    if model is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")
    if model.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    for field, value in model_data.model_dump(exclude_unset=True).items():
        setattr(model, field, value)

    db.commit()
    db.refresh(model)
    return model


@router.delete("/{model_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a model")
def delete_model(
    model_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a model."""
    model = db.get(Model, model_id)
    if model is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")
    if model.owner_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

    count = db.execute(
        select(func.count()).select_from(ModelResponse).where(
            ModelResponse.model_id == model_id
        )
    ).scalar()
    if count:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete model with associated responses.",
        )

    db.delete(model)
    db.commit()
