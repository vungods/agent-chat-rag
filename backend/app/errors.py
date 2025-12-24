"""Error hierarchy following AGENTS.md conventions."""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base error for all application errors."""

    status_code: int = 500

    def __init__(self, message: str, context: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.context = context or {}


class ValidationError(AppError):
    """Input validation failed."""

    status_code = 400


class NotFoundError(AppError):
    """Resource not found."""

    status_code = 404


class SessionNotFoundError(NotFoundError):
    """Session does not exist."""

    def __init__(self, session_id: str):
        super().__init__(f"Session not found: {session_id}", {"session_id": session_id})
        self.session_id = session_id


class FileNotFoundError(NotFoundError):
    """File does not exist."""

    def __init__(self, file_id: str):
        super().__init__(f"File not found: {file_id}", {"file_id": file_id})
        self.file_id = file_id


class ExternalServiceError(AppError):
    """External service (LLM, search, etc.) failed."""

    status_code = 502


class LLMProviderError(ExternalServiceError):
    """LLM provider call failed."""

    def __init__(self, provider: str, message: str):
        super().__init__(f"LLM provider '{provider}' error: {message}", {"provider": provider})
        self.provider = provider


class RateLimitError(AppError):
    """Rate limit exceeded."""

    status_code = 429


class ProviderNotFoundError(AppError):
    """Unknown LLM provider."""

    status_code = 400

    def __init__(self, provider_name: str, available: list[str]):
        super().__init__(
            f"Unknown provider: {provider_name}. Available: {', '.join(available)}",
            {"provider_name": provider_name, "available": available},
        )
