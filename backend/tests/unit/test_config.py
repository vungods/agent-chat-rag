"""
Unit tests for configuration system.

Tests:
- ConfigLoader initialization
- Module enable/disable checks
"""

import pytest

from app.config import ConfigLoader, config


class TestConfigLoader:
    """Test ConfigLoader functionality."""

    @pytest.mark.unit
    def test_config_imports(self):
        """Test config module can be imported."""
        assert config is not None
        assert isinstance(config, ConfigLoader)

    @pytest.mark.unit
    def test_is_module_enabled(self):
        """Test checking if module is enabled."""
        # Core modules should be enabled based on app_config.yml
        # At minimum, sessions and chat are typically enabled
        result = config.is_module_enabled("sessions")
        assert isinstance(result, bool)

    @pytest.mark.unit
    def test_is_module_disabled(self):
        """Test that non-existent module returns False."""
        result = config.is_module_enabled("nonexistent_module")
        assert result is False

    @pytest.mark.unit
    def test_list_modules(self):
        """Test listing enabled modules."""
        modules = config.list_modules()
        assert isinstance(modules, list)
        # Should have at least one module enabled
        assert len(modules) > 0

    @pytest.mark.unit
    def test_config_has_enabled_modules(self):
        """Test that config tracks enabled modules."""
        assert hasattr(config, "_enabled_modules")
        assert isinstance(config._enabled_modules, set)


class TestEnvOverride:
    """Test environment variable handling."""

    @pytest.mark.unit
    def test_env_file_naming(self):
        """Test env file naming convention."""
        # Config should use {APP}_{ENV}.env pattern
        assert hasattr(config, "app_name")
        assert hasattr(config, "env_name")
