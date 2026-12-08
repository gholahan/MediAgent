import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from src.main import app

@pytest.mark.asyncio
async def test_signup_and_login():
    unique_email = f"doctor_{uuid.uuid4().hex[:8]}@test.com"
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Signup
        response = await ac.post("/api/v1/auth/signup", json={
            "name": "Test Doctor",
            "email": unique_email,
            "password": "securepassword123"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["email"] == unique_email
        assert "access_token" in data

        # Login
        response = await ac.post("/api/v1/auth/login", json={
            "email": unique_email,
            "password": "securepassword123"
        })
        assert response.status_code == 200
        data = response.json()
        assert data["user"]["email"] == unique_email
        assert "access_token" in data

        # Me
        response = await ac.get("/api/v1/auth/me")
        assert response.status_code == 200
        me_data = response.json()
        assert me_data["email"] == unique_email
