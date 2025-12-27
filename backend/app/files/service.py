"""File service for document management.

Handles file upload, storage, and database operations.
Files are organized by user_id in the uploads directory.
"""

import logging
import os
from datetime import datetime
from pathlib import Path

from bson import ObjectId

from ..db.connection import get_db
from . import processor

logger = logging.getLogger(__name__)

# Config
UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", "/app/data/uploads"))


def get_user_upload_dir(user_id: str) -> Path:
    """Get upload directory for a specific user."""
    user_dir = UPLOAD_DIR / user_id
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir


async def upload_file(
    user_id: str,
    filename: str,
    content_type: str,
    content: bytes,
) -> dict:
    """
    Upload and process a file.

    1. Save to disk in user's folder
    2. Create DB record
    3. Process and index to Qdrant (async)

    Returns: File document
    """
    db = get_db()

    # Generate file ID
    file_id = str(ObjectId())

    # Create safe filename with ID prefix to avoid collisions
    safe_filename = f"{file_id}_{filename}"

    # Save to user's upload directory
    user_dir = get_user_upload_dir(user_id)
    file_path = user_dir / safe_filename
    file_path.write_bytes(content)

    logger.info("File saved: %s (%d bytes)", file_path, len(content))

    # Create file document
    file_doc = {
        "id": file_id,
        "user_id": user_id,
        "filename": filename,
        "storage_path": str(file_path),
        "content_type": content_type,
        "size_bytes": len(content),
        "status": "processing",
        "chunk_count": 0,
        "error_message": None,
        "created_at": datetime.utcnow(),
        "is_deleted": False,
        "deleted_at": None,
    }

    # Insert to database
    await db.files.insert_one(file_doc)

    # Process document (extract text, index to Qdrant)
    try:
        chunk_count = await processor.process_and_index_document(
            file_id=file_id,
            file_path=str(file_path),
            user_id=user_id,
            filename=filename,
        )

        # Update status to ready
        await db.files.update_one(
            {"id": file_id},
            {"$set": {"status": "ready", "chunk_count": chunk_count}},
        )
        file_doc["status"] = "ready"
        file_doc["chunk_count"] = chunk_count

    except Exception as e:
        logger.error("File processing failed for %s: %s", file_id, e)
        await db.files.update_one(
            {"id": file_id},
            {"$set": {"status": "error", "error_message": str(e)}},
        )
        file_doc["status"] = "error"
        file_doc["error_message"] = str(e)

    return file_doc


async def list_files(
    user_id: str,
    limit: int = 50,
    skip: int = 0,
) -> list[dict]:
    """List all files for a user."""
    db = get_db()

    cursor = (
        db.files.find({"user_id": user_id, "is_deleted": {"$ne": True}})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    return await cursor.to_list(length=limit)


async def get_file(file_id: str, user_id: str) -> dict | None:
    """Get file by ID for a specific user."""
    db = get_db()

    return await db.files.find_one(
        {
            "id": file_id,
            "user_id": user_id,
            "is_deleted": {"$ne": True},
        }
    )


async def delete_file(file_id: str, user_id: str) -> bool:
    """Soft delete a file and remove from Qdrant index."""
    db = get_db()

    # Find file
    file_doc = await db.files.find_one(
        {
            "id": file_id,
            "user_id": user_id,
            "is_deleted": {"$ne": True},
        }
    )

    if not file_doc:
        return False

    # Soft delete in DB
    await db.files.update_one(
        {"id": file_id},
        {"$set": {"is_deleted": True, "deleted_at": datetime.utcnow()}},
    )

    # Remove from Qdrant index
    await processor.delete_document_from_index(file_id, user_id)

    # Optionally: Delete physical file
    storage_path = file_doc.get("storage_path")
    if storage_path:
        try:
            Path(storage_path).unlink(missing_ok=True)
            logger.info("Deleted file from disk: %s", storage_path)
        except Exception as e:
            logger.warning("Failed to delete file from disk: %s", e)

    return True
