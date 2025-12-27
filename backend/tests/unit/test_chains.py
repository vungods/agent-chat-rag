"""Tests for chains module."""

from app.chains.base import ChainRequest, ChainResponse


class TestChainRequest:
    """Test ChainRequest dataclass."""

    def test_create_minimal(self):
        """Request with minimal required fields."""
        req = ChainRequest(
            user_message="Hello",
            session_id="session-123",
            user_id="user-456",
        )

        assert req.user_message == "Hello"
        assert req.session_id == "session-123"
        assert req.user_id == "user-456"
        assert req.messages == []
        assert req.context is None
        assert req.metadata == {}

    def test_create_with_history(self):
        """Request with message history."""
        req = ChainRequest(
            user_message="What did I ask before?",
            session_id="session-123",
            user_id="user-456",
            messages=[
                {"role": "user", "content": "Hi"},
                {"role": "assistant", "content": "Hello!"},
            ],
        )

        assert len(req.messages) == 2
        assert req.messages[0]["role"] == "user"

    def test_create_with_context(self):
        """Request with RAG context."""
        req = ChainRequest(
            user_message="What is in my document?",
            session_id="session-123",
            user_id="user-456",
            context="Document content: Lorem ipsum...",
        )

        assert req.context is not None
        assert "Lorem ipsum" in req.context


class TestChainResponse:
    """Test ChainResponse dataclass."""

    def test_create_success(self):
        """Successful response."""
        resp = ChainResponse(
            content="Hello, I'm an AI assistant.",
            chain_name="chat",
        )

        assert resp.content == "Hello, I'm an AI assistant."
        assert resp.chain_name == "chat"
        assert resp.success is True
        assert resp.tokens_used == 0

    def test_create_with_metadata(self):
        """Response with metadata."""
        resp = ChainResponse(
            content="Answer with sources.",
            chain_name="rag",
            metadata={
                "sources": ["doc1.pdf", "doc2.pdf"],
                "chunks_used": 3,
            },
        )

        assert resp.metadata["sources"] == ["doc1.pdf", "doc2.pdf"]
        assert resp.metadata["chunks_used"] == 3


class TestAbstractChainMethods:
    """Test AbstractChain helper methods."""

    def test_format_messages_with_system(self):
        """Format messages should include system prompt."""
        from app.chains.base import AbstractChain

        # Create a concrete implementation for testing
        class TestChain(AbstractChain):
            name = "test"

            async def astream(self, request):
                yield "test"

            def get_local_prompt_template(self):
                return "Test prompt"

        chain = TestChain()
        messages = chain.format_messages(
            history=[
                {"role": "user", "content": "Hi"},
                {"role": "assistant", "content": "Hello!"},
            ],
            user_message="How are you?",
            system_prompt="You are a helpful assistant.",
        )

        # Should have: system + 2 history + user message = 4 total
        assert len(messages) == 4
        assert messages[0].content == "You are a helpful assistant."
        assert messages[-1].content == "How are you?"

    def test_validate_request(self):
        """Validate should reject empty messages."""
        from app.chains.base import AbstractChain

        class TestChain(AbstractChain):
            name = "test"

            async def astream(self, request):
                yield "test"

            def get_local_prompt_template(self):
                return "Test"

        chain = TestChain()

        valid_req = ChainRequest(
            user_message="Hello",
            session_id="s1",
            user_id="u1",
        )
        assert chain.validate_request(valid_req) is True

        empty_req = ChainRequest(
            user_message="",
            session_id="s1",
            user_id="u1",
        )
        assert chain.validate_request(empty_req) is False
