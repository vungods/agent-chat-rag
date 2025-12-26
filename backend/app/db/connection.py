"""MongoDB connection and database access."""

import logging
import os

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None

# Read from env with defaults
MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.environ.get("MONGODB_DB", "chatdb")


async def connect_db() -> AsyncIOMotorDatabase:
    """Initialize MongoDB connection and run migrations."""
    global _client, _db

    _client = AsyncIOMotorClient(MONGODB_URI)
    _db = _client[MONGODB_DB]

    # Run pending migrations
    from .migrations import run_migrations

    try:
        applied = await run_migrations(_db)
        if applied:
            logger.info(f"Applied {len(applied)} migration(s): {applied}")
    except Exception as e:
        logger.warning(f"Migration check failed: {e}")

    return _db


async def close_db():
    """Close MongoDB connection."""
    global _client
    if _client:
        _client.close()
        _client = None


def get_db() -> AsyncIOMotorDatabase:
    """Get database instance. Must call connect_db() first."""
    if _db is None:
        raise RuntimeError("Database not initialized. Call connect_db() first.")
    return _db
