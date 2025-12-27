"""Session management REST API endpoints."""

from fastapi import APIRouter, Depends

from ..auth.deps import CurrentUser, get_current_user
from ..db import Session, SessionCreate, SessionWithMessages
from . import service

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("", response_model=Session)
async def create_session(
    data: SessionCreate = None,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Create a new session for current user."""
    if data is None:
        data = SessionCreate()
    return await service.create_session(data, user_id=current_user.id)


@router.get("", response_model=list[Session])
async def list_sessions(
    limit: int = 50,
    skip: int = 0,
    current_user: CurrentUser = Depends(get_current_user),
):
    """List current user's sessions, newest first."""
    return await service.list_sessions(user_id=current_user.id, limit=limit, skip=skip)


@router.get("/{session_id}", response_model=SessionWithMessages)
async def get_session(
    session_id: str,
    message_limit: int = 100,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Get session with messages (must own session)."""
    return await service.get_session_with_messages(
        session_id, user_id=current_user.id, message_limit=message_limit
    )


@router.delete("/{session_id}")
async def delete_session(
    session_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Delete session and all its data (must own session)."""
    await service.delete_session(session_id, user_id=current_user.id)
    return {"status": "deleted", "session_id": session_id}


@router.post("/{session_id}/clone", response_model=Session)
async def clone_session(
    session_id: str,
    current_user: CurrentUser = Depends(get_current_user),
):
    """Clone session with all messages (must own session)."""
    return await service.clone_session(session_id, user_id=current_user.id)
