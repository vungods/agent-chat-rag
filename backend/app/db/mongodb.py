"""MongoDB connection and database access."""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from ..config import config

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def connect_db() -> AsyncIOMotorDatabase:
    """Initialize MongoDB connection."""
    global _client, _db

    mongodb_uri = config.get("core.mongodb_uri", "mongodb://localhost:27017")
    mongodb_db = config.get("core.mongodb_db", "chatdb")

    _client = AsyncIOMotorClient(mongodb_uri)
    _db = _client[mongodb_db]

    # Create indexes
    await _db.sessions.create_index("created_at")
    await _db.messages.create_index([("session_id", 1), ("created_at", 1)])
    await _db.files.create_index("session_id")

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
