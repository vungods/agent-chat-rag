"""
Add soft delete fields to all collections.

Adds:
- deleted_at: datetime | null (when record was soft deleted)
- is_deleted: bool (index for fast filtering)

All existing records will have is_deleted=false, deleted_at=null.
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "002_add_soft_delete"
DESCRIPTION = "Add soft delete fields (deleted_at, is_deleted) to all collections"


async def up(db: AsyncIOMotorDatabase):
    """Apply migration: add soft delete fields and indexes."""
    collections = ["sessions", "messages", "files"]

    for collection_name in collections:
        # Add is_deleted=false and deleted_at=null to all existing documents
        await db[collection_name].update_many(
            {"is_deleted": {"$exists": False}},
            {"$set": {"is_deleted": False, "deleted_at": None}},
        )

        # Create index for fast filtering of non-deleted records
        await db[collection_name].create_index(
            "is_deleted", name=f"idx_{collection_name}_is_deleted"
        )

        # Create index for deleted_at (for potential cleanup jobs)
        await db[collection_name].create_index(
            "deleted_at",
            name=f"idx_{collection_name}_deleted_at",
            sparse=True,  # Only index documents where deleted_at exists and is not null
        )


async def down(db: AsyncIOMotorDatabase):
    """Rollback migration: remove indexes and fields."""
    collections = ["sessions", "messages", "files"]

    for collection_name in collections:
        # Drop indexes
        try:
            await db[collection_name].drop_index(f"idx_{collection_name}_is_deleted")
        except Exception:
            pass

        try:
            await db[collection_name].drop_index(f"idx_{collection_name}_deleted_at")
        except Exception:
            pass

        # Remove fields from all documents
        await db[collection_name].update_many(
            {},
            {"$unset": {"is_deleted": "", "deleted_at": ""}},
        )
