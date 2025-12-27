"""
Chains module - LangChain pipeline architecture.

Provides abstract base class and tool-specific pipelines:
- ChatChain: Basic conversational AI
- RAGChain: Knowledge base with retrieval
- WebSearchChain: Web search augmented

Usage:
    from app.chains import get_chain, ChainRequest

    chain = get_chain("websearch")
    request = ChainRequest(
        user_message="What is FastAPI?",
        session_id="abc123",
        user_id="user-001",
    )

    async for token in chain.astream(request):
        print(token, end="")
"""

import logging

from .base import AbstractChain, ChainRequest, ChainResponse
from .pipelines import ChatChain, RAGChain, WebSearchChain
from .router import get_chain, list_chains, register_chain

logger = logging.getLogger(__name__)

__all__ = [
    # Base
    "AbstractChain",
    "ChainRequest",
    "ChainResponse",
    # Pipelines
    "ChatChain",
    "RAGChain",
    "WebSearchChain",
    # Router
    "get_chain",
    "list_chains",
    "register_chain",
]


def init_chains() -> None:
    """Initialize chains module and log status."""
    logger.info("=" * 50)
    logger.info("Initializing Chains Module")
    logger.info("=" * 50)
    logger.info("Available chains: %s", list_chains())
    logger.info("=" * 50)
