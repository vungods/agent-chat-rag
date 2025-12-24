"""OpenAI GPT models provider."""

from collections.abc import Generator

from openai import OpenAI

from . import register_provider
from .base import BaseLLMProvider, ChatResponse, Message


@register_provider
class OpenAIProvider(BaseLLMProvider):
    """OpenAI GPT models provider."""

    provider_name = "openai"

    param_mapping = {
        "temperature": "temperature",
        "max_tokens": "max_tokens",
        "top_p": "top_p",
        "frequency_penalty": "frequency_penalty",
        "presence_penalty": "presence_penalty",
    }

    def __init__(self, api_key: str = None, **kwargs):
        super().__init__(api_key, **kwargs)
        self.client = OpenAI(api_key=api_key)

    def chat(self, messages: list[Message], model: str = "gpt-4o-mini", **kwargs) -> ChatResponse:
        self.validate_messages(messages)

        # Convert Message objects to dicts
        msg_dicts = [{"role": m.role, "content": m.content} for m in messages]

        # Map params
        params = self.map_params(kwargs)

        response = self.client.chat.completions.create(model=model, messages=msg_dicts, **params)

        return ChatResponse(
            content=response.choices[0].message.content,
            model=model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
            },
            raw_response=response,
        )

    def stream_chat(
        self, messages: list[Message], model: str = "gpt-4o-mini", **kwargs
    ) -> Generator[str, None, None]:
        self.validate_messages(messages)

        msg_dicts = [{"role": m.role, "content": m.content} for m in messages]
        params = self.map_params(kwargs)

        stream = self.client.chat.completions.create(
            model=model, messages=msg_dicts, stream=True, **params
        )

        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
