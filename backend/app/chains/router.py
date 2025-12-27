"""Chain Router - routes to appropriate pipeline based on tool selection."""

import logging
from typing import Literal

from .base import AbstractChain
from .pipelines import ChatChain, RAGChain, WebSearchChain

logger = logging.getLogger(__name__)

# Tool type
ToolType = Literal["none", "knowledge", "websearch"]

# Chain registry
_CHAINS: dict[str, type[AbstractChain]] = {
    "none": ChatChain,
    "chat": ChatChain,
    "knowledge": RAGChain,
    "rag": RAGChain,
    "websearch": WebSearchChain,
    "search": WebSearchChain,
}


def get_chain(tool: ToolType) -> AbstractChain:
    """
    Get appropriate chain for tool selection.

    Args:
        tool: Tool type ("none", "knowledge", "websearch")

    Returns:
        Chain instance
    """
    chain_class = _CHAINS.get(tool, ChatChain)
    chain = chain_class()

    logger.info("[Router] Selected chain: %s for tool: %s", chain.name, tool)
    return chain


def register_chain(name: str, chain_class: type[AbstractChain]) -> None:
    """Register a new chain type."""
    _CHAINS[name] = chain_class
    logger.info("Registered chain: %s", name)


def list_chains() -> list[str]:
    """List available chain names."""
    return list(_CHAINS.keys())
