"""Configuration settings for ModelPulse Intelligence."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(env_path)

# Base directory
BASE_DIR = Path(__file__).parent.parent.parent

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

# Database
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    # Fallback to SQLite for development
    f"sqlite:///{BASE_DIR}/modelpulse_dev.db"
)

# PostgreSQL DSN (set via environment variable for production)
# Format: postgresql+psycopg2://user:password@host:port/dbname
POSTGRES_DSN = os.getenv("POSTGRES_DSN")

# If POSTGRES_DSN is set, use it instead of the default SQLite URL
if POSTGRES_DSN:
    DATABASE_URL = POSTGRES_DSN

# Redis
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_URL = f"redis://{REDIS_HOST}:{REDIS_PORT}"

# CORS
BACKEND_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

# Session
SESSION_COOKIE_NAME = "modelpulse_access_token"
SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
SESSION_COOKIE_HTTP_ONLY = True
SESSION_COOKIE_SAME_SITE = "lax"

# File Upload
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".csv", ".json"}

# Evaluation defaults
DEFAULT_EVALUATION_WEIGHTS = {
    "factual_correctness": 1.0,
    "instruction_following": 1.0,
    "completeness": 1.0,
    "clarity": 1.0,
    "relevance": 1.0,
    "reasoning_quality": 1.0,
}

# Default score range
MIN_SCORE = 1
MAX_SCORE = 10

# Project categories
PROJECT_CATEGORIES = [
    "General LLM Evaluation",
    "Coding Evaluation",
    "Mathematical Reasoning",
    "Question Answering",
    "Summarization",
    "Translation",
    "Multilingual Evaluation",
    "Instruction Following",
]

# Model categories
MODEL_CATEGORIES = [
    "GPT-family",
    "Claude-family",
    "Gemini-family",
    "Llama-family",
    "Custom",
]

# Role names
ROLE_ADMIN = "admin"
ROLE_ANNOTATOR = "annotator"
ROLE_VIEWER = "viewer"