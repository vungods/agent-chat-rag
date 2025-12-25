"""
Core module - shared services and utilities.

Exports:
    - Database: connect_db, close_db, get_db
    - Models: Session, Message, etc.
    - LLM: get_llm, stream_llm, list_providers
    - Embeddings: get_embeddings, embed_text, embed_texts
"""

# Database
from .database import close_db, connect_db, get_db

# Embeddings (LangChain)
from .embeddings import embed_text, embed_texts, get_embeddings

# LLM (LangChain)
from .llm import get_llm, list_providers, stream_llm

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
    # Database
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
    # LLM
    "get_llm",
    "stream_llm",
    "list_providers",
    # Embeddings
    "get_embeddings",
    "embed_text",
    "embed_texts",
]
