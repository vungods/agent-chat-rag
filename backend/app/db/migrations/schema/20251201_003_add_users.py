"""
Add users collection and user_id to sessions/files.

Creates:
- users collection
- Indexes on users (id, email, is_deleted)
- user_id field to sessions and files
"""

from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "20251201_003_add_users"
DESCRIPTION = "Add users collection and user_id references to sessions/files"


async def up(db: AsyncIOMotorDatabase):
    """Apply migration: create users collection and add user_id references."""
    existing = await db.list_collection_names()

    # Create users collection
    if "users" not in existing:
        await db.create_collection("users")

    # Create indexes for users
    await db.users.create_index("id", unique=True, name="idx_users_id")
    await db.users.create_index("email", unique=True, name="idx_users_email")
    await db.users.create_index("is_deleted", name="idx_users_is_deleted")

    # Create indexes for user_id in sessions and files
    await db.sessions.create_index("user_id", name="idx_sessions_user_id")
    await db.files.create_index("user_id", name="idx_files_user_id")


async def down(db: AsyncIOMotorDatabase):
    """Rollback migration: remove user references."""
    # Drop indexes
    for collection_name in ["sessions", "files"]:
        try:
            await db[collection_name].drop_index(f"idx_{collection_name}_user_id")
        except Exception:
            pass

    try:
        await db.users.drop_index("idx_users_id")
        await db.users.drop_index("idx_users_email")
        await db.users.drop_index("idx_users_is_deleted")
    except Exception:
        pass

    # Note: We don't drop users collection to preserve data
