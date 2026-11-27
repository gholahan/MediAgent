"""API v1 endpoints package."""

from .health import router as health_router
from .triage import router as triage_router
from .auth import router as auth_router
from .documents import router as documents_router

__all__ = ["health_router", "triage_router", "auth_router", "documents_router"]
