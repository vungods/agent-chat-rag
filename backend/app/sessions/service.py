"""Session management service."""

from ..db import Message, Session, SessionCreate, SessionWithMessages, get_db
from ..db.models import not_deleted_filter, soft_delete_update
from ..errors import SessionNotFoundError
from ..utils import safe_execute


@safe_execute(reraise=True)
async def create_session(data: SessionCreate, user_id: str) -> Session:
    """Create a new session for user."""
    db = get_db()
    session = Session(metadata=data.metadata, user_id=user_id)

    await db.sessions.insert_one(session.model_dump())
    return session


@safe_execute(reraise=True)
async def list_sessions(user_id: str, limit: int = 50, skip: int = 0) -> list[Session]:
    """List user's sessions (excluding deleted), newest first."""
    db = get_db()

    cursor = (
        db.sessions.find({"user_id": user_id, **not_deleted_filter()})
        .sort("created_at", -1)
        .skip(skip)
        .limit(limit)
    )
    sessions = await cursor.to_list(length=limit)

    return [Session(**s) for s in sessions]


@safe_execute(reraise=True)
async def get_session(session_id: str, user_id: str) -> Session:
    """Get session by ID (must belong to user)."""
    db = get_db()

    session = await db.sessions.find_one(
        {"id": session_id, "user_id": user_id, **not_deleted_filter()}
    )
    if not session:
        raise SessionNotFoundError(session_id)

    return Session(**session)


async def get_session_internal(session_id: str) -> Session | None:
    """Get session by ID (internal use, no user check)."""
    db = get_db()

    session = await db.sessions.find_one({"id": session_id, **not_deleted_filter()})
    if not session:
        return None

    return Session(**session)


@safe_execute(reraise=True)
async def get_session_with_messages(
    session_id: str, user_id: str, message_limit: int = 100
) -> SessionWithMessages:
    """Get session with messages (must belong to user)."""
    db = get_db()

    session = await db.sessions.find_one(
        {"id": session_id, "user_id": user_id, **not_deleted_filter()}
    )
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
async def delete_session(session_id: str, user_id: str) -> bool:
    """Soft delete session (must belong to user)."""
    db = get_db()

    # Check session exists and belongs to user
    session = await db.sessions.find_one(
        {"id": session_id, "user_id": user_id, **not_deleted_filter()}
    )
    if not session:
        raise SessionNotFoundError(session_id)

    # Soft delete
    await db.messages.update_many({"session_id": session_id}, soft_delete_update())
    await db.files.update_many({"session_id": session_id}, soft_delete_update())
    await db.sessions.update_one({"id": session_id}, soft_delete_update())

    return True


@safe_execute(reraise=True)
async def clone_session(session_id: str, user_id: str) -> Session:
    """Clone session (must belong to user)."""
    db = get_db()

    original = await db.sessions.find_one(
        {"id": session_id, "user_id": user_id, **not_deleted_filter()}
    )
    if not original:
        raise SessionNotFoundError(session_id)

    # Create new session for same user
    new_session = Session(
        metadata={**original.get("metadata", {}), "cloned_from": session_id}, user_id=user_id
    )
    await db.sessions.insert_one(new_session.model_dump())

    # Clone messages
    cursor = db.messages.find({"session_id": session_id, **not_deleted_filter()})
    messages = await cursor.to_list(length=1000)

    if messages:
        new_messages = [
            Message(
                session_id=new_session.id,
                role=m["role"],
                content=m["content"],
                citations=m.get("citations", []),
                provider=m.get("provider"),
                model=m.get("model"),
            ).model_dump()
            for m in messages
        ]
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

    # Verify session exists (no user_id check - internal use from chat router)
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
    """Get recent messages for context."""
    db = get_db()

    cursor = (
        db.messages.find({"session_id": session_id, **not_deleted_filter()})
        .sort("created_at", -1)
        .limit(limit)
    )
    messages = await cursor.to_list(length=limit)

    return [Message(**m) for m in reversed(messages)]


async def verify_session_ownership(session_id: str, user_id: str) -> bool:
    """Verify user owns the session (for WebSocket auth)."""
    db = get_db()
    session = await db.sessions.find_one(
        {"id": session_id, "user_id": user_id, **not_deleted_filter()}
    )
    return session is not None
