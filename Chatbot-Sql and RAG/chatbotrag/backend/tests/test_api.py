"""
Sample test file for the chatbot platform
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import SessionLocal, init_db

client = TestClient(app)


@pytest.fixture(scope="session")
def setup_db():
    """Setup test database"""
    init_db()
    yield
    # Cleanup can be done here


class TestHealth:
    def test_health_check(self):
        """Test health endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "name" in response.json()


class TestAuth:
    def test_register_user(self):
        """Test user registration"""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "TestPassword123!",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"

    def test_login_user(self):
        """Test user login"""
        # Register first
        client.post(
            "/api/auth/register",
            json={
                "username": "testuser2",
                "email": "test2@example.com",
                "password": "TestPassword123!",
            },
        )

        # Login
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser2",
                "password": "TestPassword123!",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
