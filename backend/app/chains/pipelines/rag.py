"""RAG pipeline - Knowledge Base chain with retrieval."""

import logging
from collections.abc import AsyncGenerator
from datetime import datetime

from ..base import AbstractChain, ChainRequest
from ..prompts import RAG_CONTEXT_TEMPLATE, RAG_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class RAGChain(AbstractChain):
    """
    Knowledge Base (RAG) pipeline.

    Flow:
    1. Retrieve relevant docs from vector store
    2. Format context
    3. Stream LLM response with RAG prompt
    """

    name = "rag"
    description = "Knowledge Base search with RAG"
    prompt_hub_path = ""  # e.g., "myorg/rag-prompt"

    def get_local_prompt_template(self) -> str:
        """Get local RAG prompt."""
        return RAG_CONTEXT_TEMPLATE

    async def retrieve_context(self, user_id: str, query: str, top_k: int = 5) -> str:
        """
        Retrieve relevant documents from knowledge base.

        Args:
            user_id: User ID for filtering
            query: Search query
            top_k: Number of results

        Returns:
            Formatted context string
        """
        try:
            from ...files.processor import search_user_documents

            results = await search_user_documents(
                user_id=user_id,
                query=query,
                top_k=top_k,
            )

            if not results:
                logger.info("[RAGChain] No documents found for query: %s", query[:50])
                return ""

            # Format results
            context_parts = []
            for i, result in enumerate(results, 1):
                score = result.get("score", 0)
                text = result.get("text", "")
                source = result.get("metadata", {}).get("file_name", "Unknown")

                context_parts.append(f"[{i}] (Score: {score:.2f}) Source: {source}\n{text}")

            context = "\n\n---\n\n".join(context_parts)
            logger.info("[RAGChain] Retrieved %d documents (%d chars)", len(results), len(context))
            return context

        except Exception as e:
            logger.error("[RAGChain] Retrieval error: %s", e)
            return ""

    async def astream(self, request: ChainRequest) -> AsyncGenerator[str, None]:
        """
        Stream RAG response.

        Args:
            request: ChainRequest with user message and context

        Yields:
            Response tokens
        """
        if not self.validate_request(request):
            yield "Invalid request. Please provide a message."
            return

        # Get context (from request or retrieve)
        context = request.context
        if not context:
            context = await self.retrieve_context(
                user_id=request.user_id,
                query=request.user_message,
            )

        if not context:
            yield "I couldn't find any relevant information in the knowledge base for your question."
            return

        # Format system prompt
        system_prompt = RAG_SYSTEM_PROMPT.format(current_date=datetime.now().strftime("%Y-%m-%d"))

        # Format user message with context
        augmented_message = self.get_local_prompt_template().format(
            context=context,
            question=request.user_message,
        )

        # Build messages (no history - focus on RAG context)
        messages = self.format_messages(
            history=[],  # RAG focuses on context, not history
            user_message=augmented_message,
            system_prompt=system_prompt,
        )

        logger.info("[RAGChain] Streaming response with %d chars context", len(context))

        # Stream from LLM
        async for chunk in self.llm.astream(messages):
            content = chunk.content if hasattr(chunk, "content") else str(chunk)
            if content:
                yield content
