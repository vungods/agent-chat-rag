"""Session management service."""

from ..db import Message, Session, SessionCreate, SessionWithMessages, get_db
from ..db.models import not_deleted_filter, soft_delete_update
from ..errors import SessionNotFoundError
from ..utils import safe_execute


@safe_execute(reraise=True)
async def create_session(data: SessionCreate) -> Session:
    """Create a new session."""
    db = get_db()
    session = Session(metadata=data.metadata)

    await db.sessions.insert_one(session.model_dump())
    return session


@safe_execute(reraise=True)
async def list_sessions(limit: int = 50, skip: int = 0) -> list[Session]:
    """List all sessions (excluding deleted), newest first."""
    db = get_db()

    cursor = db.sessions.find(not_deleted_filter()).sort("created_at", -1).skip(skip).limit(limit)
    sessions = await cursor.to_list(length=limit)

    return [Session(**s) for s in sessions]


@safe_execute(reraise=True)
async def get_session(session_id: str) -> Session:
    """Get session by ID (excluding deleted)."""
    db = get_db()

    session = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not session:
        raise SessionNotFoundError(session_id)

    return Session(**session)


@safe_execute(reraise=True)
async def get_session_with_messages(
    session_id: str, message_limit: int = 100
) -> SessionWithMessages:
    """Get session with its messages (excluding deleted)."""
    db = get_db()

    session = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not session:
        raise SessionNotFoundError(session_id)

    cursor = (
        db.messages.find({"session_id": session_id, **not_deleted_filter()})
        .sort("created_at", 1)
        .limit(message_limit)
    )
    messages = await cursor.to_list(length=message_limit)

    return SessionWithMessages(**session, messages=[Message(**m) for m in messages])


@safe_execute(reraise=True)
async def delete_session(session_id: str) -> bool:
    """Soft delete session and all its messages/files."""
    db = get_db()

    # Check session exists and not already deleted
    session = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not session:
        raise SessionNotFoundError(session_id)

    # Soft delete in order: messages, files, session
    await db.messages.update_many({"session_id": session_id}, soft_delete_update())
    await db.files.update_many({"session_id": session_id}, soft_delete_update())
    await db.sessions.update_one({"id": session_id}, soft_delete_update())

    return True


@safe_execute(reraise=True)
async def clone_session(session_id: str) -> Session:
    """Clone session with all its messages (excluding deleted)."""
    db = get_db()

    # Get original session (not deleted)
    original = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not original:
        raise SessionNotFoundError(session_id)

    # Create new session
    new_session = Session(metadata={**original.get("metadata", {}), "cloned_from": session_id})
    await db.sessions.insert_one(new_session.model_dump())

    # Clone non-deleted messages
    cursor = db.messages.find({"session_id": session_id, **not_deleted_filter()})
    messages = await cursor.to_list(length=1000)

    if messages:
        new_messages = []
        for m in messages:
            new_msg = Message(
                session_id=new_session.id,
                role=m["role"],
                content=m["content"],
                citations=m.get("citations", []),
                provider=m.get("provider"),
                model=m.get("model"),
            )
            new_messages.append(new_msg.model_dump())

        await db.messages.insert_many(new_messages)

    return new_session


@safe_execute(reraise=True)
async def add_message(
    session_id: str,
    role: str,
    content: str,
    citations: list = None,
    provider: str = None,
    model: str = None,
) -> Message:
    """Add message to session."""
    db = get_db()

    # Verify session exists and not deleted
    session = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not session:
        raise SessionNotFoundError(session_id)

    message = Message(
        session_id=session_id,
        role=role,
        content=content,
        citations=citations or [],
        provider=provider,
        model=model,
    )

    await db.messages.insert_one(message.model_dump())
    return message


@safe_execute(reraise=True)
async def get_recent_messages(session_id: str, limit: int = 10) -> list[Message]:
    """Get recent messages for context (excluding deleted)."""
    db = get_db()

    cursor = (
        db.messages.find({"session_id": session_id, **not_deleted_filter()})
        .sort("created_at", -1)
        .limit(limit)
    )
    messages = await cursor.to_list(length=limit)

    # Reverse to get chronological order
    return [Message(**m) for m in reversed(messages)]
