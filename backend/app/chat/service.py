"""Chat service: orchestrates LLM calls with context."""

from collections.abc import AsyncGenerator

from ..config import config
from ..providers import Message as LLMMessage
from ..providers import get_provider
from ..sessions import service as session_service


async def build_context(session_id: str) -> list[LLMMessage]:
    """Build conversation context from recent messages."""
    messages = await session_service.get_recent_messages(session_id, limit=20)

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
        provider_name = config.get("chat.default_provider", "openai")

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

    # Get API key from config
    api_key = config.get(f"chat.{provider_name}.api_key", "")
    provider = get_provider(provider_name, api_key=api_key)

    # Determine model from config if not specified
    if model is None:
        model = config.get(f"chat.{provider_name}.default_model")
        if model is None:
            model = "gpt-4o-mini" if provider_name == "openai" else "claude-3-5-sonnet-20241022"

    # Get temperature from config
    temperature = config.get(f"chat.{provider_name}.temperature", 0.7)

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
