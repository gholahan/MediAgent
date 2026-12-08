import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from src.main import app

@pytest.mark.asyncio
async def test_triage_endpoints_require_auth():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Try to POST /api/v1/triage without authentication
        response = await ac.post("/api/v1/triage", json={
            "presenting_symptoms": ["chest pain", "shortness of breath"]
        })
        assert response.status_code == 401

        # 2. Try to GET /api/v1/triage without authentication
        response = await ac.get("/api/v1/triage")
        assert response.status_code == 401

        # 3. Try to POST /api/v1/documents/ingest without authentication
        response = await ac.post("/api/v1/documents/ingest", json={
            "title": "Test Guideline",
            "pdf_url": "https://example.com/guideline.pdf",
            "category": "respiratory"
        })
        assert response.status_code == 401
