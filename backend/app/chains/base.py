"""Abstract base class for all LangChain pipelines.

All pipelines (chat, RAG, websearch) inherit from AbstractChain.
Provides:
- Streaming support
- Prompt management (Hub + local fallback)
- Input validation
- Response formatting
"""

import logging
from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import PromptTemplate

logger = logging.getLogger(__name__)


@dataclass
class ChainRequest:
    """Input request for a chain."""

    user_message: str
    session_id: str
    user_id: str
    messages: list[dict] = field(default_factory=list)  # Chat history
    context: str | None = None  # RAG/search context
    metadata: dict = field(default_factory=dict)


@dataclass
class ChainResponse:
    """Response from a chain."""

    content: str
    chain_name: str
    success: bool = True
    tokens_used: int = 0
    metadata: dict = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)


class AbstractChain(ABC):
    """Abstract base class for all LangChain pipelines."""

    # Override in subclasses
    name: str = "base"
    description: str = ""
    prompt_hub_path: str = ""  # e.g., "myorg/chat-prompt"

    def __init__(self, llm=None):
        """
        Initialize chain with LLM.

        Args:
            llm: LangChain LLM instance (uses default if None)
        """
        self.llm = llm or self._get_default_llm()
        self._prompt_cache: PromptTemplate | None = None

    def _get_default_llm(self):
        """Get default LLM from factory."""
        from ..llm import get_llm

        return get_llm("openai")  # Already has streaming=True in factory

    @abstractmethod
    async def astream(self, request: ChainRequest) -> AsyncGenerator[str, None]:
        """
        Stream response tokens.

        Args:
            request: ChainRequest with user message and context

        Yields:
            Response tokens as strings
        """
        pass

    @abstractmethod
    def get_local_prompt_template(self) -> str:
        """
        Get local prompt template.
        Override in subclasses with default prompts.

        Returns:
            Prompt template string
        """
        pass

    def get_prompt(self) -> PromptTemplate:
        """
        Get prompt template - Hub first, local fallback.

        Returns:
            PromptTemplate instance
        """
        if self._prompt_cache:
            return self._prompt_cache

        # Try LangChain Hub first
        if self.prompt_hub_path:
            try:
                from langchain import hub

                prompt = hub.pull(self.prompt_hub_path)
                logger.info(
                    "Loaded prompt from Hub: %s (type: %s)",
                    self.prompt_hub_path,
                    type(prompt).__name__,
                )
                self._prompt_cache = prompt
                return prompt
            except Exception as e:
                logger.warning(
                    "Failed to load from Hub (%s): %s. Using local.", self.prompt_hub_path, e
                )

        # Fallback to local template
        local_template = self.get_local_prompt_template()
        self._prompt_cache = PromptTemplate.from_template(local_template)
        logger.info("Using local prompt template for: %s", self.name)
        return self._prompt_cache

    def format_messages(
        self,
        history: list[dict],
        user_message: str,
        system_prompt: str = None,
    ) -> list:
        """
        Convert message dicts to LangChain messages.

        Args:
            history: List of {role, content} dicts
            user_message: Current user message
            system_prompt: Optional system prompt

        Returns:
            List of LangChain message objects
        """
        messages = []

        # Add system prompt if provided
        if system_prompt:
            messages.append(SystemMessage(content=system_prompt))

        # Add history
        for msg in history:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                messages.append(SystemMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
            else:
                messages.append(HumanMessage(content=content))

        # Add current user message
        messages.append(HumanMessage(content=user_message))

        return messages

    def validate_request(self, request: ChainRequest) -> bool:
        """Validate chain request."""
        if not request.user_message:
            logger.warning("Empty user message in request")
            return False
        return True

    def test_hub_connection(self) -> dict:
        """Test LangChain Hub connection."""
        result = {
            "chain_name": self.name,
            "hub_path": self.prompt_hub_path,
            "success": False,
            "error": None,
        }

        if not self.prompt_hub_path:
            result["error"] = "No hub path configured"
            return result

        try:
            from langchain import hub

            prompt = hub.pull(self.prompt_hub_path)
            result["success"] = True
            result["prompt_type"] = type(prompt).__name__
            logger.info("Hub test OK for: %s", self.name)
        except Exception as e:
            result["error"] = str(e)
            logger.warning("Hub test failed for %s: %s", self.name, e)

        return result
