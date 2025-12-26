"""
Database module - MongoDB connection and models.

Exports:
    - Connection: connect_db, close_db, get_db
    - Models: Session, Message, FileMetadata, etc.
"""

# Connection
from .connection import close_db, connect_db, get_db

# Models
from .models import (
    Citation,
    FileMetadata,
    FileUpload,
    Message,
    MessageCreate,
    Session,
    SessionCreate,
    SessionWithMessages,
)

__all__ = [
    # Connection
    "connect_db",
    "close_db",
    "get_db",
    # Models
    "Session",
    "SessionCreate",
    "SessionWithMessages",
    "Message",
    "MessageCreate",
    "Citation",
    "FileMetadata",
    "FileUpload",
]
