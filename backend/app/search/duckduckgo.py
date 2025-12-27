"""DuckDuckGo search provider implementation with content extraction."""

import logging

from .base import SearchProvider, SearchResult
from .extractor import fetch_multiple_urls

logger = logging.getLogger(__name__)


class DuckDuckGoProvider(SearchProvider):
    """DuckDuckGo search provider with URL content extraction."""

    def __init__(self, extract_content: bool = True, max_extract_urls: int = 5):
        """
        Args:
            extract_content: If True, fetch and extract content from top URLs
            max_extract_urls: Number of URLs to extract content from
        """
        self.extract_content = extract_content
        self.max_extract_urls = max_extract_urls

    @property
    def name(self) -> str:
        return "duckduckgo"

    async def search(
        self,
        query: str,
        max_results: int = 5,
    ) -> list[SearchResult]:
        """Search using DuckDuckGo and optionally extract page content."""
        try:
            from ddgs import DDGS

            # Search with DuckDuckGo
            with DDGS() as ddgs:
                raw_results = list(
                    ddgs.text(query, region="wt-wt", safesearch="moderate", max_results=max_results)
                )

                if not raw_results:
                    logger.warning("DuckDuckGo returned no results for: %s", query[:50])
                    return []

            # Build initial results with snippets
            results = []
            urls = []

            for r in raw_results:
                if r.get("title") and r.get("body"):
                    results.append(
                        SearchResult(
                            title=r.get("title", ""),
                            snippet=r.get("body", ""),
                            url=r.get("href", ""),
                        )
                    )
                    urls.append(r.get("href", ""))

            logger.info("DuckDuckGo returned %d results for: %s", len(results), query[:50])

            # Optionally extract full content from top URLs
            if self.extract_content and urls:
                try:
                    extracted = await fetch_multiple_urls(urls, self.max_extract_urls)

                    # Merge extracted content into results
                    url_to_content = {e["url"]: e["content"] for e in extracted}

                    for result in results:
                        if result.url in url_to_content:
                            # Replace snippet with full content
                            result.snippet = url_to_content[result.url]

                except Exception as e:
                    logger.warning("Content extraction failed: %s", e)

            return results

        except ImportError:
            logger.error("ddgs not installed. Run: pip install ddgs")
            return []
        except Exception as e:
            logger.error("DuckDuckGo search failed: %s", e)
            return []
