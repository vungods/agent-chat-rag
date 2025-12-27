"""Factory for search providers."""

import logging
import os

from .base import SearchProvider, SearchResult
from .duckduckgo import DuckDuckGoProvider
from .serper import SerperProvider

logger = logging.getLogger(__name__)

# Registry of available providers
_PROVIDERS: dict[str, type[SearchProvider]] = {
    "duckduckgo": DuckDuckGoProvider,
    "serper": SerperProvider,
}

# Default provider
DEFAULT_PROVIDER = os.environ.get("SEARCH_PROVIDER", "duckduckgo")

# Cached provider instance
_provider_instance: SearchProvider | None = None


def register_provider(name: str, provider_class: type[SearchProvider]) -> None:
    """Register a new search provider."""
    _PROVIDERS[name] = provider_class
    logger.info("Registered search provider: %s", name)


def get_search_provider(name: str = None) -> SearchProvider:
    """
    Get a search provider by name.

    Args:
        name: Provider name (default: from env or 'duckduckgo')

    Returns:
        SearchProvider instance

    Raises:
        ValueError: If provider not found
    """
    global _provider_instance

    provider_name = name or DEFAULT_PROVIDER

    if provider_name not in _PROVIDERS:
        raise ValueError(
            f"Unknown search provider: {provider_name}. Available: {list(_PROVIDERS.keys())}"
        )

    # Return cached instance if same provider
    if _provider_instance and _provider_instance.name == provider_name:
        return _provider_instance

    _provider_instance = _PROVIDERS[provider_name]()
    return _provider_instance


async def search(
    query: str,
    max_results: int = 5,
    provider_name: str = None,
) -> list[SearchResult]:
    """
    Convenience function to perform web search.

    Args:
        query: Search query
        max_results: Max results to return
        provider_name: Optional provider name

    Returns:
        List of SearchResult
    """
    provider = get_search_provider(provider_name)
    return await provider.search(query, max_results)


async def search_for_context(
    query: str,
    max_results: int = 5,
    provider_name: str = None,
) -> str:
    """
    Search and format results as context for LLM.

    Returns:
        Formatted string for LLM context
    """
    provider = get_search_provider(provider_name)
    results = await provider.search(query, max_results)
    return provider.format_results_for_context(results)
