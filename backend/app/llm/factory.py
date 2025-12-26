"""LangChain LLM factory.

Provides unified interface for creating LLM instances.

Usage:
    from app.core.llm import get_llm, stream_llm

    llm = get_llm("openai")
    response = llm.invoke("Hello!")

    # Streaming
    for chunk in stream_llm("openai", "Hello!"):
        print(chunk.content)
"""

import os
from typing import Literal

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

# Available providers
ProviderName = Literal["openai", "anthropic"]


def get_llm(
    provider: ProviderName = "openai",
    model: str = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
    **kwargs,
) -> BaseChatModel:
    """
    Create a LangChain LLM instance.

    Args:
        provider: "openai" or "anthropic"
        model: Model name (uses default if None)
        temperature: Sampling temperature
        max_tokens: Max tokens in response
        **kwargs: Additional model config

    Returns:
        LangChain ChatModel instance
    """
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model or "gpt-4o-mini",
            api_key=os.environ.get("OPENAI_API_KEY"),
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

    elif provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model or "claude-3-5-sonnet-latest",
            api_key=os.environ.get("ANTHROPIC_API_KEY"),
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

    else:
        raise ValueError(f"Unknown provider: {provider}. Available: openai, anthropic")


def stream_llm(provider: ProviderName, messages: list, model: str = None, **kwargs):
    """
    Stream response from LLM.

    Args:
        provider: LLM provider name
        messages: List of messages (dicts with role/content)
        model: Model name
        **kwargs: LLM config

    Yields:
        Response chunks
    """
    llm = get_llm(provider, model=model, **kwargs)

    # Convert message dicts to LangChain messages
    lc_messages = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        if role == "system":
            lc_messages.append(SystemMessage(content=content))
        elif role == "assistant":
            lc_messages.append(AIMessage(content=content))
        else:
            lc_messages.append(HumanMessage(content=content))

    # Stream response
    yield from llm.stream(lc_messages)


def list_providers() -> list[str]:
    """List available LLM providers."""
    return ["openai", "anthropic"]
