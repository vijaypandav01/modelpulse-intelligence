"""Task routes for ModelPulse Intelligence API - Celery status tracking."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from starlette.background import BackgroundTask

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get(
    "/{task_id}",
    summary="Get task status",
)
def get_task_status(
    task_id: str,
) -> Dict[str, Any]:
    """Get status of a background task."""
    return {"task_id": task_id, "status": "pending"}
