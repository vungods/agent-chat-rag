"""Anthropic Claude models provider."""

from collections.abc import Generator

import anthropic

from . import register_provider
from .base import BaseLLMProvider, ChatResponse, Message


@register_provider
class AnthropicProvider(BaseLLMProvider):
    """Anthropic Claude models provider."""

    provider_name = "anthropic"

    # Anthropic has different param names
    param_mapping = {
        "temperature": "temperature",
        "max_tokens": "max_tokens",  # Required in Anthropic
        "top_p": "top_p",
        "top_k": "top_k",
    }

    def __init__(self, api_key: str = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.client = anthropic.Anthropic(api_key=api_key)

    def _extract_system_message(self, messages: list[Message]):
        """
        Anthropic handles system message separately.
        Extract system message from message list.
        """
        system = None
        chat_messages = []

        for msg in messages:
            if msg.role == "system":
                system = msg.content
            else:
                chat_messages.append({"role": msg.role, "content": msg.content})

        return system, chat_messages

    def chat(
        self, messages: list[Message], model: str = "claude-3-5-sonnet-20241022", **kwargs
    ) -> ChatResponse:
        self.validate_messages(messages)

        system, chat_messages = self._extract_system_message(messages)
        params = self.map_params(kwargs)

        # Ensure max_tokens is always present (Anthropic required)
        if "max_tokens" not in params:
            params["max_tokens"] = 4096

        response = self.client.messages.create(
            model=model, system=system or "", messages=chat_messages, **params
        )

        return ChatResponse(
            content=response.content[0].text,
            model=model,
            usage={
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
            },
            raw_response=response,
        )

    def stream_chat(
        self, messages: list[Message], model: str = "claude-3-5-sonnet-20241022", **kwargs
    ) -> Generator[str, None, None]:
        self.validate_messages(messages)

        system, chat_messages = self._extract_system_message(messages)
        params = self.map_params(kwargs)

        if "max_tokens" not in params:
            params["max_tokens"] = 4096

        with self.client.messages.stream(
            model=model, system=system or "", messages=chat_messages, **params
        ) as stream:
            yield from stream.text_stream
