"""
Seed initial LLM models.

Collections:
- llm_models: Available LLM models configuration
"""

from datetime import datetime

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "20251227_001_seed_llm_models"
DESCRIPTION = "Seed initial OpenAI and Anthropic LLM models"

# Models to seed
MODELS = [
    # OpenAI
    {"provider": "openai", "model_id": "gpt-4o-2024-11-20", "display_name": "GPT-4o", "order": 1},
    {
        "provider": "openai",
        "model_id": "gpt-4o-mini-2024-07-18",
        "display_name": "GPT-4o Mini",
        "order": 2,
    },
    # Anthropic
    {
        "provider": "anthropic",
        "model_id": "claude-sonnet-4-5",
        "display_name": "Claude Sonnet 4.5",
        "order": 1,
    },
    {
        "provider": "anthropic",
        "model_id": "claude-haiku-4-5",
        "display_name": "Claude Haiku 4.5",
        "order": 2,
    },
]


async def up(db: AsyncIOMotorDatabase):
    """Apply migration: seed LLM models."""
    # Check if models already exist
    existing = await db.llm_models.count_documents({})
    if existing > 0:
        print(f"  ⚠️  llm_models already has {existing} records, skipping seed")
        return

    # Insert models
    docs = []
    for m in MODELS:
        docs.append(
            {
                "id": str(ObjectId()),
                "provider": m["provider"],
                "model_id": m["model_id"],
                "display_name": m["display_name"],
                "is_active": True,
                "order": m["order"],
                "created_at": datetime.utcnow(),
            }
        )

    await db.llm_models.insert_many(docs)
    print(f"  ✓ Seeded {len(docs)} LLM models")

    # Create unique index
    await db.llm_models.create_index("model_id", unique=True, name="idx_llm_models_model_id")


async def down(db: AsyncIOMotorDatabase):
    """Rollback migration: remove seeded models."""
    # Only remove models that match our seed list
    model_ids = [m["model_id"] for m in MODELS]
    result = await db.llm_models.delete_many({"model_id": {"$in": model_ids}})
    print(f"  ✓ Deleted {result.deleted_count} seeded models")

    # Drop index if no models left
    remaining = await db.llm_models.count_documents({})
    if remaining == 0:
        try:
            await db.llm_models.drop_index("idx_llm_models_model_id")
        except Exception:
            pass
