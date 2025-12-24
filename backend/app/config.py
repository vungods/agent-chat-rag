"""
Modular Configuration System

Provides a config loader that:
1. Reads master app_config.yml to determine which modules to load
2. Loads each module's config from configs/{module}_config.yml
3. Overrides YAML values with environment variables
4. Allows app config to override module defaults

Usage:
    from app.config import config

    # Access module configs
    mongodb_uri = config.get("core.mongodb_uri")
    openai_key = config.get("chat.openai.api_key")

    # Check if module is enabled
    if config.is_module_enabled("rag"):
        ...
"""

import logging
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Modular configuration loader.

    Priority (highest to lowest):
    1. Environment variables (UPPERCASE, underscore-separated)
    2. OVERRIDES section in app_config.yml
    3. Module config files (configs/{module}_config.yml)
    4. Default values
    """

    def __init__(self, config_dir: str = None):
        self.config_dir = Path(config_dir or self._find_config_dir())
        self._config: dict[str, Any] = {}
        self._enabled_modules: set[str] = set()
        self._load()

    def _find_config_dir(self) -> Path:
        """Find configs directory relative to this file."""
        # Try relative to app/
        app_dir = Path(__file__).parent
        configs_dir = app_dir.parent / "configs"
        if configs_dir.exists():
            return configs_dir

        # Try from current working directory
        cwd_configs = Path.cwd() / "configs"
        if cwd_configs.exists():
            return cwd_configs

        raise FileNotFoundError("Could not find configs directory")

    def _load_yaml(self, path: Path) -> dict:
        """Load YAML file, return empty dict if not found."""
        if not path.exists():
            logger.warning(f"Config file not found: {path}")
            return {}

        with open(path) as f:
            return yaml.safe_load(f) or {}

    def _env_key(self, *parts: str) -> str:
        """Convert config path to env var name: chat.openai.api_key -> CHAT_OPENAI_API_KEY"""
        return "_".join(parts).upper().replace(".", "_")

    def _get_env_override(self, key: str, default: Any = None) -> Any:
        """Get value from environment variable if set."""
        env_key = key.upper().replace(".", "_")
        value = os.environ.get(env_key)

        if value is None:
            return default

        # Type coercion based on default value type
        if isinstance(default, bool):
            return value.lower() in ("true", "1", "yes")
        if isinstance(default, int):
            return int(value)
        if isinstance(default, float):
            return float(value)

        return value

    def _deep_merge(self, base: dict, override: dict) -> dict:
        """Deep merge two dictionaries, override takes precedence."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    def _apply_env_overrides(self, config: dict, prefix: str = "") -> dict:
        """Recursively apply environment variable overrides."""
        result = {}
        for key, value in config.items():
            full_key = f"{prefix}.{key}" if prefix else key

            if isinstance(value, dict):
                result[key] = self._apply_env_overrides(value, full_key)
            else:
                result[key] = self._get_env_override(full_key, value)

        return result

    def _load(self):
        """Load all configurations."""
        # 1. Load master app config
        app_config_path = self.config_dir / "app_config.yml"
        app_config = self._load_yaml(app_config_path)

        # 2. Determine enabled modules
        module_configs = app_config.get("MODULE_CONFIGS", [])
        for module in module_configs:
            module_name = module.get("name") if isinstance(module, dict) else module
            self._enabled_modules.add(module_name)

        logger.info(f"Enabled modules: {self._enabled_modules}")

        # 3. Load each module's config
        for module_name in self._enabled_modules:
            config_path = self.config_dir / f"{module_name}_config.yml"
            module_config = self._load_yaml(config_path)
            self._config[module_name] = module_config

        # 4. Apply OVERRIDES from app_config.yml
        overrides = app_config.get("OVERRIDES", {})
        for key, value in overrides.items():
            # Try to find which module this belongs to
            for module_name in self._enabled_modules:
                if key in self._config.get(module_name, {}):
                    self._config[module_name][key] = value
                    break

        # 5. Apply environment variable overrides
        for module_name, module_config in self._config.items():
            self._config[module_name] = self._apply_env_overrides(module_config, module_name)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get config value by dotted path.

        Examples:
            config.get("core.mongodb_uri")
            config.get("chat.openai.api_key")
            config.get("rag.embeddings.dimension", 1536)
        """
        parts = key.split(".")
        value = self._config

        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default

        return value

    def get_module(self, module_name: str) -> dict:
        """Get entire module config."""
        return self._config.get(module_name, {})

    def is_module_enabled(self, module_name: str) -> bool:
        """Check if a module is enabled."""
        return module_name in self._enabled_modules

    def list_modules(self) -> list[str]:
        """List all enabled modules."""
        return list(self._enabled_modules)

    def reload(self):
        """Reload all configurations."""
        self._config = {}
        self._enabled_modules = set()
        self._load()


@lru_cache
def get_config() -> ConfigLoader:
    """Get cached config instance."""
    return ConfigLoader()


# Convenience: module-level config instance
config = get_config()
