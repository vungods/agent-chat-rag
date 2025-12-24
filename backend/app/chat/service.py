"""Chat service: orchestrates LLM calls with context."""

import os
from collections.abc import AsyncGenerator

from ..providers import Message as LLMMessage
from ..providers import get_provider
from ..sessions import service as session_service
from . import constants


async def build_context(session_id: str) -> list[LLMMessage]:
    """Build conversation context from recent messages."""
    messages = await session_service.get_recent_messages(
        session_id, limit=constants.MAX_HISTORY_MESSAGES
    )
    return [LLMMessage(role=m.role, content=m.content) for m in messages]


async def stream_chat_response(
    session_id: str,
    user_message: str,
    provider_name: str = None,
    model: str = None,
) -> AsyncGenerator[str, None]:
    """
    Stream chat response from LLM.

    1. Save user message
    2. Build context from history
    3. Call LLM provider with streaming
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
    context.append(LLMMessage(role="user", content=user_message))

    # Get API key from standard env vars
    env_var_map = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
    api_key = os.environ.get(env_var_map.get(provider_name, ""), "")
    provider = get_provider(provider_name, api_key=api_key)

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

    # Stream response
    full_response = ""
    for chunk in provider.stream_chat(context, model=model, temperature=temperature):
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
