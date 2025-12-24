"""
Unit tests for LLM providers.

Tests:
- Provider registration
- Factory function
- Message/ChatResponse dataclasses
- Parameter mapping
"""

import pytest

from app.providers import (
    PROVIDERS,
    BaseLLMProvider,
    ChatResponse,
    Message,
    get_provider,
    list_providers,
    register_provider,
)


class TestProviderRegistry:
    """Test provider registry functionality."""

    @pytest.mark.unit
    def test_providers_registered(self):
        """Test that default providers are registered."""
        assert "openai" in PROVIDERS
        assert "anthropic" in PROVIDERS

    @pytest.mark.unit
    def test_list_providers(self):
        """Test listing available providers."""
        providers = list_providers()
        assert isinstance(providers, list)
        assert "openai" in providers
        assert "anthropic" in providers

    @pytest.mark.unit
    def test_get_provider_openai(self):
        """Test getting OpenAI provider instance."""
        provider = get_provider("openai", api_key="test-key")
        assert provider.provider_name == "openai"
        assert provider.api_key == "test-key"

    @pytest.mark.unit
    def test_get_provider_anthropic(self):
        """Test getting Anthropic provider instance."""
        provider = get_provider("anthropic", api_key="test-key")
        assert provider.provider_name == "anthropic"
        assert provider.api_key == "test-key"

    @pytest.mark.unit
    def test_get_provider_unknown(self):
        """Test error when requesting unknown provider."""
        with pytest.raises(ValueError) as exc_info:
            get_provider("unknown_provider")

        assert "Unknown provider" in str(exc_info.value)
        assert "openai" in str(exc_info.value)  # Should list available


class TestRegisterProviderDecorator:
    """Test @register_provider decorator."""

    @pytest.mark.unit
    def test_register_custom_provider(self):
        """Test registering a custom provider."""

        @register_provider
        class TestProvider(BaseLLMProvider):
            provider_name = "test_custom"

            def chat(self, messages, model=None, **kwargs):
                pass

            def stream_chat(self, messages, model=None, **kwargs):
                yield "test"

        assert "test_custom" in PROVIDERS
        provider = get_provider("test_custom")
        assert provider.provider_name == "test_custom"

        # Cleanup
        del PROVIDERS["test_custom"]


class TestMessageDataclass:
    """Test Message dataclass."""

    @pytest.mark.unit
    def test_create_message(self):
        """Test creating a message."""
        msg = Message(role="user", content="Hello")
        assert msg.role == "user"
        assert msg.content == "Hello"

    @pytest.mark.unit
    def test_message_roles(self):
        """Test different message roles."""
        for role in ["system", "user", "assistant"]:
            msg = Message(role=role, content="test")
            assert msg.role == role


class TestChatResponseDataclass:
    """Test ChatResponse dataclass."""

    @pytest.mark.unit
    def test_create_response(self):
        """Test creating a response."""
        resp = ChatResponse(
            content="Hello",
            model="gpt-4o-mini",
            usage={"prompt_tokens": 10, "completion_tokens": 5},
        )
        assert resp.content == "Hello"
        assert resp.model == "gpt-4o-mini"
        assert resp.usage["prompt_tokens"] == 10

    @pytest.mark.unit
    def test_response_optional_fields(self):
        """Test response with optional fields."""
        resp = ChatResponse(content="Hi", model="test")
        assert resp.usage is None
        assert resp.raw_response is None


class TestProviderParamMapping:
    """Test provider parameter mapping."""

    @pytest.mark.unit
    def test_openai_param_mapping(self):
        """Test OpenAI param mapping."""
        provider = get_provider("openai", api_key="test")

        params = provider.map_params({"temperature": 0.7, "max_tokens": 100, "top_p": 0.9})

        assert params["temperature"] == 0.7
        assert params["max_tokens"] == 100

    @pytest.mark.unit
    def test_anthropic_param_mapping(self):
        """Test Anthropic param mapping."""
        provider = get_provider("anthropic", api_key="test")

        params = provider.map_params({"temperature": 0.5, "max_tokens": 200})

        assert params["temperature"] == 0.5
        assert params["max_tokens"] == 200
