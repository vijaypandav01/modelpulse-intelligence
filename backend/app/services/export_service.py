"""Export service: build CSV/JSON exports of evaluation data."""

import csv
import io
import json
from typing import List, Optional, Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.evaluation_criterion import EvaluationScore
from app.models.model_response import ModelResponse


def _safe_csv_cell(value) -> str:
    """Prevent CSV formula injection."""
    text = "" if value is None else str(value)
    if text.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + text
    return text


def _rows(db: Session, model_response_ids: Optional[List[str]]):
    stmt = (
        select(EvaluationScore, ModelResponse)
        .join(ModelResponse, EvaluationScore.model_response_id == ModelResponse.id)
    )
    if model_response_ids:
        stmt = stmt.where(EvaluationScore.model_response_id.in_(model_response_ids))

    rows = []
    for score, response in db.execute(stmt).all():
        rows.append(
            {
                "response_id": response.id,
                "model_id": response.model_id,
                "criterion_id": score.criterion_id,
                "criterion_name": score.criterion.name if score.criterion else "",
                "score": score.score,
                "feedback": score.feedback or "",
                "response_text": response.response_text,
                "created_at": score.created_at.isoformat()
                if score.created_at
                else "",
            }
        )
    return rows


def generate_csv_export(
    db: Session, model_response_ids: Optional[List[str]] = None
) -> Tuple[str, str]:
    rows = _rows(db, model_response_ids)
    buffer = io.StringIO()
    fieldnames = [
        "response_id",
        "model_id",
        "criterion_id",
        "criterion_name",
        "score",
        "feedback",
        "response_text",
        "created_at",
    ]
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: _safe_csv_cell(row[k]) for k in fieldnames})
    return "evaluations_export.csv", buffer.getvalue()


def generate_json_export(
    db: Session, model_response_ids: Optional[List[str]] = None
) -> Tuple[str, str]:
    rows = _rows(db, model_response_ids)
    return "evaluations_export.json", json.dumps(rows, indent=2)
