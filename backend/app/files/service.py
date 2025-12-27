"""Files service: upload, storage, processing with Docling."""

import logging
import os
from datetime import datetime

from ..db import get_db
from ..db.models import generate_id, not_deleted_filter, soft_delete_update

logger = logging.getLogger(__name__)

# Storage directory
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/tmp/uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


async def upload_file(
    user_id: str,
    filename: str,
    content_type: str,
    content: bytes,
) -> dict:
    """
    Upload a file and save to storage.

    1. Save file to disk
    2. Create file record in DB with status='processing'
    3. Process with Docling (sync for now, will be async worker later)
    4. Index to Qdrant
    """
    db = get_db()

    # Generate file ID
    file_id = generate_id()

    # Create user directory
    user_dir = os.path.join(UPLOAD_DIR, user_id)
    os.makedirs(user_dir, exist_ok=True)

    # Save file to disk
    file_path = os.path.join(user_dir, f"{file_id}_{filename}")
    with open(file_path, "wb") as f:
        f.write(content)

    # Create file record with processing status
    file_doc = {
        "id": file_id,
        "user_id": user_id,
        "filename": filename,
        "content_type": content_type,
        "size_bytes": len(content),
        "file_path": file_path,
        "status": "processing",
        "chunk_count": 0,
        "error_message": None,
        "created_at": datetime.utcnow(),
        "is_deleted": False,
        "deleted_at": None,
    }

    await db.files.insert_one(file_doc)
    logger.info("File uploaded: %s (%s) for user %s", file_id, filename, user_id)

    # Process and index (sync for now)
    try:
        from .processor import process_and_index_document

        chunk_count = await process_and_index_document(
            file_id=file_id,
            file_path=file_path,
            user_id=user_id,
            filename=filename,
        )

        # Update status to ready
        await db.files.update_one(
            {"id": file_id}, {"$set": {"status": "ready", "chunk_count": chunk_count}}
        )
        file_doc["status"] = "ready"
        file_doc["chunk_count"] = chunk_count

    except Exception as e:
        logger.exception("Failed to process file %s: %s", file_id, e)
        await db.files.update_one(
            {"id": file_id}, {"$set": {"status": "error", "error_message": str(e)}}
        )
        file_doc["status"] = "error"
        file_doc["error_message"] = str(e)

    return file_doc


async def list_files(user_id: str, limit: int = 50, skip: int = 0) -> list[dict]:
    """List all files for a user (excluding deleted)."""
    db = get_db()

    cursor = (
        db.files.find({"user_id": user_id, **not_deleted_filter()})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )

    return await cursor.to_list(length=limit)


async def get_file(file_id: str, user_id: str) -> dict | None:
    """Get file by ID (must belong to user)."""
    db = get_db()

    return await db.files.find_one({"id": file_id, "user_id": user_id, **not_deleted_filter()})


async def delete_file(file_id: str, user_id: str) -> bool:
    """Soft delete a file and remove from Qdrant."""
    db = get_db()

    # Check file exists and belongs to user
    file_doc = await db.files.find_one({"id": file_id, "user_id": user_id, **not_deleted_filter()})

    if not file_doc:
        return False

    # Remove from Qdrant
    try:
        from .processor import delete_document_from_index

        await delete_document_from_index(file_id, user_id)
    except Exception as e:
        logger.warning("Failed to remove from index: %s", e)

    # Soft delete in DB
    await db.files.update_one({"id": file_id}, soft_delete_update())

    logger.info("File deleted: %s", file_id)
    return True


async def get_files_for_search(user_id: str) -> list[dict]:
    """Get all ready files for a user (for RAG search)."""
    db = get_db()

    cursor = db.files.find({"user_id": user_id, "status": "ready", **not_deleted_filter()})

    return await cursor.to_list(length=100)
