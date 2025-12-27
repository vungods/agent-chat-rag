"""
Initial database schema with collections, indexes, and validation.

Collections:
- sessions: Chat sessions
- messages: Messages within sessions
- files: Uploaded files metadata
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "001_initial_schema"
DESCRIPTION = "Initial database schema with sessions, messages, files collections"


# Schema validation rules
SESSIONS_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["id", "created_at"],
        "properties": {
            "id": {"bsonType": "string", "description": "UUID primary key"},
            "created_at": {"bsonType": "date", "description": "Session creation time"},
            "metadata": {"bsonType": "object", "description": "Custom metadata (title, tags, etc)"},
        },
    }
}

MESSAGES_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["id", "session_id", "role", "content", "created_at"],
        "properties": {
            "id": {"bsonType": "string", "description": "UUID primary key"},
            "session_id": {"bsonType": "string", "description": "FK to sessions.id"},
            "role": {"enum": ["user", "assistant"], "description": "Message sender"},
            "content": {"bsonType": "string", "description": "Message content"},
            "citations": {"bsonType": "array", "description": "RAG citations"},
            "provider": {"bsonType": ["string", "null"], "description": "LLM provider"},
            "model": {"bsonType": ["string", "null"], "description": "LLM model"},
            "created_at": {"bsonType": "date", "description": "Message time"},
        },
    }
}

FILES_SCHEMA = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "id",
            "filename",
            "content_type",
            "size_bytes",
            "created_at",
        ],
        "properties": {
            "id": {"bsonType": "string", "description": "UUID primary key"},
            "user_id": {"bsonType": ["string", "null"], "description": "FK to users.id"},
            "session_id": {
                "bsonType": ["string", "null"],
                "description": "FK to sessions.id (optional)",
            },
            "filename": {"bsonType": "string", "description": "Original filename"},
            "storage_path": {"bsonType": ["string", "null"], "description": "Local storage path"},
            "s3_key": {
                "bsonType": ["string", "null"],
                "description": "S3 object key (if using S3)",
            },
            "content_type": {"bsonType": "string", "description": "MIME type"},
            "size_bytes": {"bsonType": "int", "description": "File size"},
            "status": {"bsonType": "string", "description": "Processing status"},
            "chunk_count": {"bsonType": ["int", "null"], "description": "Chunks indexed in Qdrant"},
            "created_at": {"bsonType": "date", "description": "Upload time"},
        },
    }
}


async def up(db: AsyncIOMotorDatabase):
    """Apply migration: create collections with validation and indexes."""

    # Create collections with schema validation
    existing = await db.list_collection_names()

    if "sessions" not in existing:
        await db.create_collection("sessions", validator=SESSIONS_SCHEMA)

    if "messages" not in existing:
        await db.create_collection("messages", validator=MESSAGES_SCHEMA)

    if "files" not in existing:
        await db.create_collection("files", validator=FILES_SCHEMA)

    # Create indexes
    # Sessions: sort by created_at descending for list view
    await db.sessions.create_index("created_at", name="idx_sessions_created_at")
    await db.sessions.create_index("id", unique=True, name="idx_sessions_id")

    # Messages: compound index for fetching messages by session
    await db.messages.create_index(
        [("session_id", 1), ("created_at", 1)], name="idx_messages_session_created"
    )
    await db.messages.create_index("id", unique=True, name="idx_messages_id")

    # Files: index for fetching files by session
    await db.files.create_index("session_id", name="idx_files_session")
    await db.files.create_index("id", unique=True, name="idx_files_id")


async def down(db: AsyncIOMotorDatabase):
    """Rollback migration: drop indexes (keep data)."""
    # Drop indexes only, preserve data
    try:
        await db.sessions.drop_index("idx_sessions_created_at")
        await db.sessions.drop_index("idx_sessions_id")
    except Exception:
        pass

    try:
        await db.messages.drop_index("idx_messages_session_created")
        await db.messages.drop_index("idx_messages_id")
    except Exception:
        pass

    try:
        await db.files.drop_index("idx_files_session")
        await db.files.drop_index("idx_files_id")
    except Exception:
        pass

    # Note: We don't drop collections to preserve data
    # To fully rollback, manually drop collections
