"""Pydantic models for database entities."""

from datetime import datetime
from typing import Any, Literal

from bson import ObjectId
from pydantic import BaseModel, Field


def generate_id() -> str:
    """Generate MongoDB ObjectId as string."""
    return str(ObjectId())


# ============ Soft Delete Mixin ============


class SoftDeleteMixin(BaseModel):
    """Mixin for soft delete fields."""

    is_deleted: bool = False
    deleted_at: datetime | None = None


# ============ Session Models ============


class SessionCreate(BaseModel):
    """Request to create a new session."""

    metadata: dict[str, Any] = Field(default_factory=dict)


class Session(SoftDeleteMixin):
    """Session entity."""

    id: str = Field(default_factory=generate_id)
    user_id: str = ""  # FK to users
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: dict[str, Any] = Field(default_factory=dict)

    class Config:
        populate_by_name = True


class SessionWithMessages(BaseModel):
    """Session with its messages."""

    id: str
    created_at: datetime
    metadata: dict[str, Any] = Field(default_factory=dict)
    messages: list["Message"] = Field(default_factory=list)


# ============ Message Models ============


class Citation(BaseModel):
    """Citation reference in a message."""

    source: str  # filename or URL
    content: str  # snippet
    chunk_id: str | None = None


class MessageCreate(BaseModel):
    """Request to create a message via WebSocket."""

    content: str
    provider: str = "openai"
    model: str | None = None


class Message(SoftDeleteMixin):
    """Message entity."""

    id: str = Field(default_factory=generate_id)
    session_id: str
    role: Literal["user", "assistant"]
    content: str
    citations: list[Citation] = Field(default_factory=list)
    provider: str | None = None
    model: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============ File Models ============


class FileUpload(BaseModel):
    """File upload request."""

    filename: str
    content_type: str


class FileMetadata(SoftDeleteMixin):
    """File metadata entity."""

    id: str = Field(default_factory=generate_id)
    session_id: str
    filename: str
    s3_key: str
    content_type: str
    size_bytes: int
    chunk_count: int = 0
    status: Literal["uploading", "indexing", "ready", "error"] = "uploading"
    error_message: str | None = None
    indexed_at: datetime | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ============ Query Helpers ============


def not_deleted_filter() -> dict:
    """Standard filter to exclude soft-deleted records."""
    return {"is_deleted": {"$ne": True}}


def soft_delete_update() -> dict:
    """Standard update for soft deleting a record."""
    return {"$set": {"is_deleted": True, "deleted_at": datetime.utcnow()}}


# Forward reference update
SessionWithMessages.model_rebuild()
