"""Chat service: orchestrates LLM calls using chain pipelines.

Refactored to use chains module for cleaner architecture.
"""

import logging
from collections.abc import AsyncGenerator
from typing import Literal

from ..chains import ChainRequest, get_chain
from ..sessions import service as session_service
from . import constants

logger = logging.getLogger(__name__)

# Tool types
ToolType = Literal["none", "websearch", "knowledge"]


async def build_context(session_id: str) -> list[dict]:
    """Build conversation context from recent messages."""
    messages = await session_service.get_recent_messages(
        session_id, limit=constants.MAX_HISTORY_MESSAGES
    )
    return [{"role": m.role, "content": m.content} for m in messages]


async def stream_chat_response(
    session_id: str,
    user_message: str,
    provider_name: str = None,
    model: str = None,
    tool: ToolType = "none",
) -> AsyncGenerator[str, None]:
    """
    Stream chat response using chain pipelines.

    Flow:
    1. Save user message
    2. Get appropriate chain based on tool
    3. Build request with history
    4. Stream via chain
    5. Save assistant response
    """
    # Use default provider if not specified
    if provider_name is None:
        provider_name = constants.DEFAULT_PROVIDER

    # Save user message
    await session_service.add_message(
        session_id=session_id,
        role="user",
        content=user_message,
    )

    # Get session info
    session = await session_service.get_session_internal(session_id)
    user_id = session.user_id if session else "demo-user-001"

    # Build message history
    messages = await build_context(session_id)

    # Get appropriate chain based on tool selection with specified provider
    chain = get_chain(tool, provider=provider_name, model=model)

    logger.info("=" * 60)
    logger.info("[Chat] Using chain: %s for tool: %s", chain.name, tool)
    logger.info("[Chat] User: %s", user_message[:100])
    logger.info("=" * 60)

    # Build chain request
    request = ChainRequest(
        user_message=user_message,
        session_id=session_id,
        user_id=user_id,
        messages=messages,
        metadata={
            "provider": provider_name,
            "model": model,
        },
    )

    # Stream response from chain
    full_response = ""
    async for chunk in chain.astream(request):
        full_response += chunk
        yield chunk

    # Save assistant message
    await session_service.add_message(
        session_id=session_id,
        role="assistant",
        content=full_response,
        provider=provider_name,
        model=model,
    )

    logger.info("[Chat] Response complete (%d chars)", len(full_response))


# Legacy functions (for backward compatibility)
async def search_knowledge_base(user_id: str, query: str) -> str:
    """Search user's knowledge base documents."""
    try:
        from ..files.processor import search_user_documents

        results = await search_user_documents(
            user_id=user_id,
            query=query,
            top_k=5,
        )

        if not results:
            return ""

        context_parts = []
        for r in results:
            context_parts.append(f"[{r['filename']}]:\n{r['text']}")

        return "\n\n---\n\n".join(context_parts)

    except Exception as e:
        logger.warning("Knowledge search failed: %s", e)
        return ""


async def web_search(query: str) -> str:
    """Perform web search using abstract search module."""
    try:
        from ..search.factory import search_for_context

        return await search_for_context(query, max_results=5)
    except Exception as e:
        logger.warning("Web search failed: %s", e)
        return ""
