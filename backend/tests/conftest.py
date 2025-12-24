"""
Pytest fixtures and configuration.

Provides:
- FastAPI test client
- Mock MongoDB
- Mock LLM providers
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def mock_mongodb(mocker):
    """
    Mock MongoDB for unit tests.
    Patches db.mongodb.get_db to return a mock database.
    """
    mock_db = MagicMock()
    mock_db.sessions = MagicMock()
    mock_db.messages = MagicMock()
    mock_db.files = MagicMock()

    # Mock async cursors
    mock_cursor = MagicMock()
    mock_cursor.to_list = AsyncMock(return_value=[])
    mock_db.sessions.find.return_value = mock_cursor
    mock_db.messages.find.return_value = mock_cursor

    # Mock find_one
    mock_db.sessions.find_one = AsyncMock(return_value=None)
    mock_db.messages.find_one = AsyncMock(return_value=None)

    # Mock insert/update/delete
    mock_db.sessions.insert_one = AsyncMock()
    mock_db.sessions.delete_one = AsyncMock()
    mock_db.messages.insert_one = AsyncMock()
    mock_db.messages.insert_many = AsyncMock()
    mock_db.messages.delete_many = AsyncMock()

    mocker.patch("app.db.mongodb.get_db", return_value=mock_db)
    mocker.patch("app.db.mongodb._db", mock_db)

    return mock_db


@pytest.fixture
def mock_llm_response():
    """Mock LLM response for testing."""
    return "This is a mock response from the LLM."


@pytest.fixture
def mock_openai_provider(mocker, mock_llm_response):
    """Mock OpenAI provider."""
    mock_provider = MagicMock()
    mock_provider.provider_name = "openai"
    mock_provider.chat.return_value = MagicMock(
        content=mock_llm_response,
        model="gpt-4o-mini",
        usage={"prompt_tokens": 10, "completion_tokens": 20},
    )

    def mock_stream():
        for word in mock_llm_response.split():
            yield word + " "

    mock_provider.stream_chat.return_value = mock_stream()

    mocker.patch("app.providers.get_provider", return_value=mock_provider)
    return mock_provider


@pytest.fixture
def client(mock_mongodb):
    """
    FastAPI test client with mocked MongoDB.

    Note: Import app AFTER mocking to ensure mocks are applied.
    """
    # Patch connect_db to do nothing
    with patch("app.db.mongodb.connect_db", new_callable=AsyncMock):
        with patch("app.db.mongodb.close_db", new_callable=AsyncMock):
            from app.main import app

            with TestClient(app) as test_client:
                yield test_client


@pytest.fixture
def sample_session():
    """Sample session data for testing."""
    return {
        "id": "test-session-123",
        "created_at": "2024-01-01T00:00:00",
        "metadata": {"test": True},
    }


@pytest.fixture
def sample_message():
    """Sample message data for testing."""
    return {
        "id": "test-message-123",
        "session_id": "test-session-123",
        "role": "user",
        "content": "Hello, world!",
        "citations": [],
        "created_at": "2024-01-01T00:00:00",
    }
