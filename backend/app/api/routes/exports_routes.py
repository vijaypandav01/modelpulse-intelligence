"""Export routes for ModelPulse Intelligence API."""

from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.export_service import generate_csv_export, generate_json_export

router = APIRouter(prefix="/exports", tags=["Exports"])


class ExportRequest(BaseModel):
    export_type: str = "csv"
    model_response_ids: Optional[List[str]] = None


@router.post("/", status_code=status.HTTP_200_OK)
def create_export(
    payload: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Generate an export payload (CSV or JSON text).

    Any signed-in user can export the workspace data they can already read.
    """
    export_type = (payload.export_type or "csv").lower()
    if export_type == "csv":
        filename, content = generate_csv_export(db, payload.model_response_ids)
        return {
            "filename": filename,
            "content_type": "text/csv",
            "data": content,
        }
    if export_type == "json":
        filename, content = generate_json_export(db, payload.model_response_ids)
        return {
            "filename": filename,
            "content_type": "application/json",
            "data": content,
        }

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Invalid export type. Use 'csv' or 'json'.",
    )
