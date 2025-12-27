"""
Migration runner with version tracking.

Supports two types of migrations:
- schema/: Structural changes (collections, indexes)
- data/: Data seeds and transformations

Usage:
    python -m app.db.migrations.runner migrate             # Apply all pending
    python -m app.db.migrations.runner migrate --type schema  # Schema only
    python -m app.db.migrations.runner migrate --type data    # Data only
    python -m app.db.migrations.runner rollback            # Rollback last
    python -m app.db.migrations.runner status              # Show status
"""

import argparse
import asyncio
import importlib
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Literal

from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)

# Migration history collection
MIGRATION_COLLECTION = "_migrations"

# Migration types
MigrationType = Literal["schema", "data", "all"]


async def get_applied_migrations(db: AsyncIOMotorDatabase) -> list[str]:
    """Get list of applied migration IDs."""
    cursor = db[MIGRATION_COLLECTION].find({}, {"migration_id": 1}).sort("applied_at", 1)
    return [doc["migration_id"] async for doc in cursor]


async def mark_migration_applied(
    db: AsyncIOMotorDatabase, migration_id: str, description: str, migration_type: str
):
    """Record that a migration was applied."""
    await db[MIGRATION_COLLECTION].insert_one(
        {
            "migration_id": migration_id,
            "description": description,
            "type": migration_type,
            "applied_at": datetime.utcnow(),
        }
    )


async def mark_migration_rolled_back(db: AsyncIOMotorDatabase, migration_id: str):
    """Remove migration from history (rollback)."""
    await db[MIGRATION_COLLECTION].delete_one({"migration_id": migration_id})


def discover_migrations(migration_type: MigrationType = "all") -> list[tuple[str, str]]:
    """
    Discover all migration files in order.

    Returns list of (type, name) tuples.
    """
    migrations_dir = Path(__file__).parent
    results = []

    # Determine which directories to scan
    dirs_to_scan = []
    if migration_type in ("all", "schema"):
        dirs_to_scan.append(("schema", migrations_dir / "schema"))
    if migration_type in ("all", "data"):
        dirs_to_scan.append(("data", migrations_dir / "data"))

    for mtype, mdir in dirs_to_scan:
        if mdir.exists():
            # Match YYYYMMDD_NNN_*.py pattern
            files = sorted(
                f.stem for f in mdir.glob("[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]_*.py")
            )
            for f in files:
                results.append((mtype, f))

    # Sort by filename (date-based naming ensures correct order)
    # Schema migrations run before data migrations on same date
    results.sort(key=lambda x: (x[1], 0 if x[0] == "schema" else 1))

    return results


def load_migration(migration_type: str, name: str):
    """Load a migration module."""
    return importlib.import_module(f".{migration_type}.{name}", package="app.db.migrations")


async def run_migrations(
    db: AsyncIOMotorDatabase, migration_type: MigrationType = "all"
) -> list[str]:
    """Run all pending migrations."""
    applied = await get_applied_migrations(db)
    all_migrations = discover_migrations(migration_type)
    pending = [(t, n) for t, n in all_migrations if n not in applied]

    if not pending:
        logger.info("No pending migrations")
        return []

    results = []
    for mtype, name in pending:
        logger.info(f"Applying [{mtype}] migration: {name}")
        module = load_migration(mtype, name)

        try:
            await module.up(db)
            await mark_migration_applied(db, name, getattr(module, "DESCRIPTION", ""), mtype)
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

    # Find migration type from history
    doc = await db[MIGRATION_COLLECTION].find_one({"migration_id": target})
    mtype = doc.get("type", "schema") if doc else "schema"

    logger.info(f"Rolling back [{mtype}]: {target}")
    module = load_migration(mtype, target)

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
    all_migrations = discover_migrations("all")
    all_names = [n for _, n in all_migrations]
    pending = [n for n in all_names if n not in applied]

    return {
        "applied": applied,
        "pending": pending,
        "total": len(all_migrations),
    }


# CLI entry point
async def main():
    """CLI for migration management."""
    from ..connection import close_db, connect_db

    parser = argparse.ArgumentParser(description="Database migration runner")
    parser.add_argument("command", choices=["migrate", "rollback", "status"])
    parser.add_argument("--type", choices=["schema", "data", "all"], default="all")
    parser.add_argument("--target", help="Specific migration to rollback")

    args = parser.parse_args()

    # Log environment info
    app = os.environ.get("APP", "chatbot")
    env = os.environ.get("ENV", "local")
    print(f"[{app}_{env}] Migration runner")

    db = await connect_db()

    try:
        if args.command == "migrate":
            applied = await run_migrations(db, args.type)
            print(f"Applied {len(applied)} migration(s)")

        elif args.command == "rollback":
            rolled_back = await rollback_migration(db, args.target)
            if rolled_back:
                print(f"Rolled back: {rolled_back}")

        elif args.command == "status":
            status = await get_migration_status(db)
            print(f"Applied: {len(status['applied'])}/{status['total']}")
            for m in status["applied"]:
                print(f"  ✓ {m}")
            for m in status["pending"]:
                print(f"  ○ {m}")

    finally:
        await close_db()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
