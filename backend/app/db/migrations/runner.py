"""
Migration runner with version tracking.

Usage:
    python -m app.db.migrations.runner migrate    # Apply all pending migrations
    python -m app.db.migrations.runner rollback   # Rollback last migration
    python -m app.db.migrations.runner status     # Show migration status
"""

import asyncio
import importlib
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

# Migration history collection
MIGRATION_COLLECTION = "_migrations"


async def get_applied_migrations(db: AsyncIOMotorDatabase) -> list[str]:
    """Get list of applied migration IDs."""
    cursor = db[MIGRATION_COLLECTION].find({}, {"migration_id": 1}).sort("applied_at", 1)
    return [doc["migration_id"] async for doc in cursor]


async def mark_migration_applied(db: AsyncIOMotorDatabase, migration_id: str, description: str):
    """Record that a migration was applied."""
    await db[MIGRATION_COLLECTION].insert_one(
        {
            "migration_id": migration_id,
            "description": description,
            "applied_at": datetime.utcnow(),
        }
    )


async def mark_migration_rolled_back(db: AsyncIOMotorDatabase, migration_id: str):
    """Remove migration from history (rollback)."""
    await db[MIGRATION_COLLECTION].delete_one({"migration_id": migration_id})


def discover_migrations() -> list[str]:
    """Discover all migration files in order."""
    migrations_dir = Path(__file__).parent
    migration_files = sorted(f.stem for f in migrations_dir.glob("[0-9][0-9][0-9]_*.py"))
    return migration_files


def load_migration(name: str):
    """Load a migration module."""
    return importlib.import_module(f".{name}", package="app.db.migrations")


async def run_migrations(db: AsyncIOMotorDatabase) -> list[str]:
    """Run all pending migrations."""
    applied = await get_applied_migrations(db)
    all_migrations = discover_migrations()
    pending = [m for m in all_migrations if m not in applied]

    if not pending:
        logger.info("No pending migrations")
        return []

    results = []
    for name in pending:
        logger.info(f"Applying migration: {name}")
        module = load_migration(name)

        try:
            await module.up(db)
            await mark_migration_applied(db, name, getattr(module, "DESCRIPTION", ""))
            results.append(name)
            logger.info(f"✓ Applied: {name}")
        except Exception as e:
            logger.error(f"✗ Failed: {name} - {e}")
            raise

    return results


async def rollback_migration(
    db: AsyncIOMotorDatabase, migration_id: str | None = None
) -> str | None:
    """Rollback the last migration or a specific one."""
    applied = await get_applied_migrations(db)

    if not applied:
        logger.info("No migrations to rollback")
        return None

    target = migration_id or applied[-1]
    if target not in applied:
        logger.error(f"Migration {target} not found in history")
        return None

    logger.info(f"Rolling back: {target}")
    module = load_migration(target)

    try:
        await module.down(db)
        await mark_migration_rolled_back(db, target)
        logger.info(f"✓ Rolled back: {target}")
        return target
    except Exception as e:
        logger.error(f"✗ Rollback failed: {target} - {e}")
        raise


async def get_migration_status(db: AsyncIOMotorDatabase) -> dict:
    """Get migration status."""
    applied = await get_applied_migrations(db)
    all_migrations = discover_migrations()
    pending = [m for m in all_migrations if m not in applied]

    return {
        "applied": applied,
        "pending": pending,
        "total": len(all_migrations),
    }


# CLI entry point
async def main():
    """
    CLI for migration management.

    Usage:
        APP=chatbot ENV=local python -m app.db.migrations.runner migrate
        APP=chatbot ENV=staging python -m app.db.migrations.runner status
    """
    from ..connection import close_db, connect_db

    # Log environment info
    app = os.environ.get("APP", "chatbot")
    env = os.environ.get("ENV", "local")
    print(f"[{app}_{env}] Migration runner")

    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    command = sys.argv[1]
    db = await connect_db()

    try:
        if command == "migrate":
            applied = await run_migrations(db)
            print(f"Applied {len(applied)} migration(s)")

        elif command == "rollback":
            target = sys.argv[2] if len(sys.argv) > 2 else None
            rolled_back = await rollback_migration(db, target)
            if rolled_back:
                print(f"Rolled back: {rolled_back}")

        elif command == "status":
            status = await get_migration_status(db)
            print(f"Applied: {len(status['applied'])}/{status['total']}")
            for m in status["applied"]:
                print(f"  ✓ {m}")
            for m in status["pending"]:
                print(f"  ○ {m}")

        else:
            print(f"Unknown command: {command}")
            print(__doc__)
            sys.exit(1)

    finally:
        await close_db()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
