"""Session management REST API endpoints."""

from fastapi import APIRouter

from ..db import Session, SessionCreate, SessionWithMessages
from . import service

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=Session)
async def create_session(data: SessionCreate = None):
    """Create a new session."""
    if data is None:
        data = SessionCreate()
    return await service.create_session(data)


@router.get("", response_model=list[Session])
async def list_sessions(limit: int = 50, skip: int = 0):
    """List all sessions, newest first."""
    return await service.list_sessions(limit=limit, skip=skip)


@router.get("/{session_id}", response_model=SessionWithMessages)
async def get_session(session_id: str, message_limit: int = 100):
    """Get session with messages."""
    return await service.get_session_with_messages(session_id, message_limit)


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    """Delete session and all its data."""
    await service.delete_session(session_id)
    return {"status": "deleted", "session_id": session_id}


@router.post("/{session_id}/clone", response_model=Session)
async def clone_session(session_id: str):
    """Clone session with all messages."""
    return await service.clone_session(session_id)
