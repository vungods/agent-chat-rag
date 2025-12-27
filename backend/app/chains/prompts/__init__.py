"""Prompts package - Hub + local prompt management."""

from .manager import PromptManager, get_prompt_manager
from .templates import (
    CHAT_SYSTEM_PROMPT,
    RAG_CONTEXT_TEMPLATE,
    RAG_SYSTEM_PROMPT,
    WEBSEARCH_CONTEXT_TEMPLATE,
    WEBSEARCH_SYSTEM_PROMPT,
)

__all__ = [
    "PromptManager",
    "get_prompt_manager",
    "CHAT_SYSTEM_PROMPT",
    "RAG_SYSTEM_PROMPT",
    "RAG_CONTEXT_TEMPLATE",
    "WEBSEARCH_SYSTEM_PROMPT",
    "WEBSEARCH_CONTEXT_TEMPLATE",
]
