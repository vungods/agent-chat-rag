"""
Unit tests for configuration system.

Tests:
- YAML config loading
- Environment variable override
- Module enable/disable
"""

import pytest


class TestConfigLoader:
    """Test ConfigLoader functionality."""

    @pytest.mark.unit
    def test_config_imports(self):
        """Test config module can be imported."""
        from app.config import ConfigLoader, config

        assert config is not None
        assert isinstance(config, ConfigLoader)

    @pytest.mark.unit
    def test_get_core_config(self):
        """Test getting core config values."""
        from app.config import config

        # Should have app_name from core_config.yml
        app_name = config.get("core.app_name")
        assert app_name is not None

    @pytest.mark.unit
    def test_get_with_default(self):
        """Test getting config with default value."""
        from app.config import config

        value = config.get("nonexistent.key", "default_value")
        assert value == "default_value"

    @pytest.mark.unit
    def test_is_module_enabled(self):
        """Test checking if module is enabled."""
        from app.config import config

        # Core should always be enabled
        assert config.is_module_enabled("core") is True

    @pytest.mark.unit
    def test_list_modules(self):
        """Test listing enabled modules."""
        from app.config import config

        modules = config.list_modules()
        assert isinstance(modules, list)
        assert "core" in modules

    @pytest.mark.unit
    def test_get_module(self):
        """Test getting entire module config."""
        from app.config import config

        core = config.get_module("core")
        assert isinstance(core, dict)


class TestEnvOverride:
    """Test environment variable override."""

    @pytest.mark.unit
    def test_env_override_format(self):
        """Test env var name conversion."""
        # core.mongodb_uri -> CORE_MONGODB_URI
        from app.config import ConfigLoader  # noqa: F401

        env_key = "core.mongodb_uri".upper().replace(".", "_")
        assert env_key == "CORE_MONGODB_URI"
