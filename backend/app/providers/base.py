"""
LLM Provider base classes and dataclasses.

Based on pattern from llm_provider_pattern.md
"""

from abc import ABC, abstractmethod
from collections.abc import Generator
from dataclasses import dataclass
from typing import Any


@dataclass
class Message:
    """Standard message structure for all providers."""

    role: str  # "system", "user", "assistant"
    content: str


@dataclass
class ChatResponse:
    """Standard response structure from LLM providers."""

    content: str
    model: str
    usage: dict[str, int] | None = None
    raw_response: Any | None = None


class BaseLLMProvider(ABC):
    """
    Abstract base class for all LLM providers.

    Each provider needs to implement:
    - provider_name: unique identifier
    - chat(): call API and return response
    - stream_chat(): call API and stream response
    """

    provider_name: str = "base"

    # Mapping from standard params to provider-specific params
    # Key: provider param name, Value: standard param name
    param_mapping: dict[str, str] = {
        "temperature": "temperature",
        "max_tokens": "max_tokens",
        "top_p": "top_p",
    }

    def __init__(self, api_key: str = None, **kwargs):
        self.api_key = api_key
        self.default_config = kwargs

    def map_params(self, config: dict[str, Any]) -> dict[str, Any]:
        """
        Map standard params to provider-specific format.
        Override this method if special handling is needed.
        """
        mapped = {}
        for provider_key, standard_key in self.param_mapping.items():
            if standard_key in config:
                mapped[provider_key] = config[standard_key]
        return mapped

    def validate_messages(self, messages: list[Message]) -> bool:
        """Validate message format before sending."""
        if not messages:
            raise ValueError("Messages cannot be empty")

        valid_roles = {"system", "user", "assistant"}
        for msg in messages:
            if msg.role not in valid_roles:
                raise ValueError(f"Invalid role: {msg.role}")
        return True

    @abstractmethod
    def chat(self, messages: list[Message], model: str = None, **kwargs) -> ChatResponse:
        """
        Send messages and receive response.

        Args:
            messages: List of messages
            model: Model name (each provider has different models)
            **kwargs: Params like temperature, max_tokens...

        Returns:
            ChatResponse with content and metadata
        """
        pass

    @abstractmethod
    def stream_chat(
        self, messages: list[Message], model: str = None, **kwargs
    ) -> Generator[str, None, None]:
        """
        Stream response from LLM.

        Yields:
            Each text chunk of the response
        """
        pass
