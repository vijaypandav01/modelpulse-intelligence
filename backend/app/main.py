"""Main FastAPI application for ModelPulse Intelligence."""

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

load_dotenv()

import app.models  # noqa: F401  (register all ORM models before create_all)
from app.core.database import create_allTables
from app.api.auth import router as auth_router
from app.api.projects import router as projects_router
from app.api.datasets import router as datasets_router
from app.api.models import router as models_router
from app.api.evaluations import router as evaluations_router
from app.api.comparisons import router as comparisons_router
from app.api.analytics import router as analytics_router
from app.api.exports import router as exports_router
from app.api.tasks import router as tasks_router
from app.api.responses import router as responses_router
from app.api.annotations import router as annotations_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
create_allTables()

app = FastAPI(
    title="ModelPulse Intelligence API",
    description="AI Model Evaluation & Benchmarking Platform",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")
app.include_router(datasets_router, prefix="/api/v1")
app.include_router(models_router, prefix="/api/v1")
app.include_router(evaluations_router, prefix="/api/v1")
app.include_router(comparisons_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(exports_router, prefix="/api/v1")
app.include_router(tasks_router, prefix="/api/v1")
app.include_router(responses_router, prefix="/api/v1")
app.include_router(annotations_router, prefix="/api/v1")


@app.get("/")
async def root() -> dict:
    return {
        "message": "ModelPulse Intelligence — AI Model Evaluation & Benchmarking Platform",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
async def health_check() -> dict:
    return {
        "status": "healthy",
        "service": "backend",
        "database": "connected",
    }


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """Return a consistent error envelope."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers=getattr(exc, "headers", None),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    logger.error("Unhandled exception: %s", exc, exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)},
    )
