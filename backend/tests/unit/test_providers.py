"""
Unit tests for LLM module.

Tests:
- get_llm factory function
- list_providers
- stream_llm
"""

import pytest

from app.llm import get_llm, list_providers


class TestLLMProviders:
    """Test LLM provider functionality."""

    @pytest.mark.unit
    def test_list_providers(self):
        """Test listing available providers."""
        providers = list_providers()
        assert isinstance(providers, list)
        assert "openai" in providers
        assert "anthropic" in providers

    @pytest.mark.unit
    def test_get_llm_openai(self):
        """Test creating OpenAI LLM instance."""
        llm = get_llm("openai", model="gpt-4o-mini")
        assert llm is not None
        assert hasattr(llm, "invoke")
        assert hasattr(llm, "stream")

    @pytest.mark.unit
    def test_get_llm_anthropic(self):
        """Test creating Anthropic LLM instance."""
        llm = get_llm("anthropic", model="claude-3-5-sonnet-latest")
        assert llm is not None
        assert hasattr(llm, "invoke")
        assert hasattr(llm, "stream")

    @pytest.mark.unit
    def test_get_llm_unknown(self):
        """Test error when requesting unknown provider."""
        with pytest.raises(ValueError) as exc_info:
            get_llm("unknown_provider")

        assert "Unknown provider" in str(exc_info.value)

    @pytest.mark.unit
    def test_get_llm_default_params(self):
        """Test default parameters."""
        llm = get_llm("openai")
        # Should have default temperature 0.7
        assert llm.temperature == 0.7

    @pytest.mark.unit
    def test_get_llm_custom_params(self):
        """Test custom parameters."""
        llm = get_llm("openai", temperature=0.5, max_tokens=1000)
        assert llm.temperature == 0.5
        assert llm.max_tokens == 1000
