"""Pydantic schemas for LLM models and user preferences."""

from datetime import datetime
from typing import Literal

from bson import ObjectId
from pydantic import BaseModel, Field


def generate_id() -> str:
    """Generate MongoDB ObjectId as string."""
    return str(ObjectId())


class LLMModel(BaseModel):
    """LLM Model entity stored in database."""

    id: str = Field(default_factory=generate_id)
    provider: Literal["openai", "anthropic"]
    model_id: str  # API model ID, e.g., "gpt-4o-2024-11-20"
    display_name: str  # Human-readable name, e.g., "GPT-4o"
    is_active: bool = True
    order: int = 0  # Sort order in UI
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


class UserModelPreference(BaseModel):
    """User's preferred model selection."""

    id: str = Field(default_factory=generate_id)
    user_id: str  # Reference to user
    provider: str = "openai"
    model_id: str = "gpt-4o-2024-11-20"
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True


# API Request/Response schemas
class ModelPreferenceRequest(BaseModel):
    """Request to update user's model preference."""

    provider: str
    model: str  # API model name


class ModelResponse(BaseModel):
    """Single model in API response."""

    model: str  # API model name
    name: str  # Display name
    is_active: bool = True


class ProviderModelsResponse(BaseModel):
    """Models grouped by provider."""

    provider: str
    provider_name: str
    models: list[ModelResponse]


class ModelsListResponse(BaseModel):
    """Response for GET /api/models."""

    providers: list[ProviderModelsResponse]


class PreferenceResponse(BaseModel):
    """Response for GET /api/models/preference."""

    provider: str
    model: str  # API model name
