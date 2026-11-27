"""API v1 Router - Aggregates all route modules."""

from fastapi import APIRouter

from src.entrypoints.api.v1.endpoints import health, auth, triage, documents

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health"])
api_router.include_router(triage.router)
api_router.include_router(documents.router)
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
