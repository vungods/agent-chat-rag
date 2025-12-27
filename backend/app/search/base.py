"""Abstract base class for search providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SearchResult:
    """A single search result."""

    title: str
    snippet: str
    url: str
    score: float | None = None

    def to_context_string(self) -> str:
        """Format as context for LLM."""
        return f"**{self.title}**\n{self.snippet}\nSource: {self.url}"


class SearchProvider(ABC):
    """Abstract base class for search providers.

    Implement this to add new search providers (Tavily, SerpAPI, etc.)
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name for logging."""
        pass

    @abstractmethod
    async def search(
        self,
        query: str,
        max_results: int = 5,
    ) -> list[SearchResult]:
        """
        Perform web search.

        Args:
            query: Search query string
            max_results: Maximum number of results to return

        Returns:
            List of SearchResult objects
        """
        pass

    def format_results_for_context(self, results: list[SearchResult]) -> str:
        """Format search results as context for LLM."""
        if not results:
            return ""

        parts = [r.to_context_string() for r in results]
        return "\n\n---\n\n".join(parts)
