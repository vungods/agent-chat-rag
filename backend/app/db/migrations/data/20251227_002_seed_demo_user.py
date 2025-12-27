"""
Seed demo user account.

Creates demo user for testing:
- Email: demo@example.com
- Password: demo123
"""

from datetime import datetime

import bcrypt
from motor.motor_asyncio import AsyncIOMotorDatabase

MIGRATION_ID = "20251227_002_seed_demo_user"
DESCRIPTION = "Create demo user for testing (demo@example.com / demo123)"

# Demo user credentials
DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo123"
DEMO_NAME = "Demo User"


def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


async def up(db: AsyncIOMotorDatabase):
    """Apply migration: create demo user."""
    # Check if demo user exists
    existing_demo = await db.users.find_one({"email": DEMO_EMAIL})
    if existing_demo:
        print("  ⚠️  Demo user already exists, skipping")
        return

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
    print(f"  ✓ Created demo user: {DEMO_EMAIL} / {DEMO_PASSWORD}")

    # Assign orphan sessions/files to demo user
    sessions_result = await db.sessions.update_many(
        {"user_id": {"$exists": False}},
        {"$set": {"user_id": "demo-user-001"}},
    )
    if sessions_result.modified_count > 0:
        print(f"  ✓ Assigned {sessions_result.modified_count} orphan sessions to demo user")

    files_result = await db.files.update_many(
        {"user_id": {"$exists": False}},
        {"$set": {"user_id": "demo-user-001"}},
    )
    if files_result.modified_count > 0:
        print(f"  ✓ Assigned {files_result.modified_count} orphan files to demo user")


async def down(db: AsyncIOMotorDatabase):
    """Rollback migration: remove demo user."""
    result = await db.users.delete_one({"email": DEMO_EMAIL})
    if result.deleted_count > 0:
        print(f"  ✓ Deleted demo user: {DEMO_EMAIL}")

    # Remove user_id from sessions/files assigned to demo user
    await db.sessions.update_many(
        {"user_id": "demo-user-001"},
        {"$unset": {"user_id": ""}},
    )
    await db.files.update_many(
        {"user_id": "demo-user-001"},
        {"$unset": {"user_id": ""}},
    )
