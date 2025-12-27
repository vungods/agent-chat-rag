"""Serper.dev search provider implementation.

Serper.dev provides Google Search results via API.
Free tier: 2500 requests/month

Get API key at: https://serper.dev/

Set environment variable:
    SERPER_API_KEY=your_api_key
"""

import logging
import os

import httpx

from .base import SearchProvider, SearchResult
from .extractor import fetch_multiple_urls

logger = logging.getLogger(__name__)

SERPER_API_URL = "https://google.serper.dev/search"


class SerperProvider(SearchProvider):
    """Serper.dev search provider - Google Search results via API."""

    def __init__(
        self,
        extract_content: bool = False,  # Use Serper snippets by default (cleaner)
        max_extract_urls: int = 5,
        api_key: str = None,
    ):
        """
        Args:
            extract_content: If True, fetch and extract content from top URLs
                             Default False - use Serper snippets (cleaner, faster)
            max_extract_urls: Number of URLs to extract content from
            api_key: Serper API key (defaults to SERPER_API_KEY env var)
        """
        self.extract_content = extract_content
        self.max_extract_urls = max_extract_urls
        self.api_key = api_key or os.environ.get("SERPER_API_KEY")

        if not self.api_key:
            logger.warning("SERPER_API_KEY not set. Serper search will fail.")

    @property
    def name(self) -> str:
        return "serper"

    async def search(
        self,
        query: str,
        max_results: int = 5,
    ) -> list[SearchResult]:
        """Search using Serper.dev (Google Search API)."""
        if not self.api_key:
            logger.error("SERPER_API_KEY not configured")
            return []

        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.post(
                    SERPER_API_URL,
                    json={
                        "q": query,
                        "num": max_results,
                    },
                    headers={
                        "X-API-KEY": self.api_key,
                        "Content-Type": "application/json",
                    },
                )
                response.raise_for_status()
                data = response.json()

            # Parse organic results
            organic = data.get("organic", [])

            if not organic:
                logger.warning("Serper returned no results for: %s", query[:50])
                return []

            # Build results
            results = []
            urls = []

            for item in organic[:max_results]:
                results.append(
                    SearchResult(
                        title=item.get("title", ""),
                        snippet=item.get("snippet", ""),
                        url=item.get("link", ""),
                    )
                )
                urls.append(item.get("link", ""))

            logger.info("Serper returned %d results for: %s", len(results), query[:50])

            # Optionally extract full content from top URLs
            if self.extract_content and urls:
                try:
                    extracted = await fetch_multiple_urls(urls, self.max_extract_urls)
                    url_to_content = {e["url"]: e["content"] for e in extracted}

                    for result in results:
                        if result.url in url_to_content:
                            result.snippet = url_to_content[result.url]

                except Exception as e:
                    logger.warning("Content extraction failed: %s", e)

            return results

        except httpx.HTTPError as e:
            logger.error("Serper API error: %s", e)
            return []
        except Exception as e:
            logger.error("Serper search failed: %s", e)
            return []
