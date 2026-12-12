"""Annotation and hallucination routes for ModelPulse Intelligence API."""

from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import check_annotator_or_admin
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.annotation import Annotation, AnnotationStatus
from app.models.dataset import TestCase
from app.models.hallucination_finding import HallucinationFinding
from app.models.model_response import ModelResponse
from app.models.project import Project
from app.models.user import User
from app.schemas.annotation import (
    AnnotationCreate,
    AnnotationOut,
    HallucinationCreate,
    HallucinationOut,
)

router = APIRouter(prefix="/annotations", tags=["Annotations"])


def _to_out(annotation: Annotation) -> AnnotationOut:
    return AnnotationOut(
        id=annotation.id,
        project_id=annotation.project_id,
        test_case_id=annotation.test_case_id,
        annotator_id=annotation.annotator_id,
        annotator_name=annotation.annotator.full_name
        if annotation.annotator
        else str(annotation.annotator_id),
        model_response_id=annotation.model_response_id,
        status=annotation.status,
        overall_score=annotation.overall_score,
        comments=annotation.comments,
        annotated_at=annotation.annotated_at,
    )


@router.post("/", response_model=AnnotationOut, status_code=status.HTTP_201_CREATED)
def create_annotation(
    payload: AnnotationCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> AnnotationOut:
    """Create or update the current user's annotation for a test case."""
    project = db.get(Project, str(payload.project_id))
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    test_case = db.get(TestCase, str(payload.test_case_id))
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")

    if payload.model_response_id is not None:
        response = db.get(ModelResponse, str(payload.model_response_id))
        if response is None:
            raise HTTPException(status_code=404, detail="Model response not found")

    existing = db.execute(
        select(Annotation).where(
            Annotation.project_id == str(payload.project_id),
            Annotation.test_case_id == str(payload.test_case_id),
            Annotation.annotator_id == current_user.id,
        )
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)
    if existing is not None:
        annotation = existing
        annotation.model_response_id = (
            str(payload.model_response_id) if payload.model_response_id else None
        )
        annotation.overall_score = payload.overall_score
        annotation.comments = payload.comments
        annotation.status = payload.status
        annotation.annotated_at = now
    else:
        annotation = Annotation(
            project_id=str(payload.project_id),
            test_case_id=str(payload.test_case_id),
            annotator_id=current_user.id,
            model_response_id=str(payload.model_response_id)
            if payload.model_response_id
            else None,
            overall_score=payload.overall_score,
            comments=payload.comments,
            status=payload.status,
            annotated_at=now,
        )
        db.add(annotation)

    if payload.status == AnnotationStatus.SUBMITTED:
        annotation.submitted_at = now
    if payload.status == AnnotationStatus.APPROVED:
        annotation.approved_at = now

    db.commit()
    db.refresh(annotation)
    return _to_out(annotation)


@router.get("/", response_model=List[AnnotationOut])
def list_annotations(
    project_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[AnnotationOut]:
    """List annotations, optionally filtered by project."""
    stmt = select(Annotation).order_by(Annotation.annotated_at.desc())
    if project_id:
        stmt = stmt.where(Annotation.project_id == project_id)
    rows = db.execute(stmt).scalars().all()
    return [_to_out(row) for row in rows]


@router.post(
    "/{annotation_id}/hallucinations",
    response_model=HallucinationOut,
    status_code=status.HTTP_201_CREATED,
)
def create_hallucination(
    annotation_id: str,
    payload: HallucinationCreate,
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> HallucinationFinding:
    """Attach a structured hallucination finding to an annotation."""
    annotation = db.get(Annotation, annotation_id)
    if annotation is None:
        raise HTTPException(status_code=404, detail="Annotation not found")
    if annotation.model_response_id is None:
        raise HTTPException(
            status_code=400,
            detail="Annotation is not linked to a model response",
        )

    finding = HallucinationFinding(
        model_response_id=annotation.model_response_id,
        annotation_id=annotation.id,
        hallucination_type=payload.hallucination_type,
        claim_text=payload.claim_text,
        evidence_text=payload.evidence_text,
        severity=payload.severity,
        annotator_id=current_user.id,
        status="flagged",
    )
    db.add(finding)
    db.commit()
    db.refresh(finding)
    return finding


@router.get("/hallucinations/", response_model=List[HallucinationOut])
def list_hallucinations(
    model_response_id: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[HallucinationFinding]:
    """List hallucination findings, optionally filtered by response."""
    stmt = select(HallucinationFinding).order_by(
        HallucinationFinding.created_at.desc()
    )
    if model_response_id:
        stmt = stmt.where(HallucinationFinding.model_response_id == model_response_id)
    return list(db.execute(stmt).scalars().all())
