"""Chat service: orchestrates LLM calls with context."""

from collections.abc import AsyncGenerator

from ..core.llm import stream_llm
from ..sessions import service as session_service
from . import constants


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
) -> AsyncGenerator[str, None]:
    """
    Stream chat response from LLM using LangChain.

    1. Save user message
    2. Build context from history
    3. Stream response via LangChain
    4. Yield chunks
    5. Save complete assistant message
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

    # Build context
    context = await build_context(session_id)

    # Add current user message
    context.append({"role": "user", "content": user_message})

    # Determine model from constants if not specified
    if model is None:
        if provider_name == "openai":
            model = constants.OPENAI_DEFAULT_MODEL
        else:
            model = constants.ANTHROPIC_DEFAULT_MODEL

    # Get temperature from constants
    if provider_name == "openai":
        temperature = constants.OPENAI_TEMPERATURE
    else:
        temperature = constants.ANTHROPIC_TEMPERATURE

    # Stream response using LangChain
    full_response = ""
    for chunk in stream_llm(provider_name, context, model=model, temperature=temperature):
        content = chunk.content if hasattr(chunk, "content") else str(chunk)
        if content:
            full_response += content
            yield content

    # Save assistant message
    await session_service.add_message(
        session_id=session_id,
        role="assistant",
        content=full_response,
        provider=provider_name,
        model=model,
    )
