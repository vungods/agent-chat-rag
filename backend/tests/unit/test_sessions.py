"""Tests for session service."""

from datetime import datetime

from app.db.models import Message, Session, not_deleted_filter, soft_delete_update


class TestSessionModels:
    """Test session-related Pydantic models."""

    def test_session_create_defaults(self):
        """Session should have default values."""
        session = Session(user_id="user-123")

        assert session.id is not None
        assert session.user_id == "user-123"
        assert session.is_deleted is False
        assert session.deleted_at is None
        assert isinstance(session.created_at, datetime)
        assert session.metadata == {}

    def test_session_with_metadata(self):
        """Session should accept metadata."""
        session = Session(
            user_id="user-123",
            metadata={"title": "Test Session", "tags": ["test"]},
        )

        assert session.metadata["title"] == "Test Session"
        assert "test" in session.metadata["tags"]

    def test_message_create(self):
        """Message should have required fields."""
        msg = Message(
            session_id="session-123",
            role="user",
            content="Hello, world!",
        )

        assert msg.id is not None
        assert msg.session_id == "session-123"
        assert msg.role == "user"
        assert msg.content == "Hello, world!"
        assert msg.is_deleted is False

    def test_message_with_provider(self):
        """Message should accept provider info."""
        msg = Message(
            session_id="session-123",
            role="assistant",
            content="Hi there!",
            provider="openai",
            model="gpt-4o",
        )

        assert msg.provider == "openai"
        assert msg.model == "gpt-4o"


class TestQueryHelpers:
    """Test database query helpers."""

    def test_not_deleted_filter(self):
        """Filter should exclude deleted records."""
        result = not_deleted_filter()

        assert result == {"is_deleted": {"$ne": True}}

    def test_soft_delete_update(self):
        """Update should set deletion fields."""
        result = soft_delete_update()

        assert "$set" in result
        assert result["$set"]["is_deleted"] is True
        assert "deleted_at" in result["$set"]
        assert isinstance(result["$set"]["deleted_at"], datetime)
