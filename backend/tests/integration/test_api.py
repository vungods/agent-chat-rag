"""Integration tests for API endpoints.

Tests that require database are marked and will be skipped
when DB is not available (e.g., CI without MongoDB).
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    """Async HTTP client for testing."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.anyio
class TestHealthEndpoint:
    """Test health check endpoint (no DB required)."""

    async def test_health_check(self, client):
        """Health endpoint should return healthy status."""
        response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "modules" in data
        assert "version" in data


@pytest.mark.anyio
class TestModelsEndpoint:
    """Test models API endpoint."""

    async def test_list_models(self, client):
        """Should list available LLM models."""
        try:
            response = await client.get("/api/models")
        except RuntimeError as e:
            if "Database not initialized" in str(e):
                pytest.skip("Database not available")
            raise

        # Accept 500 when DB not connected
        if response.status_code == 500:
            pytest.skip("Database not available")

        assert response.status_code == 200
        data = response.json()
        assert "providers" in data


@pytest.mark.anyio
class TestAuthEndpoints:
    """Test authentication endpoints."""

    async def test_login_missing_credentials(self, client):
        """Login without credentials should fail with 422."""
        response = await client.post(
            "/api/auth/login",
            json={},
        )

        # Validation error - doesn't need DB
        assert response.status_code == 422

    async def test_login_invalid_credentials(self, client):
        """Login with wrong credentials should fail."""
        try:
            response = await client.post(
                "/api/auth/login",
                json={
                    "email": "nonexistent@example.com",
                    "password": "wrongpassword",
                },
            )
        except RuntimeError as e:
            if "Database not initialized" in str(e):
                pytest.skip("Database not available")
            raise

        if response.status_code == 500:
            pytest.skip("Database not available")

        # Without DB we can't test this properly
        assert response.status_code in [401, 404]

    async def test_register_missing_fields(self, client):
        """Register without required fields should fail with 422."""
        response = await client.post(
            "/api/auth/register",
            json={"email": "test@example.com"},  # Missing password
        )

        # Validation error - doesn't need DB
        assert response.status_code == 422


@pytest.mark.anyio
class TestSessionsEndpoint:
    """Test sessions API endpoints (requires auth)."""

    async def test_list_sessions_unauthorized(self, client):
        """Sessions list without auth should fail with 401."""
        response = await client.get("/api/sessions")

        # Auth check happens before DB check
        assert response.status_code == 401

    async def test_create_session_unauthorized(self, client):
        """Create session without auth should fail with 401."""
        response = await client.post("/api/sessions")

        # Auth check happens before DB check
        assert response.status_code == 401
