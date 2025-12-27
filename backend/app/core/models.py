"""Pydantic models for database entities."""

from datetime import datetime
from typing import Any, Literal

from bson import ObjectId
from pydantic import BaseModel, Field


def generate_id() -> str:
    """Generate MongoDB ObjectId as string."""
    return str(ObjectId())


# ============ Session Models ============


class SessionCreate(BaseModel):
    """Request to create a new session."""

    metadata: dict[str, Any] = Field(default_factory=dict)


class Session(BaseModel):
    """Session entity."""

    id: str = Field(default_factory=generate_id)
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


class Message(BaseModel):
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


class FileMetadata(BaseModel):
    """File metadata entity."""

    id: str = Field(default_factory=generate_id)
    session_id: str
    filename: str
    s3_key: str
    content_type: str
    size_bytes: int
    chunk_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)


# Forward reference update
SessionWithMessages.model_rebuild()
