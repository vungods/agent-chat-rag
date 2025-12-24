"""MongoDB connection and database access."""

import os

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None

# Read from env with defaults
MONGODB_URI = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.environ.get("MONGODB_DB", "chatdb")


async def connect_db() -> AsyncIOMotorDatabase:
    """Initialize MongoDB connection."""
    global _client, _db

    _client = AsyncIOMotorClient(MONGODB_URI)
    _db = _client[MONGODB_DB]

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
