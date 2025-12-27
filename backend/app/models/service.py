"""Service layer for LLM models and user preferences."""

import logging
from datetime import datetime

from ..db import get_db
from .schemas import generate_id

logger = logging.getLogger(__name__)


async def get_active_models(provider: str = None) -> list[dict]:
    """Get all active models, optionally filtered by provider."""
    db = get_db()

    query = {"is_active": True}
    if provider:
        query["provider"] = provider

    cursor = db.llm_models.find(query).sort("order", 1)
    return await cursor.to_list(length=100)


async def get_user_preference(user_id: str) -> dict | None:
    """Get user's preferred model."""
    db = get_db()
    return await db.user_model_preferences.find_one({"user_id": user_id})


async def set_user_preference(user_id: str, provider: str, model_id: str) -> dict:
    """Set user's preferred model (upsert)."""
    db = get_db()

    preference = {
        "user_id": user_id,
        "provider": provider,
        "model_id": model_id,
        "updated_at": datetime.utcnow(),
    }

    # Upsert - update if exists, insert if not
    await db.user_model_preferences.update_one(
        {"user_id": user_id},
        {"$set": preference, "$setOnInsert": {"id": generate_id()}},
        upsert=True,
    )

    logger.info("User preference updated: %s -> %s/%s", user_id, provider, model_id)
    return preference


async def set_model_active(model_id: str, is_active: bool) -> bool:
    """Enable/disable a model. Returns True if updated."""
    db = get_db()

    result = await db.llm_models.update_one(
        {"model_id": model_id},
        {"$set": {"is_active": is_active}},
    )

    return result.modified_count > 0


async def add_model(
    provider: str,
    model_id: str,
    display_name: str,
    order: int = 0,
    is_active: bool = True,
) -> dict:
    """Add a new model to the database."""
    db = get_db()

    model = {
        "id": generate_id(),
        "provider": provider,
        "model_id": model_id,
        "display_name": display_name,
        "is_active": is_active,
        "order": order,
        "created_at": datetime.utcnow(),
    }

    await db.llm_models.insert_one(model)
    logger.info("Added model: %s/%s", provider, model_id)
    return model


async def delete_model(model_id: str) -> bool:
    """Delete a model by model_id."""
    db = get_db()
    result = await db.llm_models.delete_one({"model_id": model_id})
    return result.deleted_count > 0
