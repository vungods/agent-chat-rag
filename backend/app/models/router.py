"""REST API endpoints for LLM models and user preferences."""

import logging

from fastapi import APIRouter, Depends

from ..auth.router import get_current_user
from . import service
from .schemas import (
    ModelPreferenceRequest,
    ModelResponse,
    ModelsListResponse,
    PreferenceResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("", response_model=ModelsListResponse)
async def list_models():
    """
    Get all active LLM models grouped by provider.
    """
    # Get active models
    models = await service.get_active_models()

    # Group by provider
    providers_dict = {}
    for m in models:
        provider = m["provider"]
        if provider not in providers_dict:
            providers_dict[provider] = {
                "provider": provider,
                "provider_name": "OpenAI" if provider == "openai" else "Claude",
                "models": [],
            }
        providers_dict[provider]["models"].append(
            ModelResponse(
                model=m["model_id"],
                name=m["display_name"],
                is_active=m["is_active"],
            )
        )

    return ModelsListResponse(providers=list(providers_dict.values()))


@router.get("/preference", response_model=PreferenceResponse)
async def get_preference(current_user=Depends(get_current_user)):
    """Get current user's preferred model."""
    pref = await service.get_user_preference(current_user.id)

    if not pref:
        # Return default preference
        return PreferenceResponse(
            provider="openai",
            model="gpt-4o-2024-11-20",
        )

    return PreferenceResponse(
        provider=pref["provider"],
        model=pref["model_id"],
    )


@router.put("/preference", response_model=PreferenceResponse)
async def set_preference(
    request: ModelPreferenceRequest,
    current_user=Depends(get_current_user),
):
    """Save user's preferred model."""
    pref = await service.set_user_preference(
        user_id=current_user.id,
        provider=request.provider,
        model_id=request.model,
    )

    return PreferenceResponse(
        provider=pref["provider"],
        model=pref["model_id"],
    )
