"""LangSmith tracing configuration.

LangSmith auto-traces all LangChain calls when these env vars are set:
- LANGCHAIN_TRACING_V2=true
- LANGCHAIN_API_KEY=lsv2_xxx
- LANGSMITH_PROJECT=your-project-name (optional)

Usage:
    from app.core.tracing import init_tracing, is_tracing_enabled

    # Call at startup
    init_tracing()
"""

import logging
import os

logger = logging.getLogger(__name__)


def is_tracing_enabled() -> bool:
    """Check if LangSmith tracing is enabled."""
    return (
        os.environ.get("LANGCHAIN_TRACING_V2", "").lower() == "true"
        and os.environ.get("LANGCHAIN_API_KEY", "") != ""
    )


def init_tracing() -> bool:
    """
    Initialize LangSmith tracing.

    LangChain automatically traces when env vars are set.
    This function just validates and logs the status.

    Returns:
        True if tracing is enabled, False otherwise
    """
    if not is_tracing_enabled():
        logger.info("LangSmith tracing disabled (env vars not set)")
        return False

    project = os.environ.get("LANGSMITH_PROJECT", "default")
    logger.info(f"LangSmith tracing enabled | Project: {project}")

    # LangChain auto-traces when these are set:
    # - LANGCHAIN_TRACING_V2=true
    # - LANGCHAIN_API_KEY=lsv2_xxx
    # No additional code needed!

    return True


def get_tracing_status() -> dict:
    """Get current tracing status for health check."""
    return {
        "enabled": is_tracing_enabled(),
        "project": os.environ.get("LANGSMITH_PROJECT", "default"),
    }
