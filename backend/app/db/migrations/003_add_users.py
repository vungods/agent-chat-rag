"""
Add users collection and user_id to sessions/files.

Creates:
- users collection with email, password_hash, role
- Demo user: demo@example.com / demo123
- Adds user_id field to sessions and files
"""

from datetime import datetime

import bcrypt
from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "003_add_users"
DESCRIPTION = "Add users collection and user_id to sessions/files"

# Demo user credentials
DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo123"
DEMO_NAME = "Demo User"


def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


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

    # Create demo user if not exists
    existing_demo = await db.users.find_one({"email": DEMO_EMAIL})
    if not existing_demo:
        demo_user = {
            "id": "demo-user-001",
            "email": DEMO_EMAIL,
            "password_hash": hash_password(DEMO_PASSWORD),
            "name": DEMO_NAME,
            "role": "user",
            "created_at": datetime.utcnow(),
            "is_deleted": False,
            "deleted_at": None,
        }
        await db.users.insert_one(demo_user)

    # Add user_id to existing sessions (assign to demo user)
    await db.sessions.update_many(
        {"user_id": {"$exists": False}},
        {"$set": {"user_id": "demo-user-001"}},
    )

    # Add user_id to existing files (assign to demo user)
    await db.files.update_many(
        {"user_id": {"$exists": False}},
        {"$set": {"user_id": "demo-user-001"}},
    )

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

    # Remove user_id field from sessions and files
    await db.sessions.update_many({}, {"$unset": {"user_id": ""}})
    await db.files.update_many({}, {"$unset": {"user_id": ""}})

    # Note: We don't drop users collection to preserve data
