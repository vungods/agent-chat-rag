"""
Shared constants for the backend application.

Centralizes magic numbers and configurable values.
"""

import os

# ==========================
# Database Constants
# ==========================

# MongoDB collection names
COLLECTION_USERS = "users"
COLLECTION_SESSIONS = "sessions"
COLLECTION_MESSAGES = "messages"
COLLECTION_FILES = "files"
COLLECTION_LLM_MODELS = "llm_models"
COLLECTION_USER_PREFERENCES = "user_model_preferences"
COLLECTION_MIGRATIONS = "_migrations"

# ==========================
# Pagination Defaults
# ==========================

DEFAULT_PAGE_LIMIT = 50
MAX_PAGE_LIMIT = 100

# ==========================
# Chat Constants
# ==========================

MAX_HISTORY_MESSAGES = 10  # Messages to include in context
MAX_MESSAGE_LENGTH = 100_000  # Characters
DEFAULT_PROVIDER = "openai"
DEFAULT_MODEL = "gpt-4o-2024-11-20"

# ==========================
# File Upload Constants
# ==========================

MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_CONTENT_TYPES = [
    "application/pdf",
    "text/plain",
    "text/markdown",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
]

# Upload directory (can be overridden via env)
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/app/data/uploads")

# ==========================
# RAG / Vector Search
# ==========================

CHUNK_SIZE = 1000  # Characters per chunk
CHUNK_OVERLAP = 200  # Overlap between chunks
TOP_K_RESULTS = 5  # Default number of search results
MIN_RELEVANCE_SCORE = 0.7  # Minimum relevance for RAG results

# ==========================
# Web Search
# ==========================

WEBSEARCH_MAX_RESULTS = 5
WEBSEARCH_TIMEOUT_SECONDS = 10

# ==========================
# Auth / Security
# ==========================

JWT_ALGORITHM = "HS256"
JWT_EXPIRE_HOURS = 24 * 7  # 1 week
PASSWORD_MIN_LENGTH = 6

# ==========================
# Rate Limiting (placeholder)
# ==========================

RATE_LIMIT_REQUESTS_PER_MINUTE = 60
RATE_LIMIT_TOKENS_PER_MINUTE = 100_000
