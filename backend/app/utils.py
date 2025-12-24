"""Utility decorators and helpers following AGENTS.md conventions."""

import asyncio
import logging
from collections.abc import Callable
from contextlib import asynccontextmanager
from functools import wraps
from typing import TypeVar

from .errors import AppError

T = TypeVar("T")
logger = logging.getLogger(__name__)


def safe_execute(
    reraise: bool = True,
    default: T | None = None,
    log_level: int = logging.ERROR,
):
    """
    Generic error handling decorator.

    Args:
        reraise: If True, re-raise exceptions after logging. If False, return default.
        default: Value to return when exception occurs and reraise=False.
        log_level: Logging level for caught exceptions.

    Example:
        @safe_execute(reraise=True)
        async def fetch_data():
            ...

        @safe_execute(reraise=False, default=[])
        async def search_web(query: str):
            ...
    """

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        async def async_wrapper(*args, **kwargs) -> T:
            try:
                return await func(*args, **kwargs)
            except AppError:
                raise  # Let application errors propagate
            except Exception as e:
                logger.log(log_level, f"{func.__name__} failed: {e}", exc_info=True)
                if reraise:
                    raise AppError(f"{func.__name__} failed", {"original_error": str(e)}) from e
                return default

        @wraps(func)
        def sync_wrapper(*args, **kwargs) -> T:
            try:
                return func(*args, **kwargs)
            except AppError:
                raise
            except Exception as e:
                logger.log(log_level, f"{func.__name__} failed: {e}", exc_info=True)
                if reraise:
                    raise AppError(f"{func.__name__} failed", {"original_error": str(e)}) from e
                return default

        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper

    return decorator


@asynccontextmanager
async def error_context(operation: str, **context):
    """
    Wrap operations with contextual error handling.

    Example:
        async with error_context("document_ingestion", session_id=sid):
            await process_document(...)
    """
    try:
        yield
    except AppError:
        raise
    except Exception as e:
        logger.error(f"{operation} failed", extra=context, exc_info=True)
        raise AppError(f"{operation} failed", {**context, "error": str(e)}) from e
