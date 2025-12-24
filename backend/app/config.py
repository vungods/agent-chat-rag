"""
Simplified Configuration System

Loads APP config from configs/{APP}_config.yml to determine enabled modules.
Module-specific settings are handled via constants.py in each module.

Usage:
    from app.config import config

    if config.is_module_enabled("chat"):
        ...
"""

import logging
import os
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Simplified config loader.

    Only handles:
    1. Loading {APP}_{ENV}.env file
    2. Loading configs/{APP}_config.yml for MODULE_CONFIGS
    """

    def __init__(self, config_dir: str = None):
        # 1. Identify Context
        self.app_name = os.environ.get("APP", "chatbot")
        self.env_name = os.environ.get("ENV", "local")

        # Calculate paths
        self.backend_dir = Path(__file__).parent.parent
        self.config_dir = Path(config_dir or self._find_config_dir())

        # 2. Load Environment File
        self._load_env_file()

        self._enabled_modules: set[str] = set()
        self._load()

    def _find_config_dir(self) -> Path:
        """Find configs directory relative to this file."""
        app_dir = Path(__file__).parent
        configs_dir = app_dir.parent / "configs"
        if configs_dir.exists():
            return configs_dir

        cwd_configs = Path.cwd() / "configs"
        if cwd_configs.exists():
            return cwd_configs

        raise FileNotFoundError("Could not find configs directory")

    def _load_env_file(self):
        """Load {APP}_{ENV}.env file."""
        env_filename = f"{self.app_name}_{self.env_name}.env"
        env_path = self.backend_dir / env_filename

        if env_path.exists():
            load_dotenv(env_path)
            logger.info(f"Loaded environment from {env_path}")
        else:
            logger.warning(f"Env file not found: {env_path}")

    def _load(self):
        """Load APP configuration."""
        logger.info(f"Loading config for APP={self.app_name}, ENV={self.env_name}")

        # Load App Configuration (configs/{APP}_config.yml)
        app_config_path = self.config_dir / f"{self.app_name}_config.yml"
        if not app_config_path.exists():
            raise FileNotFoundError(f"App config not found: {app_config_path}")

        with open(app_config_path, encoding="utf-8") as f:
            app_config = yaml.safe_load(f) or {}

        # Determine enabled modules
        module_configs = app_config.get("MODULE_CONFIGS", [])
        for module in module_configs:
            module_name = module.get("name") if isinstance(module, dict) else module
            self._enabled_modules.add(module_name)

        logger.info(f"Enabled modules: {list(self._enabled_modules)}")

    def is_module_enabled(self, module_name: str) -> bool:
        """Check if a module is enabled."""
        return module_name in self._enabled_modules

    def list_modules(self) -> list[str]:
        """List all enabled modules."""
        return list(self._enabled_modules)


@lru_cache
def get_config() -> ConfigLoader:
    """Get cached config instance."""
    return ConfigLoader()


# Convenience: module-level config instance
config = get_config()
