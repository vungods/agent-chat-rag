"""Search module with abstract interface for multiple providers."""

import logging
import os

from .base import SearchProvider, SearchResult
from .factory import get_search_provider, search, search_for_context

logger = logging.getLogger(__name__)

__all__ = ["SearchProvider", "SearchResult", "get_search_provider", "search", "search_for_context"]


def init_search() -> None:
    """Initialize search module and log provider status."""
    provider_name = os.environ.get("SEARCH_PROVIDER", "duckduckgo")

    logger.info("=" * 50)
    logger.info("Initializing Search Module")
    logger.info("=" * 50)

    try:
        provider = get_search_provider(provider_name)
        logger.info("✅ Search provider: %s", provider.name)

        # Check Serper API key if using serper
        if provider.name == "serper":
            api_key = os.environ.get("SERPER_API_KEY", "")
            if api_key:
                masked_key = api_key[:8] + "..." + api_key[-4:] if len(api_key) > 12 else "***"
                logger.info("✅ SERPER_API_KEY: %s", masked_key)
            else:
                logger.warning("⚠️  SERPER_API_KEY not set! Serper searches will fail.")

    except Exception as e:
        logger.error("❌ Search provider initialization failed: %s", e)
        logger.info("Falling back to duckduckgo...")

    logger.info("=" * 50)
