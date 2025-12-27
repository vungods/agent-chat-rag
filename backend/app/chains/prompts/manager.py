"""Prompt Manager - Hub + local fallback prompt management."""

import logging
import os
from functools import lru_cache

from langchain_core.prompts import PromptTemplate

logger = logging.getLogger(__name__)


class PromptManager:
    """
    Centralized prompt management with Hub + local fallback.

    Usage:
        manager = PromptManager()
        prompt = manager.get_prompt("chat", local_fallback=CHAT_TEMPLATE)
    """

    def __init__(self, hub_owner: str = None):
        """
        Initialize prompt manager.

        Args:
            hub_owner: LangChain Hub owner/org (e.g., "myorg")
        """
        self.hub_owner = hub_owner or os.environ.get("LANGCHAIN_HUB_OWNER", "")
        self._cache: dict[str, PromptTemplate] = {}

    def get_prompt(
        self,
        name: str,
        local_fallback: str,
        force_local: bool = False,
    ) -> PromptTemplate:
        """
        Get prompt template.

        Args:
            name: Prompt name (used as Hub path: {owner}/{name})
            local_fallback: Local template string to use if Hub fails
            force_local: If True, skip Hub and use local

        Returns:
            PromptTemplate instance
        """
        cache_key = f"{self.hub_owner}/{name}" if self.hub_owner else name

        # Check cache
        if cache_key in self._cache:
            return self._cache[cache_key]

        # Try Hub first (unless forced local)
        if not force_local and self.hub_owner:
            try:
                prompt = self._pull_from_hub(cache_key)
                if prompt:
                    self._cache[cache_key] = prompt
                    return prompt
            except Exception as e:
                logger.warning("Hub pull failed for %s: %s", cache_key, e)

        # Use local fallback
        prompt = PromptTemplate.from_template(local_fallback)
        self._cache[cache_key] = prompt
        logger.info("Using local prompt: %s", name)
        return prompt

    def _pull_from_hub(self, hub_path: str) -> PromptTemplate | None:
        """Pull prompt from LangChain Hub."""
        try:
            from langchain import hub

            prompt = hub.pull(hub_path)
            logger.info("Loaded from Hub: %s", hub_path)
            return prompt
        except ImportError:
            logger.warning("langchain hub not available")
            return None
        except Exception as e:
            logger.debug("Hub pull failed: %s", e)
            return None

    def clear_cache(self):
        """Clear prompt cache."""
        self._cache.clear()
        logger.info("Prompt cache cleared")

    def test_hub_connection(self, name: str) -> dict:
        """Test Hub connection for a prompt."""
        hub_path = f"{self.hub_owner}/{name}" if self.hub_owner else name

        result = {
            "name": name,
            "hub_path": hub_path,
            "success": False,
            "error": None,
        }

        try:
            from langchain import hub

            prompt = hub.pull(hub_path)
            result["success"] = True
            result["type"] = type(prompt).__name__
        except Exception as e:
            result["error"] = str(e)

        return result


# Global instance
@lru_cache
def get_prompt_manager() -> PromptManager:
    """Get global PromptManager instance."""
    return PromptManager()
