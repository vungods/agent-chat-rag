"""Web Search pipeline - search-augmented chain."""

import logging
from collections.abc import AsyncGenerator
from datetime import datetime

from ..base import AbstractChain, ChainRequest
from ..prompts import WEBSEARCH_CONTEXT_TEMPLATE, WEBSEARCH_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class WebSearchChain(AbstractChain):
    """
    Web Search pipeline.

    Flow:
    1. Search web using configured provider
    2. Format search results
    3. Stream LLM response with search context
    """

    name = "websearch"
    description = "Web search with real-time information"
    prompt_hub_path = ""  # e.g., "myorg/websearch-prompt"

    def get_local_prompt_template(self) -> str:
        """Get local websearch prompt."""
        return WEBSEARCH_CONTEXT_TEMPLATE

    async def search_web(self, query: str, max_results: int = 5) -> str:
        """
        Search web and format results.

        Args:
            query: Search query
            max_results: Number of results

        Returns:
            Formatted search results string
        """
        try:
            from ...search import search_for_context

            context = await search_for_context(query, max_results=max_results)

            if not context:
                logger.info("[WebSearchChain] No results for query: %s", query[:50])
                return ""

            logger.info("[WebSearchChain] Got search results (%d chars)", len(context))
            return context

        except Exception as e:
            logger.error("[WebSearchChain] Search error: %s", e)
            return ""

    async def astream(self, request: ChainRequest) -> AsyncGenerator[str, None]:
        """
        Stream web search response.

        Args:
            request: ChainRequest with user message

        Yields:
            Response tokens
        """
        if not self.validate_request(request):
            yield "Invalid request. Please provide a message."
            return

        # Get search context (from request or search)
        context = request.context
        if not context:
            context = await self.search_web(request.user_message)

        if not context:
            yield "I couldn't find any relevant web search results for your question."
            return

        # Format system prompt
        system_prompt = WEBSEARCH_SYSTEM_PROMPT.format(
            current_date=datetime.now().strftime("%Y-%m-%d")
        )

        # Format user message with search results
        augmented_message = self.get_local_prompt_template().format(
            search_results=context,
            question=request.user_message,
        )

        # Build messages with limited history
        history = request.messages[-4:] if len(request.messages) > 4 else request.messages
        messages = self.format_messages(
            history=history,
            user_message=augmented_message,
            system_prompt=system_prompt,
        )

        logger.info("[WebSearchChain] Streaming response with %d chars context", len(context))

        # Stream from LLM
        async for chunk in self.llm.astream(messages):
            content = chunk.content if hasattr(chunk, "content") else str(chunk)
            if content:
                yield content
