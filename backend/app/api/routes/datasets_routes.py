"""Dataset routes for ModelPulse Intelligence API."""

import csv
import io
import json
import os
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import check_annotator_or_admin
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.dataset import (
    Dataset,
    DatasetStatus,
    ImportStatus,
    TestCase,
    TestCaseStatus,
)
from app.models.project import Project, ProjectCategory
from app.models.user import User
from app.schemas.datasets import (
    DatasetResponse,
    DatasetUploadResponse,
    TestCaseResponse,
)

router = APIRouter(prefix="/datasets", tags=["Datasets"])

MAX_FILE_BYTES = 10 * 1024 * 1024
PROMPT_KEYS = ("prompt", "question", "input", "query")
ANSWER_KEYS = ("expected_answer", "answer", "expected", "output")
CONTEXT_KEYS = ("reference_context", "context", "source")


def _clean(value: Any) -> Optional[str]:
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def _resolve_category(value: Any) -> Optional[ProjectCategory]:
    text = _clean(value)
    if not text:
        return None
    for category in ProjectCategory:
        if category.value.lower() == text.lower() or category.name.lower() == text.lower():
            return category
    return None


def _parse_csv(content: bytes) -> List[Dict[str, Any]]:
    text = content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    fieldnames = [name.strip().lower() for name in (reader.fieldnames or [])]

    if not reader.fieldnames or not any(key in fieldnames for key in PROMPT_KEYS):
        # Positional fallback: first column prompt, second expected answer.
        rows: List[Dict[str, Any]] = []
        for index, raw in enumerate(csv.reader(io.StringIO(text))):
            if index == 0 and raw and raw[0].strip().lower() in PROMPT_KEYS:
                continue
            if not raw or not raw[0].strip():
                continue
            rows.append(
                {
                    "prompt": raw[0].strip(),
                    "expected_answer": raw[1].strip() if len(raw) > 1 else None,
                }
            )
        return rows

    rows = []
    for raw in reader:
        lowered = {(key or "").strip().lower(): value for key, value in raw.items()}
        prompt = next((lowered[key] for key in PROMPT_KEYS if lowered.get(key)), None)
        if not _clean(prompt):
            continue
        answer = next((lowered[key] for key in ANSWER_KEYS if lowered.get(key)), None)
        context = next((lowered[key] for key in CONTEXT_KEYS if lowered.get(key)), None)
        consumed = set(PROMPT_KEYS + ANSWER_KEYS + CONTEXT_KEYS + (
            "evaluation_category",
            "category",
            "difficulty",
            "difficulty_level",
        ))
        extra = {
            key: value
            for key, value in lowered.items()
            if key not in consumed and _clean(value)
        }
        rows.append(
            {
                "prompt": _clean(prompt),
                "expected_answer": _clean(answer),
                "reference_context": _clean(context),
                "evaluation_category": _resolve_category(
                    lowered.get("evaluation_category") or lowered.get("category")
                ),
                "difficulty_level": _clean(
                    lowered.get("difficulty_level") or lowered.get("difficulty")
                )
                or "medium",
                "metadata": extra,
            }
        )
    return rows


def _parse_json(content: bytes) -> List[Dict[str, Any]]:
    data = json.loads(content.decode("utf-8-sig"))
    if isinstance(data, dict):
        for container in ("test_cases", "items", "data", "records"):
            if isinstance(data.get(container), list):
                data = data[container]
                break
        else:
            data = [data]
    if not isinstance(data, list):
        raise ValueError("JSON dataset must be a list of objects or contain a test case list")

    rows = []
    for item in data:
        if not isinstance(item, dict):
            continue
        lowered = {str(key).strip().lower(): value for key, value in item.items()}
        prompt = next((lowered[key] for key in PROMPT_KEYS if lowered.get(key)), None)
        if not _clean(prompt):
            continue
        answer = next((lowered[key] for key in ANSWER_KEYS if lowered.get(key)), None)
        context = next((lowered[key] for key in CONTEXT_KEYS if lowered.get(key)), None)
        consumed = set(PROMPT_KEYS + ANSWER_KEYS + CONTEXT_KEYS + (
            "evaluation_category",
            "category",
            "difficulty",
            "difficulty_level",
            "metadata",
        ))
        extra = lowered.get("metadata") if isinstance(lowered.get("metadata"), dict) else {}
        extra = {
            **extra,
            **{
                key: value
                for key, value in lowered.items()
                if key not in consumed and _clean(value)
            },
        }
        rows.append(
            {
                "prompt": _clean(prompt),
                "expected_answer": _clean(answer),
                "reference_context": _clean(context),
                "evaluation_category": _resolve_category(
                    lowered.get("evaluation_category") or lowered.get("category")
                ),
                "difficulty_level": _clean(
                    lowered.get("difficulty_level") or lowered.get("difficulty")
                )
                or "medium",
                "metadata": extra,
            }
        )
    return rows


@router.post(
    "/upload",
    response_model=DatasetUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a dataset file and optionally import its test cases",
)
def upload_dataset(
    file: UploadFile = File(...),
    project_id: Optional[str] = Form(None),
    current_user: User = Depends(check_annotator_or_admin),
    db: Session = Depends(get_db),
) -> dict:
    """Upload a CSV or JSON dataset.

    When ``project_id`` is supplied, every valid row is imported as a test case
    attached to that project so it can be evaluated straight away.
    """
    _, ext = os.path.splitext(file.filename or "")
    ext = ext.lower()
    if ext not in {".csv", ".json"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {ext}. Allowed: .csv, .json",
        )

    content = file.file.read()
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File too large. Maximum size: 10 MB",
        )

    project = None
    if project_id:
        project = db.get(Project, project_id)
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")

    dataset_type = "json" if ext == ".json" else "csv"
    try:
        rows = _parse_csv(content) if dataset_type == "csv" else _parse_json(content)
    except Exception as exc:  # noqa: BLE001 - return a helpful parse error
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error parsing dataset: {exc}",
        ) from exc

    if not rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No valid rows found. Include a 'prompt' column in CSV/JSON.",
        )

    file_id = str(uuid.uuid4())
    file_path = f"uploads/datasets/{file_id}{ext}"
    os.makedirs("uploads/datasets", exist_ok=True)
    with open(file_path, "wb") as handle:
        handle.write(content)

    dataset = Dataset(
        id=str(uuid.uuid4()),
        name=file.filename or f"dataset_{file_id}{ext}",
        description=(
            f"Imported into {project.name}" if project else "Awaiting project assignment"
        ),
        file_path=file_path,
        file_type=dataset_type,
        status=DatasetStatus.READY,
        import_status=ImportStatus.COMPLETED if project else ImportStatus.PENDING,
        row_count=len(rows),
        valid_records=len(rows),
        invalid_records=0,
        owner_id=current_user.id,
    )
    db.add(dataset)
    db.flush()

    imported = 0
    if project is not None:
        for row in rows:
            db.add(
                TestCase(
                    project_id=project.id,
                    dataset_id=dataset.id,
                    prompt=row["prompt"],
                    expected_answer=row.get("expected_answer"),
                    reference_context=row.get("reference_context"),
                    evaluation_category=row.get("evaluation_category"),
                    difficulty_level=row.get("difficulty_level") or "medium",
                    extra_metadata=row.get("metadata") or {},
                    source_dataset=dataset.name,
                    status=TestCaseStatus.PENDING,
                )
            )
            imported += 1

    db.commit()
    db.refresh(dataset)

    return {
        "id": str(dataset.id),
        "name": dataset.name,
        "file_type": dataset.file_type,
        "status": dataset.status.value,
        "row_count": dataset.row_count,
        "valid_records": dataset.valid_records,
        "invalid_records": dataset.invalid_records,
        "created_at": dataset.created_at,
        "imported_test_cases": imported,
    }


@router.get(
    "/",
    response_model=List[DatasetResponse],
    summary="List all datasets",
)
def list_datasets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dataset]:
    """List all datasets in the shared workspace."""
    stmt = select(Dataset).order_by(Dataset.created_at.desc())
    return list(db.execute(stmt).scalars().all())


@router.get(
    "/{dataset_id}",
    response_model=DatasetResponse,
    summary="Get dataset by ID",
)
def get_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dataset:
    """Get a dataset by ID."""
    dataset = db.execute(
        select(Dataset).where(Dataset.id == dataset_id)
    ).scalar_one_or_none()
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset


@router.get(
    "/{dataset_id}/test-cases",
    response_model=List[TestCaseResponse],
    summary="Get test cases for a dataset",
)
def get_dataset_test_cases(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[TestCase]:
    """Get all test cases imported from a dataset."""
    dataset = db.execute(
        select(Dataset).where(Dataset.id == dataset_id)
    ).scalar_one_or_none()
    if dataset is None:
        raise HTTPException(status_code=404, detail="Dataset not found")

    return list(
        db.execute(
            select(TestCase)
            .where(TestCase.dataset_id == dataset_id)
            .order_by(TestCase.created_at)
        ).scalars().all()
    )
