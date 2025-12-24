"""
LLM Provider registry and factory.

Module này phải là leaf module - không import từ config hay db.
Các provider tự đăng ký qua @register_provider decorator.

Usage:
    from app.providers import get_provider, Message

    provider = get_provider("openai", api_key="sk-xxx")
    response = provider.chat([Message(role="user", content="Hello")])
"""

from .base import BaseLLMProvider, ChatResponse, Message

# Registry - empty at start, populated by @register_provider
PROVIDERS: dict[str, type[BaseLLMProvider]] = {}


def register_provider(provider_class: type[BaseLLMProvider]):
    """
    Decorator to register provider into registry.

    Example:
        @register_provider
        class OpenAIProvider(BaseLLMProvider):
            provider_name = "openai"
            ...
    """
    PROVIDERS[provider_class.provider_name] = provider_class
    return provider_class


def get_provider(provider_name: str, api_key: str = None, **kwargs) -> BaseLLMProvider:
    """
    Factory function to get provider instance.

    Args:
        provider_name: Provider name (openai, anthropic...)
        api_key: API key for the provider
        **kwargs: Additional config

    Returns:
        Instance of the provider

    Raises:
        ValueError: If provider is not registered
    """
    if provider_name not in PROVIDERS:
        available = ", ".join(PROVIDERS.keys()) or "none"
        raise ValueError(f"Unknown provider: {provider_name}. Available: {available}")

    return PROVIDERS[provider_name](api_key=api_key, **kwargs)


def list_providers() -> list[str]:
    """List all available provider names."""
    return list(PROVIDERS.keys())


# Import providers AFTER defining register_provider
# This triggers the @register_provider decorators
from .anthropic_provider import AnthropicProvider  # noqa: E402
from .openai_provider import OpenAIProvider  # noqa: E402

# Export public API
__all__ = [
    "BaseLLMProvider",
    "Message",
    "ChatResponse",
    "OpenAIProvider",
    "AnthropicProvider",
    "get_provider",
    "register_provider",
    "list_providers",
    "PROVIDERS",
]
