"""Chat pipeline - basic conversational chain."""

import logging
from collections.abc import AsyncGenerator
from datetime import datetime

from ..base import AbstractChain, ChainRequest
from ..prompts import CHAT_SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class ChatChain(AbstractChain):
    """Basic conversational chat pipeline (no tools)."""

    name = "chat"
    description = "Basic conversational AI without external tools"
    prompt_hub_path = ""  # e.g., "myorg/chat-prompt"

    def get_local_prompt_template(self) -> str:
        """Get local chat prompt."""
        return CHAT_SYSTEM_PROMPT

    async def astream(self, request: ChainRequest) -> AsyncGenerator[str, None]:
        """
        Stream chat response.

        Args:
            request: ChainRequest with user message and history

        Yields:
            Response tokens
        """
        if not self.validate_request(request):
            yield "Invalid request. Please provide a message."
            return

        # Format system prompt with current date
        system_prompt = self.get_local_prompt_template().format(
            current_date=datetime.now().strftime("%Y-%m-%d")
        )

        # Build messages
        messages = self.format_messages(
            history=request.messages,
            user_message=request.user_message,
            system_prompt=system_prompt,
        )

        logger.info("[ChatChain] Streaming response for: %s", request.user_message[:50])

        # Stream from LLM
        async for chunk in self.llm.astream(messages):
            content = chunk.content if hasattr(chunk, "content") else str(chunk)
            if content:
                yield content
